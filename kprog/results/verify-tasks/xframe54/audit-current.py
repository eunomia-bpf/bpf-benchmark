from pathlib import Path
from collections import Counter
import subprocess,json,shutil
root=Path('/var/tmp/kprog-tmp/xframe54');out=Path('/workspaces/kprog-raw/xframe54')
for d in root.glob('*post-*/cache/.build-*/generated'):
 post=d.parts[-4][-11:]
 for stage in ['bounds-input','bounds']:
  p=d/f'trusted_x86.bpf.{stage}.bc'
  if not p.exists():continue
  snap=root/f'{post}-{stage}.bc';shutil.copyfile(p,snap)
  dest=out/f'{post}-{stage}-allocas.jsonl'
  with dest.open('w') as f: subprocess.run([str(root/'audit'),str(snap)],stdout=f,check=True,stdin=subprocess.DEVNULL)
  rows=[json.loads(x) for x in dest.read_text().splitlines()]
  ptrs=[x for x in rows if x['type']=='ptr']
  print(post,stage,'allocas',len(rows),'pointer-cells',len(ptrs),'eligible',sum(x['candidate_eligible'] for x in ptrs),'volatile',sum(x['volatile_accesses'] for x in ptrs),'excluded-opcodes',dict(Counter(u['opcode'] for r in ptrs if not r['candidate_eligible'] for u in r['uses'])))
