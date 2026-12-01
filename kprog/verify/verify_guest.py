#!/usr/bin/env python3
"""Inside an x86 guest on the kprog kernel: load B of each request with the stock verifier.

usage: verify_guest.py REQUESTS.tsv GEN_DIR OUT_DIR WORKERS
For each request whose B was generated (GEN_DIR/<run>-<post>/gen.json status generated): create maps of the
metadata's recorded shape (inner maps for map-in-map), then run `trusted-native-loader verify` (the loader's
verify-only path: B relocated against those maps, bpf_prog_load, no native image) and write
OUT_DIR/<run>-<post>.json (rc, errno line) and OUT_DIR/<run>-<post>.log.gz (loader stdout/stderr, verifier log in full).
"""
import ctypes as c, gzip, json, os, subprocess, sys
import concurrent.futures as cf
from pathlib import Path
LOADER = '/workspaces/repository/runner/build-llvmbpf/native_loader/trusted-native-loader'
LINK = '/workspaces/repository/kprog/x86/native_lab/native_link/target/release/native-link'
libc = c.CDLL(None, use_errno=True)
libc.syscall.restype = c.c_long
SYS_BPF = 321

def bpf(cmd, attr):
    buf = c.create_string_buffer(attr, 128)
    r = libc.syscall(SYS_BPF, cmd, buf, 128)
    if r < 0: raise OSError(c.get_errno(), os.strerror(c.get_errno()))
    return r

def u32s(*v): return b''.join(x.to_bytes(4, 'little') for x in v)

def create(m, name):
    inner = 0
    if m['map_type'] in (12, 13):
        inner = create(m['inner_map'], 'inner')
    attr = u32s(m['map_type'], m['key_size'], m['value_size'], m['max_entries'], m['map_flags'], inner, 0) + name.encode()[:15].ljust(16, b'\0')
    fd = bpf(0, attr)
    if inner: os.close(inner)
    return fd

def map_id(fd):
    info = c.create_string_buffer(256)
    bpf(15, u32s(fd, 256) + (c.addressof(info)).to_bytes(8, 'little'))
    return int.from_bytes(info.raw[4:8], 'little')

def one(row, gen, out):
    run, app, post, entry, native, meta, _ = row
    key = f'{run}-{post}'
    g = Path(gen) / key
    try:
        if json.loads((g / 'gen.json').read_text())['status'] != 'generated': return
    except FileNotFoundError: return
    md = json.loads(Path(meta).read_text())
    art = json.loads((g / 'artifacts.json').read_text())
    fds, triples = [], []
    rec = dict(key=key, app=app, entry=entry)
    try:
        for m in md['maps']:
            fd = create(m, m['name']); fds.append(fd)
            triples += [m['name'], map_id(fd), 'null' if m.get('value_offset') is None else m['value_offset']]
    except OSError as e:
        rec.update(status='map-create-failed', error=f'{e}'); (Path(out) / (key + '.json')).write_text(json.dumps(rec)); return
    argv = [LOADER, 'verify', 0, 1, 0, native, entry, art['native_proof_object'], art['simulator_object'], art['simulator_program'], LINK,
            0, 0, 0, 0, 0, 0, md['prog_type'], 1, 0, 0] + triples
    p = subprocess.run([str(x) for x in argv], stdin=subprocess.DEVNULL, capture_output=True, text=True, errors='replace')
    for fd in fds: os.close(fd)
    rec.update(rc=p.returncode, status='accepted' if p.returncode == 0 else 'refused' if p.returncode == 2 else 'load-error')
    with gzip.open(Path(out) / (key + '.log.gz'), 'wt') as f:
        f.write('--- stdout\n' + p.stdout + '--- stderr\n' + p.stderr)
    (Path(out) / (key + '.json')).write_text(json.dumps(rec))

if __name__ == '__main__':
    req, gen, out, workers = sys.argv[1:5]
    Path(out).mkdir(parents=True, exist_ok=True)
    rows = [l.rstrip('\n').split('\t') for l in Path(req).read_text().splitlines()]
    rows = [r for r in rows if r[3] and not (Path(out) / f'{r[0]}-{r[2]}.json').exists()]
    with cf.ThreadPoolExecutor(int(workers)) as pool:
        for i, _ in enumerate(pool.map(lambda r: one(r, gen, out), rows)):
            print(i + 1, len(rows), flush=True)
