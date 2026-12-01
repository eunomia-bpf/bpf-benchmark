#!/usr/bin/env python3
"""Per-program verification units: generate B for many programs in parallel.

  run_units.py collect-arm64 REQUESTS.tsv EVIDENCE_ROOT...
      One request per recorded kprog-verdicts evidence directory
      (post-*/metadata.json + generated/request.native.o + generated/artifacts.json).
  run_units.py collect-x86 REQUESTS.tsv RUN_DIR...
      Same units from x86 corpus runs, P replaced by the arm64 P of the same name.
  run_units.py run REQUESTS.tsv --bundle DIR --cache DIR --work DIR --workers N [--results OUT.tsv]
      One generate-post process per unit, N at a time, through the packaged
      service (DIR = package_service.py output). Each success is published in the
      cached_post layout of --cache; the per-unit output copy is removed.

REQUESTS.tsv columns: isa(1|2) app entry native_object metadata_json label
"""
import argparse, concurrent.futures as cf, hashlib, json, os, subprocess, sys, time
from pathlib import Path

QROOT = Path('/workspaces/repository/.cache/qemu-arm64-root')


def sha(path):
    with open(path, 'rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()


def collect(argv):
    out, roots = Path(argv.requests), [Path(r) for r in argv.roots]
    seen, rows = set(), []
    for root in roots:
        for meta in sorted(root.rglob('post-*/metadata.json')):
            d = meta.parent
            if (d/'native.sha256').is_file():  # copied evidence: metadata + artifacts.json + app + object by hash in <root>/objects
                native, art = root/'objects'/f"{(d/'native.sha256').read_text().strip()}.o", d/'artifacts.json'
                app = (d/'app').read_text().strip()
            elif d.parent.name == 'kprog-verdicts':  # raw guest results tree
                native, art = d/'generated/request.native.o', d/'generated/artifacts.json'
                app = next((p.name.split('.post_rejit')[0] for p in sorted(d.parent.parent.glob('*.post_rejit.log*'))), 'unknown')
            else: continue
            if not native.is_file() or not art.is_file(): continue
            entry = json.loads(art.read_text())['symbol']
            key = (sha(native), entry, hashlib.sha256(meta.read_bytes()).hexdigest())
            if key in seen: continue
            seen.add(key); rows.append((2, app, entry, native, meta, d.name))
    out.write_text(''.join('\t'.join(map(str, r)) + '\n' for r in rows))
    print(f'{len(rows)} requests -> {out}')


XSTAGE, ASTAGE = Path('/workspaces/repository/vendor/build/native-bpf/x86/stage'), Path('/workspaces/repository/vendor/build/native-bpf/arm64/stage')


def global_functions(path):
    from elftools.elf.elffile import ELFFile
    with open(path, 'rb') as f:
        t = ELFFile(f).get_section_by_name('.symtab')
        return frozenset(s.name for s in t.iter_symbols()
                         if s['st_shndx'] != 'SHN_UNDEF' and s['st_info']['type'] == 'STT_FUNC' and s['st_info']['bind'] == 'STB_GLOBAL')


def collect_x86(argv):
    """Units for the arm64 P of each program, with the context and entry recorded by x86 runs
    (RUN_DIR = corpus/results/<run>; its x86 request.native.o is mapped to the arm64 P of the same name)."""
    arm = {p.relative_to(ASTAGE): global_functions(p) for p in ASTAGE.glob('*/*.native.o') if p.parent.name != 'kprog-service'}
    by_hash = {}  # x86 object -> arm64 P with the same global function set (the x86 stage is rebuilt, so bytes differ)
    seen, rows, skipped = set(), [], 0
    for run in map(Path, argv.roots):
        logs = run/'details/shim-logs'
        app = next((p.name.split('.post_rejit')[0] for p in sorted(logs.glob('*.post_rejit.log*'))), 'unknown')
        for meta in sorted(logs.glob('kprog-verdicts/post-*/metadata.json')):
            d = meta.parent
            native, art = d/'generated/request.native.o', d/'generated/artifacts.json'
            if not native.is_file() or not art.is_file(): continue
            h = sha(native)
            if h not in by_hash:
                fx = global_functions(native)
                by_hash[h] = next(iter(r for r, f in arm.items() if f == fx), None)
            rel = by_hash[h]
            entry = json.loads(art.read_text())['symbol']
            if rel is None or entry not in arm[rel]: skipped += 1; continue
            key = (str(rel), entry, hashlib.sha256(meta.read_bytes()).hexdigest())
            if key in seen: continue
            seen.add(key); rows.append((2, app, entry, ASTAGE/rel, meta, f'x86-{run.name[-6:]}-{d.name}'))
    Path(argv.requests).write_text(''.join('\t'.join(map(str, r)) + '\n' for r in rows))
    print(f'{len(rows)} requests -> {argv.requests} ({skipped} without an arm64 P)')


def key(a):
    """Cache key of one request, computed in-process the way generate-post does, with the same environment as run."""
    import importlib.util
    env = unit_env(Path(a.bundle), a.btf); os.environ.update(env)  # the guest's compiler, native-link and packet-bounds
    spec = importlib.util.spec_from_file_location('trusted_service', Path(a.bundle)/'kprog/trusted_service.py')
    ts = importlib.util.module_from_spec(spec); sys.path.insert(0, str(Path(a.bundle)/'kprog')); spec.loader.exec_module(ts)
    context = ts.normalize(ts.strict_json(Path(a.meta).read_text())); context['maps'].sort(key=lambda i: i['name'])
    ident = ts.source_identities(2, QROOT/'usr/local/bin/native-link', None, ts.packet_bounds_compiler())  # the root's own tools
    print(ts.post_cache_key(2, Path(a.native).read_bytes(), a.entry, context, ident))


def unit_env(bundle, btf, clang=None):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', QEMU_LD_PREFIX=str(QROOT),
               QEMU_SET_ENV='LD_LIBRARY_PATH=/usr/lib/llvm-18/lib:/usr/lib/aarch64-linux-gnu',
               CLANG=str(bundle/'kprog/stock-path/bin/clang'),
               KPROG_REAL_CLANG=clang or str(QROOT/'usr/lib/llvm-18/bin/clang'),  # the key holds its version line and resource headers, not its bytes
               KPROG_ARM64_SYSROOT=str(QROOT), KPROG_KERNEL_BTF=btf)
    env.pop('KPROG_TRUSTED_COMPILE_STATE', None)
    return env


def unit(row, a):
    isa, app, entry, native, meta, label = row
    work = Path(a.work)/f'{app}.{label}'
    work.mkdir(parents=True, exist_ok=True)
    out = work/'generated'
    bundle = Path(a.bundle)
    env = unit_env(bundle, a.btf, a.clang)
    argv = ['nice', '-n', '10', 'python3', str(bundle/'kprog/trusted_service.py'), 'generate-post', isa, native, entry,
            meta, str(out), a.native_link, a.cache]
    t0 = time.monotonic()
    with (work/'run.log').open('wb') as log:
        rc = subprocess.run(argv, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT).returncode
    seconds = time.monotonic() - t0
    status, key, text = 'error', '', ''
    try:
        rec = json.loads((work/'cache.json').read_text())
        key, text = rec['key'], rec['error']
        status = 'generated' if rc == 0 and not text else 'error'
    except Exception as e:
        text = f'rc={rc} {e}'
    if status == 'error' and not text: text = (work/'run.log').read_text()[-400:]
    # cached_post stores failures too; only successes count as publishable B
    import shutil; shutil.rmtree(out, ignore_errors=True)
    return [app, entry, label, sha(native), status, f'{seconds:.1f}', key, rec.get('cache', '') if status != 'error' or key else '',
            ' '.join(text.strip().splitlines()[-1:])[:300]]


def run(a):
    rows = [l.rstrip('\n').split('\t') for l in Path(a.requests).read_text().splitlines() if l]
    Path(a.work).mkdir(parents=True, exist_ok=True); Path(a.cache).mkdir(parents=True, exist_ok=True)
    res = Path(a.results); res.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic(); done = 0
    with res.open('w') as f, cf.ThreadPoolExecutor(a.workers) as pool:
        f.write('app\tentry\tlabel\tnative_sha256\tstatus\tseconds\tkey\tcache\terror\n')
        for r in pool.map(lambda row: unit(row, a), rows):
            f.write('\t'.join(r) + '\n'); f.flush(); done += 1
            print(done, len(rows), r[4], r[5], flush=True)
    print(f'wall {time.monotonic() - t0:.1f}s', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); sub = p.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('collect-arm64'); c.add_argument('requests'); c.add_argument('roots', nargs='+')
    x = sub.add_parser('collect-x86'); x.add_argument('requests'); x.add_argument('roots', nargs='+')
    k = sub.add_parser('key')
    for n in ('bundle', 'native', 'entry', 'meta'): k.add_argument('--' + n, required=True)
    k.add_argument('--btf', default='/var/tmp/kprog-tmp/armroot/image-btf.bin')
    r = sub.add_parser('run'); r.add_argument('requests')
    for n in ('bundle', 'cache', 'work', 'results'): r.add_argument('--' + n, required=True)
    r.add_argument('--btf', default='/var/tmp/kprog-tmp/armroot/image-btf.bin'); r.add_argument('--workers', type=int, default=4)
    r.add_argument('--clang', help='compiler to run (default: the root\'s aarch64 clang under binfmt qemu, slow)')
    r.add_argument('--native-link', default=str(QROOT/'usr/local/bin/native-link'))
    a = p.parse_args()
    {'collect-arm64': collect, 'collect-x86': collect_x86, 'key': key, 'run': run}[a.cmd](a)
