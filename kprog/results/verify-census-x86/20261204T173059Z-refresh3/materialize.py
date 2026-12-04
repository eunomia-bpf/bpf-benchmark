from pathlib import Path
import json,os,shutil
R=Path('/workspaces/kprog-raw/xcensus22');active={l.split('\t')[2] for l in (R/'requests.tsv').read_text().splitlines()};made=0
for group in json.loads((R/'input-groups.json').read_text()):
 group=[r for r in group if r[2] in active]
 if len(group)<2:continue
 first=group[0];src=R/'gen'/(first[0]+'-'+first[2]);gp=src/'gen.json'
 if not gp.exists():continue
 g=json.loads(gp.read_text())
 if g['status'] in ('alias-wait','retained-accepted-no-generation'):continue
 for row in group[1:]:
  dst=R/'gen'/(row[0]+'-'+row[2]);out=dst/'gen.json'
  if out.exists() and json.loads(out.read_text())['status']!='alias-wait':continue
  dst.mkdir(exist_ok=True)
  for name in ['trusted_x86.bpf.o','trusted_x86.proof.o','generation.log','cache.json']:
   p=src/name;q=dst/name
   if p.exists() and not q.exists():os.link(p,q)
  if (src/'artifacts.json').exists():
   a=json.loads((src/'artifacts.json').read_text());a.update(simulator_object=str(dst/'trusted_x86.bpf.o'),native_proof_object=str(dst/'trusted_x86.proof.o'));(dst/'artifacts.json').write_text(json.dumps(a))
  rec=dict(g,run=row[0],app=row[1],post=row[2],entry=row[3],generation_mode='shared-identical-inputs',generation_representative=str(gp));tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps(rec));os.replace(tmp,out);made+=1
if made:print('shared identical-input generation records',made,flush=True)
