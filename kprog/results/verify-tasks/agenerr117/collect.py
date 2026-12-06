from pathlib import Path
import tarfile,json,bisect,subprocess
R=Path('/workspaces/kprog-raw/agenerr117');D=R/'diagnostic';D.mkdir(exist_ok=True)
with tarfile.open(R/'agenerr117-diagnostic-result.tar.gz') as t:
 for m in t:
  assert m.isfile() and '/' not in m.name and m.name not in {'.','..'}
  (D/m.name).write_bytes(t.extractfile(m).read())
identity=json.loads((D/'identity.json').read_text());assert identity['source_commit']=='9b12dc6811a4cb67997ea34157272e0c9279b338'
h=json.loads((D/'histogram.json').read_text());mapping=json.loads((R/'B-to-P.json').read_text());rows=mapping['kprobe/trusted'];indices=[v['B'] for v in rows]
for v in h['top']:
 q=bisect.bisect_right(indices,v['B'])-1
 v['source']=rows[q] if q>=0 else None
(R/'diagnostic-summary.json').write_text(json.dumps(h,indent=2)+'\n')
print('visits',h['captured_instruction_visits'],'distinct',h['distinct_instructions'])
for v in h['top'][:8]:print('B'+str(v['B']),'visits',v['visits'],'P',v['source']['P'] if v['source'] else None)
