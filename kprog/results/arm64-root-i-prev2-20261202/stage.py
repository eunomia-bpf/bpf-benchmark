#!/usr/bin/env python3
"""Replace the previous historical-P root with the four rebuilt application directories."""
import hashlib, json, os, shutil, subprocess
from pathlib import Path

REPO = Path('/workspaces/repository')
OUT = REPO / 'kprog/results/arm64-root-i-prev2-20261202'
PREV = Path('/workspaces/kprog-raw/arm64-root-i-prev-20261202')
DEST = Path('/workspaces/kprog-raw/arm64-root-i-prev2-20261202')
ROOT_I = REPO / '.cache/qemu-arm64-root'
STAGE = Path('/var/tmp/kprog-tmp/rootiprev2/build/arm64/stage')
NATIVE = Path('artifacts/user/native-bpf/arm64')
APPS = ['cilium', 'katran', 'otelcol-ebpf-profiler', 'tetragon']

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def inventory(root):
    return {str(p.relative_to(root / NATIVE)): sha(p)
            for p in sorted((root / NATIVE).rglob('*')) if p.is_file()}

def counts(root):
    return {app: {'objects': len(list((root / NATIVE / app).glob('*.native.o'))),
                  'programs': len(json.loads((root / NATIVE / app / 'manifest.json').read_text())['objects'])}
            for app in APPS}

before_i = inventory(ROOT_I)
before_prev = inventory(PREV)
before_counts = counts(PREV)
expected_i = json.loads((REPO / 'kprog/results/bench-path-diff-20261201/root-i-build/result.json').read_text())
assert before_i == expected_i['native_p_hashes']
runtime = ['usr/local/bin/native-link', 'usr/local/lib/bpfrejit/libnative_loader.so']
assert all(sha(PREV / p) == sha(ROOT_I / p) for p in runtime)
expected_build = dict(line.split('  ', 1)[::-1] for line in (OUT / 'built.sha256').read_text().splitlines())
assert len(expected_build) == 105
assert all(sha(STAGE / p) == h for p, h in expected_build.items())
assert PREV.is_dir() and not DEST.exists()
# Both named paths are direct children of the authorized PVC product directory.
assert PREV.parent.resolve() == DEST.parent.resolve() == Path('/workspaces/kprog-raw').resolve()
os.rename(PREV, DEST)
# The base gained its separate verification entry after the previous root copy.
shutil.copy2(ROOT_I / 'verify-init', DEST / 'verify-init')
for app in APPS:
    target = DEST / NATIVE / app
    assert target.resolve().parent == (DEST / NATIVE).resolve()
    shutil.rmtree(target)
    shutil.move(str(STAGE / app), target)
after = inventory(DEST)
assert all(after[p] == h for p, h in expected_build.items())
assert {p: h for p, h in after.items() if p.split('/')[0] not in APPS} == {
    p: h for p, h in before_i.items() if p.split('/')[0] not in APPS}
assert inventory(ROOT_I) == before_i
assert all(sha(DEST / p) == sha(ROOT_I / p) for p in runtime)
(OUT / 'root-before.sha256').write_text(''.join(f'{h}  {p}\n' for p, h in before_prev.items()))
(OUT / 'root-after.sha256').write_text(''.join(f'{h}  {p}\n' for p, h in after.items()))
(OUT / 'root-receipt.json').write_text(json.dumps({
    'root': str(DEST), 'replaced_root': str(PREV), 'base': str(ROOT_I),
    'before': before_counts, 'after': counts(DEST),
    'root_i_p_unchanged': True, 'native_link_sha256': sha(DEST / runtime[0]),
    'loader_sha256': sha(DEST / runtime[1])}, indent=2) + '\n')
with (OUT / 'root-diff-vs-root-i.txt').open('w') as f:
    subprocess.run(['taskset', '-c', '16-19', 'rsync', '-rlpcni', '--delete',
                    '--exclude=/artifacts/user/post-b-cache/', str(ROOT_I) + '/', str(DEST) + '/'],
                   check=True, stdin=subprocess.DEVNULL, stdout=f)
print(json.dumps(counts(DEST)), flush=True)
