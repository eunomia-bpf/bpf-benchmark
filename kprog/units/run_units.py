#!/usr/bin/env python3
"""Per-program verification units: generate B for many programs in parallel.

  run_units.py collect-arm64 REQUESTS.tsv EVIDENCE_ROOT...
      One request per recorded kprog-verdicts evidence directory
      (post-*/metadata.json + generated/request.native.o + generated/artifacts.json).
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
        for meta in sorted(root.rglob('kprog-verdicts/post-*/metadata.json')):
            d = meta.parent
            native, art = d/'generated/request.native.o', d/'generated/artifacts.json'
            if not native.is_file() or not art.is_file(): continue
            entry = json.loads(art.read_text())['symbol']
            app = next((p.name.split('.post_rejit')[0] for p in sorted(d.parent.parent.glob('*.post_rejit.log*'))), 'unknown')
            key = (sha(native), entry, hashlib.sha256(meta.read_bytes()).hexdigest())
            if key in seen: continue
            seen.add(key); rows.append((2, app, entry, native, meta, d.name))
    out.write_text(''.join('\t'.join(map(str, r)) + '\n' for r in rows))
    print(f'{len(rows)} requests -> {out}')


def unit(row, a):
    isa, app, entry, native, meta, label = row
    work = Path(a.work)/f'{app}.{label}'
    work.mkdir(parents=True, exist_ok=True)
    out = work/'generated'
    bundle = Path(a.bundle)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', QEMU_LD_PREFIX=str(QROOT),
               QEMU_SET_ENV='LD_LIBRARY_PATH=/usr/lib/llvm-18/lib:/usr/lib/aarch64-linux-gnu',
               CLANG=str(bundle/'kprog/stock-path/bin/clang'), KPROG_REAL_CLANG='/usr/lib/llvm-18/bin/clang',
               KPROG_ARM64_SYSROOT=str(QROOT), KPROG_KERNEL_BTF=a.btf)
    env.pop('KPROG_TRUSTED_COMPILE_STATE', None)
    argv = ['nice', '-n', '10', 'python3', str(bundle/'kprog/trusted_service.py'), 'generate-post', isa, native, entry,
            meta, str(out), str(QROOT/'usr/local/bin/native-link'), a.cache]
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
    r = sub.add_parser('run'); r.add_argument('requests')
    for n in ('bundle', 'cache', 'work', 'results'): r.add_argument('--' + n, required=True)
    r.add_argument('--btf', default='/var/tmp/kprog-tmp/armroot/image-btf.bin'); r.add_argument('--workers', type=int, default=4)
    a = p.parse_args()
    collect(a) if a.cmd == 'collect-arm64' else run(a)
