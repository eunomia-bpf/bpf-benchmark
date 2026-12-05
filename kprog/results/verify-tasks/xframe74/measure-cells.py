import collections, hashlib, json, re
from pathlib import Path
raw=Path('/workspaces/kprog-raw/xframe74')
layout=Path('/var/tmp/kprog-tmp/xframe73/candidate.layout.mir')
entries=[]; entry=''; stack=False; body=False; block=None
selected={}; counts=collections.Counter(); first={}; last={}
with layout.open() as f:
 for line in f:
  if line.startswith('stack:'):stack=True
  if line.startswith('body:'):
   stack=False; body=True
   selected={row['offset']:row for row in sorted(entries,key=lambda x:x['offset'])[:12]}
  if stack:
   if line.startswith('  - {'):entry=line.strip()
   elif entry:entry+=' '+line.strip()
   if entry and '}' in line:
    m={k:re.search(r'\b'+k+r': ([^,}]+)',entry) for k in ['id','offset','size','alignment']}
    if all(m.values()):entries.append({k:int(v[1]) for k,v in m.items()})
    entry=''
  if not body:continue
  m=re.match(r'  bb\.(\d+)',line)
  if m:block=int(m[1]);index=-1
  if line.startswith('    '):index+=1
  if '$r10' not in line:continue
  for offset in set(map(int,re.findall(r'\$r10, (-?\d+)',line))):
   if offset not in selected:continue
   counts[offset]+=1
   record=dict(block=block,index=index,instruction=line.strip())
   first.setdefault(offset,record);last[offset]=record
report=dict(source='76e3eae542900e29e1e838a376f31bfda74ab6dd',request='post-0s9h2j',frame_bytes=808,rounded_chain_bytes=832,
 cell_count=len(entries),size_histogram=dict(collections.Counter(x['size'] for x in entries)),
 deepest_cells=[dict(row,accesses=counts[offset],first=first.get(offset),last=last.get(offset)) for offset,row in selected.items()])
(raw/'frame-cells.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(dict(cells=len(entries),size_histogram=report['size_histogram'],deepest=[dict(id=x['id'],offset=x['offset'],accesses=x['accesses'],first_block=x['first']['block'] if x['first'] else None) for x in report['deepest_cells'][:6]])))
