from pathlib import Path
import subprocess, json, struct, sys
from elftools.elf.elffile import ELFFile
R = Path('/workspaces/kprog-raw/atetframe364')
key = 'arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ'
G = R / 'gen' / key
B = G / 'trusted_arm64.bpf.o'
old = Path('/workspaces/kprog-raw/atetframe360/gen') / key / 'trusted_arm64.bpf.o'
meta = json.loads((G / 'gen.json').read_text())
import hashlib
sys.path.insert(0, '/workspaces/.agent-state/kprog-lanes/coordinator/tools')
from vindex import request_context
row=(R/'requests.tsv').read_text().splitlines()[0].split('\t')
context=request_context(row,json.loads((G/'artifacts.json').read_text()),hashlib.sha256(Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest(),json.loads((Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(key+'.json')).read_text()))
(R/'JJoagQ.context.json').write_text(json.dumps(context,indent=2)+'\n')
recipes = []

def collect_pairs(value):
    if isinstance(value, dict):
        if 'pair_root' in value:
            recipes.append(value)
        for item in value.values():
            collect_pairs(item)
    elif isinstance(value, list):
        for item in value:
            collect_pairs(item)
collect_pairs(json.loads((G / 'artifacts.json').read_text()))
(R / 'candidate-pair-recipes.json').write_text(json.dumps({'count': len(recipes), 'recipes': recipes}, indent=2) + '\n')
frames = {}
with B.open('rb') as f:
    for s in ELFFile(f).iter_sections():
        if not s['sh_flags'] & 4 or not s['sh_size']:
            continue
        data = s.data()
        depth = 0
        for i in range(0, len(data), 8):
            op, r, off, imm = struct.unpack_from('<BBhi', data, i)
            if op & 7 == 1 and r >> 4 == 10 or (op & 7 in (2, 3) and r & 15 == 10):
                depth = max(depth, -off)
        frames[s.name] = {'instructions': len(data) // 8, 'direct_fp_depth': depth}
(R / 'candidate-frame.json').write_text(json.dumps(frames, indent=2) + '\n')
rounded_chain = sum(((v['direct_fp_depth'] + 31) // 32 * 32 for v in frames.values()))
if rounded_chain > 512:
    (R / 'finish-status.json').write_text(json.dumps(dict(status='frame exceeds 512', rounded_chain=rounded_chain, frames=frames)) + '\n')
    print('frame exceeds 512', rounded_chain)
    sys.exit(0)
p = subprocess.run(['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py', str(old), str(B)], capture_output=True, text=True, stdin=subprocess.DEVNULL)
(R / 'candidate-bsame.txt').write_text(p.stdout + p.stderr)
if p.returncode not in (0, 1):
    raise RuntimeError(p.stdout + p.stderr)
if p.stdout.startswith('same'):
    print('same; retain refusal without loading')
    sys.exit(0)
p = subprocess.run(['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py', 'claim', str(B), str(R / 'JJoagQ.context.json'), 'atetframe364'], capture_output=True, text=True, stdin=subprocess.DEVNULL)
(R / 'claim.rc').write_text(str(p.returncode) + '\n')
(R / 'claim.json').write_text(p.stdout)
(R / 'claim.stderr').write_text(p.stderr)
print('different; claim exit', p.returncode, 'frames', frames)
if p.returncode == 1:
    subprocess.run(['python3', str(R / 'prepare.py')], check=True, stdin=subprocess.DEVNULL)
elif p.returncode not in (0, 3):
    raise RuntimeError(p.stderr)
