#!/usr/bin/env python3
"""Inside an x86 guest on the kprog kernel: load B of each request with the stock verifier.

usage: verify_guest.py REQUESTS.tsv GEN_DIR OUT_DIR WORKERS INNER_DIR
For each request whose B was generated (GEN_DIR/<run>-<post>/gen.json status generated): create maps of the
metadata's recorded shape and globals (map-in-map outer maps with the inner template the application created them with,
INNER_DIR/<run>-<post>.json from inner_shapes.py), then run
verify-b (verify_b.cpp: the loader library's verify-only path, B relocated against those maps, bpf_prog_load, no native image) and write
OUT_DIR/<run>-<post>.json (rc, errno line) and OUT_DIR/<run>-<post>.log.gz (loader stdout/stderr, verifier log in full).
Each OUT_DIR serves one invocation; existing results or a prior invocation cause an error before any load.
"""
import ctypes as c, gzip, json, os, subprocess, sys
import concurrent.futures as cf
from pathlib import Path
ARM = os.environ.get('ARCH') == 'arm64'  # arm64 guest: its own verify-b build, the arm64 root's native-link, bpf syscall 280
LOADER = os.environ.get('VERIFY_B') or '/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b'
LINK = '/usr/local/bin/native-link' if ARM else '/workspaces/repository/kprog/x86/native_lab/native_link/target/release/native-link'
libc = c.CDLL(None, use_errno=True)
libc.syscall.restype = c.c_long
SYS_BPF = 280 if ARM else 321

def bpf(cmd, attr):
    buf = c.create_string_buffer(attr, 128)
    r = libc.syscall(SYS_BPF, cmd, buf, 128)
    if r < 0: raise OSError(c.get_errno(), os.strerror(c.get_errno()))
    return r

def u32s(*v): return b''.join(x.to_bytes(4, 'little') for x in v)

def create(m, name, globals_=None, inner_shapes=None):
    inner = 0
    if m['map_type'] in (12, 13):
        inner = create(inner_shapes[name], 'inner')
    attr = u32s(m['map_type'], m['key_size'], m['value_size'], m['max_entries'], m['map_flags'], inner, 0) + name.encode()[:15].ljust(16, b'\0')
    fd = bpf(0, attr)
    if inner: os.close(inner)
    # recorded constants: the symbol's global written at its value offset; maps with BPF_F_RDONLY_PROG are frozen as the application's were
    off, hexval = m.get('value_offset'), (globals_ or {}).get(name)
    if m['map_type'] == 2 and off is not None and hexval is not None:
        value = bytearray(m['value_size']); raw = bytes.fromhex(hexval); value[off:off + len(raw)] = raw
        key, val = c.create_string_buffer(4), c.create_string_buffer(bytes(value), len(value))
        bpf(2, u32s(fd, 0) + c.addressof(key).to_bytes(8, 'little') + c.addressof(val).to_bytes(8, 'little') + (0).to_bytes(8, 'little'))
    if m['map_type'] == 2 and m['map_flags'] & 0x80: bpf(22, u32s(fd))
    return fd

def map_id(fd):
    info = c.create_string_buffer(256)
    bpf(15, u32s(fd, 256) + (c.addressof(info)).to_bytes(8, 'little'))
    return int.from_bytes(info.raw[4:8], 'little')

def kernel_version(obj_path):
    # libbpf fills its virtual LINUX_KERNEL_VERSION extern from this guest.
    lib = c.CDLL('libbpf.so.1', use_errno=True)
    lib.bpf_object__open_file.argtypes = [c.c_char_p, c.c_void_p]
    lib.bpf_object__open_file.restype = c.c_void_p
    lib.bpf_object__kversion.argtypes = [c.c_void_p]
    lib.bpf_object__kversion.restype = c.c_uint
    lib.bpf_object__close.argtypes = [c.c_void_p]
    obj = lib.bpf_object__open_file(os.fsencode(obj_path), None)
    if not obj: raise OSError(c.get_errno(), 'open B for kernel version')
    try:
        version = lib.bpf_object__kversion(obj)
        if not version: raise ValueError('libbpf could not resolve kernel version')
        return version.to_bytes(4, 'little').hex()
    finally:
        lib.bpf_object__close(obj)

def one(row, gen, out, inner_dir):
    run, app, post, entry, native, meta = row[:6]
    key = f'{run}-{post}'
    g = Path(gen) / key
    try:
        if json.loads((g / 'gen.json').read_text())['status'] != 'generated': return
    except FileNotFoundError: return
    md = json.loads(Path(meta).read_text())
    art = json.loads((g / 'artifacts.json').read_text())
    shapes_file = Path(inner_dir) / f'{key}.json'
    inner_shapes = json.loads(shapes_file.read_text()) if shapes_file.exists() else {}
    for m in md['maps']:
        if m['map_type'] in (12, 13) and m['name'] not in inner_shapes:
            raise SystemExit(f'{key}: missing recorded inner shape for map {m["name"]}')
    fds, triples = [], []
    rec = dict(key=key, app=app, entry=entry)
    globals_ = dict(md.get('globals', {}))
    if 'LINUX_KERNEL_VERSION' not in globals_ and any(m['name'] == 'LINUX_KERNEL_VERSION' for m in md['maps']):
        globals_['LINUX_KERNEL_VERSION'] = kernel_version(art['simulator_object'])
        rec['resolved_globals'] = {'LINUX_KERNEL_VERSION': globals_['LINUX_KERNEL_VERSION']}
    try:
        for m in md['maps']:
            fd = create(m, m['name'], globals_, inner_shapes); fds.append(fd)
            triples += [m['name'], map_id(fd), 'null' if m.get('value_offset') is None else m['value_offset']]
    except OSError as e:
        rec.update(status='map-create-failed', error=f'{e}'); (Path(out) / (key + '.json')).write_text(json.dumps(rec)); return
    argv = [LOADER, native, entry, art['native_proof_object'], art['simulator_object'], art['simulator_program'], LINK, md['prog_type']] + triples
    env = dict(os.environ, VERIFY_B_EXPECTED_ATTACH=row[7] or '0', VERIFY_B_ATTACH_BTF_ID=row[8] or '0')
    p = subprocess.run([str(x) for x in argv], env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors='replace')
    for fd in fds: os.close(fd)
    rec.update(rc=p.returncode, status='accepted' if p.returncode == 0 else 'refused' if p.returncode == 2 else 'load-error')
    with gzip.open(Path(out) / (key + '.log.gz'), 'wt') as f:
        f.write('--- stdout\n' + p.stdout + '--- stderr\n' + p.stderr)
    (Path(out) / (key + '.json')).write_text(json.dumps(rec))

def prepare_output(rows, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    keys = [f'{r[0]}-{r[2]}' for r in rows]
    if len(keys) != len(set(keys)):
        raise SystemExit('duplicate request in guest run')
    if any(out.glob('*.json')) or any(out.glob('*.log.gz')):
        raise SystemExit(f'{out}: existing guest results; use a fresh output directory')
    try:
        with (out / '.verify-guest-run').open('x') as f:
            f.write(chr(10).join(keys) + chr(10))
    except FileExistsError:
        raise SystemExit(f'{out}: prior guest invocation; use a fresh output directory')

if __name__ == '__main__':
    req, gen, out, workers, inner_dir = sys.argv[1:6]
    rows = [l.rstrip('\n').split('\t') for l in Path(req).read_text().splitlines()]
    rows = [r for r in rows if r[3]]
    prepare_output(rows, out)
    with cf.ThreadPoolExecutor(int(workers)) as pool:
        for i, _ in enumerate(pool.map(lambda r: one(r, gen, out, inner_dir), rows)):
            print(i + 1, len(rows), flush=True)
