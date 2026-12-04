import sys,json,hashlib
from pathlib import Path
from elftools.elf.elffile import ELFFile
D=Path('/workspaces/kprog-raw/xregress4');records=[]
for candidate in ('copy-cells','nibble-cells','two-phase-cells','readonly-cells','identity-cells'):
 d=D/candidate
 if not (d/'gen').exists():continue
 comparisons={r['post']:r for r in json.loads((d/'comparisons.json').read_text())} if (d/'comparisons.json').exists() else {}
 for p in sorted((d/'gen').glob('*/gen.json')):
  g=json.loads(p.read_text());key=p.parent.name;post=g['post'];r=dict(candidate=candidate,post=post,generation=g['status'],source_commit=g['source_commit'],seconds=g['seconds'],error=g.get('error',''))
  if g['status']=='generated':
   b=p.parent/'trusted_x86.bpf.o';proof=p.parent/'trusted_x86.proof.o';old=Path('/workspaces/kprog-raw/xregress3/loop-tags/gen')/key/proof.name
   with b.open('rb') as f:r['B_slots']=sum(s['sh_size']//8 for s in ELFFile(f).iter_sections() if s['sh_flags']&4)
   r.update(B=str(b),B_sha256=hashlib.sha256(b.read_bytes()).hexdigest(),P_same=proof.read_bytes()==old.read_bytes(),P_sha256=hashlib.sha256(proof.read_bytes()).hexdigest())
   v=d/'verdicts'/(key+'.json');c=comparisons.get(post)
   if v.exists():
    vr=json.loads(v.read_text());r.update(verdict=vr['status'],log=str(v.with_suffix('.log.gz')),first_load=True)
   elif c and c['index'].get('verdict'):r.update(verdict=c['index']['verdict'],log=c['index']['log'],first_load=False)
   if c:r.update(comparison=c['comparison'],old_B=c['old'],index=c['index'])
  records.append(r)
(D/'programs.json').write_text(json.dumps(records,indent=2))
for r in records:print(r['candidate'],r['post'],r['generation'],r.get('B_slots',''),r.get('verdict','pending'),r.get('first_load',''))
