from pathlib import Path
import json,tarfile,hashlib
R=Path('/workspaces/kprog-raw/agenerr108');a=R/'agenerr108-diagnostic-result.tar.gz';d=R/'diagnostic';d.mkdir(exist_ok=True)
with tarfile.open(a) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name and m.name not in ('.','..')
  p=d/m.name
  with t.extractfile(m) as src,p.open('wb') as out:
   import shutil
   shutil.copyfileobj(src,out)
identity=json.loads((d/'identity.json').read_text());assert identity['source_commit']=='346e03caa9320993b4d29ecdbb2cff0780bc786f'
assert identity['Image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
assert identity['verify_b_sha256']=='3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c'
h=json.loads((d/'histogram.json').read_text());mapping=json.loads((R/'B-source-map.json').read_text());tops=[]
for x in h['top']:
 tops.append(dict(B=x['B'],visits=x['visits'],instruction=x['instruction'],mapping=mapping.get(str(x['B'])),differing_registers=list(x['differing'])))
s=dict(diagnostic_only=True,indexed_verdict_unchanged=True,identity=identity,captured_records=h['captured_instruction_visits'],distinct_instructions=h['distinct_instructions'],top=tops)
(R/'analysis-summary.json').write_text(json.dumps(s,indent=2)+'\n');(R/'collect.done').write_text('complete\n')
print(json.dumps(dict(captured_records=s['captured_records'],distinct_instructions=s['distinct_instructions'],top=tops[:3])))
