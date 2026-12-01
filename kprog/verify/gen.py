#!/usr/bin/env python3
"""Generate B at HEAD for each request of requests.tsv with the existing generator (trusted_service.py generate-post).

usage: gen.py REQUESTS.tsv OUT_DIR SCRATCH_DIR WORKERS
Per request OUT_DIR/<run>-<post>/ keeps trusted_x86.bpf.o, artifacts.json, generation.log, cache.json and gen.json
(status, seconds, error line). Compiler intermediates live in SCRATCH_DIR and are removed per request.
"""
import json, os, shutil, subprocess, sys, time
import concurrent.futures as cf
from pathlib import Path
ROOT = Path('/workspaces/repository')
LINK = ROOT / 'kprog/x86/native_lab/native_link/target/release/native-link'
TIMEOUT = 7200

def one(row, out, scratch):
    run, app, post, entry, native, meta = row[:6]
    key = f'{run}-{post}'
    dst = Path(out) / key
    if (dst / 'gen.json').exists(): return key, json.loads((dst / 'gen.json').read_text())['status']
    work = Path(scratch) / key
    shutil.rmtree(work, ignore_errors=True); work.mkdir(parents=True)
    dst.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    try:
        p = subprocess.run(['python3', str(ROOT / 'kprog/trusted_service.py'), 'generate-post', '1', native, entry, meta,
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
    for name in ('trusted_x86.bpf.o', 'artifacts.json'):
        if status == 'generated' and (g / name).is_file(): shutil.copyfile(g / name, dst / name)
    for name in ('generation.log', 'cache.json'):
        if (work / name).is_file(): shutil.copyfile(work / name, dst / name)
    if status == 'generated':
        art = json.loads((dst / 'artifacts.json').read_text())
        art['simulator_object'] = str(dst / 'trusted_x86.bpf.o')
        (dst / 'artifacts.json').write_text(json.dumps(art))
    err = error.strip().splitlines()
    (dst / 'gen.json').write_text(json.dumps(dict(run=run, app=app, post=post, entry=entry, status=status, seconds=round(seconds, 1),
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
