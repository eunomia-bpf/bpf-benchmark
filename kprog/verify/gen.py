#!/usr/bin/env python3
"""Generate B at HEAD for each request of requests.tsv with the existing generator (trusted_service.py generate-post).

usage: [ARCH=arm64 KERNEL_BTF=file] gen.py REQUESTS.tsv OUT_DIR SCRATCH_DIR WORKERS
ARCH=arm64: the arm64 specializer with the arm64 root's native-link and sysroot (.cache/qemu-arm64-root, run by binfmt qemu-user),
the host's llvm-18 clang, and KERNEL_BTF (the BTF of the arm64 kernel) as the target BTF.
Per request OUT_DIR/<run>-<post>/ keeps trusted_x86.bpf.o, artifacts.json, generation.log, cache.json and gen.json
(status, seconds, error line, source_commit and the uncommitted generator diff at the request). Compiler intermediates live in SCRATCH_DIR and are removed per request.
"""
import fcntl, json, os, shutil, subprocess, sys, time
import concurrent.futures as cf
from pathlib import Path
ROOT = Path('/workspaces/repository')
ARM = os.environ.get('ARCH') == 'arm64'
QROOT = ROOT / '.cache/qemu-arm64-root'
LINK = QROOT / 'usr/local/bin/native-link' if ARM else ROOT / 'kprog/x86/native_lab/native_link/target/release/native-link'
ARM_ENV = dict(QEMU_LD_PREFIX=str(QROOT), QEMU_SET_ENV='LD_LIBRARY_PATH=/usr/lib/llvm-18/lib:/usr/lib/aarch64-linux-gnu',
               KPROG_ARM64_SYSROOT=str(QROOT), KPROG_KERNEL_BTF=os.environ.get('KERNEL_BTF', ''),
               KPROG_REAL_CLANG='/usr/lib/llvm-18/bin/clang') if ARM else {}
TIMEOUT = 7200
LOCKS = Path('/workspaces/.agent-state/kprog-lanes/locks')

def one(row, out, scratch):
    # Generator lock: a shared lock per request, so an exclusive window can open between requests.
    # First come, first served: a request waits for the writers that created locks/generator.want.<task> before it
    # began waiting; a writer that announces itself later waits for this request. A writer inside its own window sets GEN_LOCK_HELD=1.
    if os.environ.get('GEN_LOCK_HELD') == '1': return one_unlocked(row, out, scratch)
    start = time.time()
    while earlier_writer(start): time.sleep(5)
    with open(LOCKS / 'generator', 'a') as f:
        fcntl.flock(f, fcntl.LOCK_SH)
        try: return one_unlocked(row, out, scratch)
        finally: fcntl.flock(f, fcntl.LOCK_UN)

def earlier_writer(start):
    for w in LOCKS.glob('generator.want*'):
        try:
            if w.stat().st_mtime < start: return True
        except FileNotFoundError: pass
    return False

def source_identity():
    head = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    diff = subprocess.run(['git', '-C', str(ROOT), 'diff', '--stat', 'HEAD', '--', 'kprog/x86', 'kprog/arm64', 'kprog/verify', 'kprog/trusted_service.py', 'runner'],
                          capture_output=True, text=True).stdout.strip().splitlines()
    return head, (diff[-1] if diff else '')

def one_unlocked(row, out, scratch):
    run, app, post, entry, native, meta = row[:6]
    key = f'{run}-{post}'
    dst = Path(out) / key
    if (dst / 'gen.json').exists(): return key, json.loads((dst / 'gen.json').read_text())['status']
    work = Path(scratch) / key
    shutil.rmtree(work, ignore_errors=True); work.mkdir(parents=True)
    dst.mkdir(parents=True, exist_ok=True)
    head, diff = source_identity()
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
    (dst / 'gen.json').write_text(json.dumps(dict(run=run, app=app, post=post, entry=entry, status=status, seconds=round(seconds, 1), source_commit=head, source_diff=diff,
                                                   error=(err[-1] if err else '')[:400], error_head=error[:2000])))
    shutil.rmtree(work, ignore_errors=True)
    return key, status

if __name__ == '__main__':
    req, out, scratch, workers = sys.argv[1:5]
    rows = [l.rstrip('\n').split('\t') for l in Path(req).read_text().splitlines()]
    rows = [r for r in rows if r[3]]
    Path(out).mkdir(parents=True, exist_ok=True)
    done = 0
    with cf.ThreadPoolExecutor(int(workers)) as pool:
        for key, status in pool.map(lambda r: one(r, out, scratch), rows):
            done += 1; print(done, len(rows), key, status, flush=True)
