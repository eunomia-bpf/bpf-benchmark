#!/usr/bin/env python3
"""Make root i-prev: root i (.cache/qemu-arm64-root) with the native P of Cilium, Katran, OTel and Tetragon taken from root B of arm64-prev-version-20261201.

Root i receipt: kprog/results/bench-path-diff-20261201/root-i-build/result.json. BCC and Tracee stay as in root i.
The new root is a real copy of it (the guest writes into its root), except artifacts/user/post-b-cache, which is a
hard-link tree (entries are published by rename; new entries land in the new directories only). Root i is only read.
Usage: build_root_i_prev.py STAGE_NATIVE_DIR NEWROOT RECEIPT_DIR
"""
import hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
STAGE, NEW, REC = (Path(a) for a in sys.argv[1:4])
ROOT = Path('/workspaces/repository'); H = ROOT / '.cache/qemu-arm64-root'
NATIVE = 'artifacts/user/native-bpf/arm64'
APPS = ['cilium', 'katran', 'otelcol-ebpf-profiler', 'tetragon']
def sha(p):
    with Path(p).open('rb') as s: return hashlib.file_digest(s, 'sha256').hexdigest()
REC.mkdir(parents=True, exist_ok=False)
hrec = json.loads((ROOT / 'kprog/results/bench-path-diff-20261201/root-i-build/result.json').read_text())
def verify_h():
    for rel, h in hrec['native_p_hashes'].items(): assert sha(H / NATIVE / rel) == h, rel
    assert sha(H / 'usr/local/bin/native-link') == hrec['native_link']['sha256']
    assert sha(H / 'usr/local/lib/bpfrejit/libnative_loader.so') == hrec['loader']['sha256']
verify_h()
assert not NEW.exists(); NEW.mkdir(parents=True)
def cp(src, dst, *flags): subprocess.run(['cp', '-a', *flags, str(src), str(dst)], check=True)
for e in sorted(H.iterdir()):
    if e.name != 'artifacts': cp(e, NEW / e.name)
(NEW / 'artifacts').mkdir(); shutil.copystat(H / 'artifacts', NEW / 'artifacts')
for e in sorted((H / 'artifacts').iterdir()):
    if e.name != 'user': cp(e, NEW / 'artifacts' / e.name)
(NEW / 'artifacts/user').mkdir(); shutil.copystat(H / 'artifacts/user', NEW / 'artifacts/user')
for e in sorted((H / 'artifacts/user').iterdir()):
    cp(e, NEW / 'artifacts/user' / e.name, *(['-l'] if e.name == 'post-b-cache' else []))
changes = {}
for app in APPS:
    d = NEW / NATIVE / app; old = {p.name: sha(p) for p in d.iterdir()}
    for p in d.iterdir(): p.unlink()
    new = {}
    for p in sorted((STAGE / app).iterdir()):
        shutil.copyfile(p, d / p.name); os.chmod(d / p.name, 0o644); new[p.name] = sha(p)
    changes[app] = dict(root_h_files=len(old), new_files=len(new), only_in_root_h=sorted(set(old) - set(new)),
                        only_in_new=sorted(set(new) - set(old)), objects_equal_to_root_h=sorted(n for n in new if old.get(n) == new[n] and n != 'manifest.json'))
# every other file of the P directory equals root i's
untouched = {}
for p in sorted((H / NATIVE).rglob('*')):
    rel = p.relative_to(H / NATIVE)
    if p.is_file() and rel.parts[0] not in APPS:
        assert sha(p) == sha(NEW / NATIVE / rel), rel; untouched[str(rel)] = 1
verify_h()
tree = '\n'.join(f'{p.relative_to(NEW / NATIVE)} {sha(p)}' for p in sorted((NEW / NATIVE).rglob('*')) if p.is_file())
(REC / 'native-bpf-arm64.sha256').write_text(tree + '\n')
rec = dict(root_h=str(H), new_root=str(NEW), apps=APPS, changes=changes, untouched_files=len(untouched),
           native_tree_sha256=hashlib.sha256(tree.encode()).hexdigest())
(REC / 'result.json').write_text(json.dumps(rec, indent=1) + '\n')
print(json.dumps({k: v for k, v in rec.items() if k != 'changes'}, indent=1))
