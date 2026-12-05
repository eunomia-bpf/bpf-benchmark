#!/usr/bin/env python3
"""Generate B at HEAD for each request of requests.tsv with the existing generator (trusted_service.py generate-post).

usage: [ARCH=arm64 KERNEL_BTF=file] gen.py REQUESTS.tsv OUT_DIR SCRATCH_DIR WORKERS
ARCH=arm64: the arm64 specializer with the arm64 root's native-link and sysroot (.cache/qemu-arm64-root, run by binfmt qemu-user),
the host's llvm-18 clang, and KERNEL_BTF (the BTF of the arm64 kernel) as the target BTF.
Exit status is 1 when any request has status error; the final line reports counts for each status.
Per request OUT_DIR/<run>-<post>/ keeps trusted_x86.bpf.o, artifacts.json, generation.log, cache.json and gen.json
(status, seconds, error line, source_commit, the uncommitted generator diff and the sha256 of native-link and packet-bounds at the request). Commit-only changes reuse B with appended source_identity_history; content changes preserve the prior generation in attempt-N/.
Compiler intermediates live in SCRATCH_DIR and are removed per request.
"""
import hashlib, json, os, shutil, subprocess, sys, time
import concurrent.futures as cf
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]  # /workspaces/repository or a task worktree
ARM = os.environ.get('ARCH') == 'arm64'
QROOT = ROOT / '.cache/qemu-arm64-root'
LINK = QROOT / 'usr/local/bin/native-link' if ARM else ROOT / 'kprog/x86/native_lab/native_link/target/release/native-link'
ARM_ENV = dict(QEMU_LD_PREFIX=str(QROOT), QEMU_SET_ENV='LD_LIBRARY_PATH=/usr/lib/llvm-18/lib:/usr/lib/aarch64-linux-gnu',
               KPROG_ARM64_SYSROOT=str(QROOT), KPROG_KERNEL_BTF=os.environ.get('KERNEL_BTF', ''),
               KPROG_REAL_CLANG='/usr/lib/llvm-18/bin/clang') if ARM else {}
TIMEOUT = 7200

def archive_generation(dst):
    previous = [int(p.name[8:]) for p in dst.glob('attempt-*') if p.is_dir() and p.name[8:].isdigit()]
    keep = dst / f'attempt-{1 + max(previous or [0])}'
    keep.mkdir()
    for path in list(dst.iterdir()):
        if not path.name.startswith('attempt-'): shutil.move(str(path), str(keep / path.name))


def one(row, out, scratch):
    key = f'{row[0]}-{row[2]}'
    dst = Path(out) / key
    attempts = (1,) if os.environ.get('GEN_LOCK_HELD') == '1' else (1, 2)
    for attempt in attempts:
        before = source_identity(row)
        gj = dst / 'gen.json'
        old = json.loads(gj.read_text()) if gj.exists() else {}
        reused = old.get('source_content') == before[2] and old.get('source_content_end', before[2]) == before[2]
        if gj.exists() and not reused: archive_generation(dst)
        key, status = one_unlocked(row, out, scratch, before)
        after = source_identity(row)
        if gj.exists():
            g = json.loads(gj.read_text())
            g.setdefault('source_identity_history', []).append(dict(
                source_commit=before[0], source_diff=before[1], source_content=before[2],
                source_commit_end=after[0], source_diff_end=after[1], source_content_end=after[2], reused=reused))
            g.update(source_commit_end=after[0], source_diff_end=after[1], source_content_end=after[2], attempt=attempt)
            gj.write_text(json.dumps(g))
        if after[2] == before[2] or attempt == attempts[-1]: return key, status
        archive_generation(dst)
    return key, status

def tool_digests():
    out = {}
    for name, path in (('native-link', LINK), ('packet-bounds', ROOT / 'runner/build-llvmbpf/native_loader/packet-bounds')):
        try: out[name] = hashlib.sha256(open(path, 'rb').read()).hexdigest()
        except OSError: out[name] = ''
    return out

def request_content(row):
    # Use the same transitive input manifest and normalized request as generate-post.
    script = """
import json, sys
from pathlib import Path
from trusted_service import source_identities, post_cache_key, normalize
from trusted_generation import packet_bounds_compiler
arch, native, entry, meta, linker = sys.argv[1:]
context = normalize(json.loads(Path(meta).read_text()))
context['maps'].sort(key=lambda item: item['name'])
print(post_cache_key(int(arch), Path(native).read_bytes(), entry, context,
                     source_identities(int(arch), Path(linker), None, packet_bounds_compiler())))
"""
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', **ARM_ENV)
    result = subprocess.run(['python3', '-c', script, '2' if ARM else '1', row[4], row[3], row[5], str(LINK)],
                            cwd=ROOT / 'kprog', env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, check=True)
    inputs = dict(request=result.stdout.strip(), generator=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  stack_size=env.get('BPF_STACK_SIZE'), tools=tool_digests())
    return hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()


def source_identity(row):
    head = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    diff = subprocess.run(['git', '-C', str(ROOT), 'diff', '--stat', 'HEAD', '--', 'kprog/x86', 'kprog/arm64', 'kprog/stock-path', 'kprog/verify', 'kprog/trusted_service.py', 'runner'],
                          capture_output=True, text=True).stdout.strip().splitlines()
    return head, (diff[-1] if diff else ''), request_content(row)

def one_unlocked(row, out, scratch, identity):
    run, app, post, entry, native, meta = row[:6]
    key = f'{run}-{post}'
    dst = Path(out) / key
    if (dst / 'gen.json').exists(): return key, json.loads((dst / 'gen.json').read_text())['status']
    work = Path(scratch) / key
    shutil.rmtree(work, ignore_errors=True); work.mkdir(parents=True)
    dst.mkdir(parents=True, exist_ok=True)
    head, diff, content = identity
    tools = tool_digests()
    t0 = time.monotonic()
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', **ARM_ENV)
    try:
        p = subprocess.run(['python3', str(ROOT / 'kprog/trusted_service.py'), 'generate-post', '2' if ARM else '1', native, entry, meta,
                            str(work / 'generated'), str(LINK), str(work / 'cache')],
                           env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=TIMEOUT)
        rc, tail = p.returncode, p.stdout.strip().splitlines()[-1:] + p.stderr.strip().splitlines()[-1:]
    except subprocess.TimeoutExpired:
        rc, tail = -9, ['timeout %d s' % TIMEOUT]
    seconds = time.monotonic() - t0
    status, error = 'error', ' '.join(tail)[-400:]
    try:
        rec = json.loads((work / 'cache.json').read_text())
        error = rec['error']
        status = 'generated' if rc == 0 and not error else 'error'
    except Exception:
        pass
    g = work / 'generated'
    for name in ('trusted_arm64.bpf.o' if ARM else 'trusted_x86.bpf.o', 'trusted_arm64.proof.o' if ARM else 'trusted_x86.proof.o', 'artifacts.json'):
        if status == 'generated' and (g / name).is_file(): shutil.copyfile(g / name, dst / name)
    for name in ('generation.log', 'cache.json'):
        if (work / name).is_file(): shutil.copyfile(work / name, dst / name)
    if status == 'generated':
        art = json.loads((dst / 'artifacts.json').read_text())
        art['native_proof_object'] = str(dst / ('trusted_arm64.proof.o' if ARM else 'trusted_x86.proof.o'))
        art['simulator_object'] = str(dst / ('trusted_arm64.bpf.o' if ARM else 'trusted_x86.bpf.o'))
        (dst / 'artifacts.json').write_text(json.dumps(art))
    err = error.strip().splitlines()
    (dst / 'gen.json').write_text(json.dumps(dict(run=run, app=app, post=post, entry=entry, status=status, seconds=round(seconds, 1), source_commit=head, source_diff=diff, source_content=content, tool_sha256=tools,
                                                   error=(err[-1] if err else '')[:400], error_head=error[:2000])))
    shutil.rmtree(work, ignore_errors=True)
    return key, status

if __name__ == '__main__':
    req, out, scratch, workers = sys.argv[1:5]
    rows = [l.rstrip('\n').split('\t') for l in Path(req).read_text().splitlines()]
    rows = [r for r in rows if r[3]]
    Path(out).mkdir(parents=True, exist_ok=True)
    done = 0
    counts = Counter(generated=0, error=0)
    with cf.ThreadPoolExecutor(int(workers)) as pool:
        for key, status in pool.map(lambda r: one(r, out, scratch), rows):
            counts[status] += 1
            done += 1; print(done, len(rows), key, status, flush=True)
    print("status counts:", json.dumps(counts, sort_keys=True), flush=True)
    sys.exit(1 if counts["error"] else 0)
