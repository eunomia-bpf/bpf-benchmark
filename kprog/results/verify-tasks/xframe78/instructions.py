import collections,json,re
from pathlib import Path
r=Path('/workspaces/kprog-raw/xframe78');s=Path('/var/tmp/kprog-tmp/xframe78')
d=json.loads((r/'allocation-evidence.json').read_text())[0];counts=collections.Counter(x['slot'] for x in d['missing_full_definitions']);first={}
for x in d['missing_full_definitions']:first.setdefault(x['slot'],x)
want={(x['block'],x['index']):x['slot'] for x in first.values()};samples=[];block=None;index=-1;body=False
with (s/'combined.packed.mir').open() as f:
 for line in f:
  if line.startswith('body:             |'):body=True;continue
  if not body:continue
  m=re.match(r'  bb\.(\d+)[^:]*:',line)
  if m:block=int(m[1]);index=-1;continue
  if block is None:continue
  index+=1
  if (block,index) in want:samples.append(dict(slot=want[block,index],block=block,index=index,instruction=line.strip()))
report=dict(request='post-0s9h2j',word_bytes=8,clique_cells=len(d['clique_slots']),clique_bytes=d['clique_bytes'],excluded_slots=d['excluded'],excluded_bytes=8,minimum_under_current_word_graph=d['clique_bytes']+8,pinned_cells=len(counts),pinned_read_counts=dict(counts),first_pinned_reads=samples,most_referenced_cells=sorted(d['cells'],key=lambda x:-x['references'])[:8])
(r/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ['first_pinned_reads','pinned_read_counts','most_referenced_cells']}))
print(json.dumps(samples[:4]))
