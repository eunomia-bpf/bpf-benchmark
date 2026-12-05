import re,json,bisect,collections
from pathlib import Path
raw=Path('/workspaces/kprog-raw/copyhelper58');records=[]
for row in json.loads((raw/'frame-evidence.json').read_text()):
 p=Path(row['input_MIR']);text=p.read_text();meta=dict(re.findall(r'^  (!(?:\d+)) = (.*)',text,re.M));source=p.with_name('trusted_arm64.bpf.c' if row['request'].startswith('arm64') else 'trusted_x86.bpf.c');lines=source.read_text().splitlines();labels=[(i+1,m[1]) for i,l in enumerate(lines) if (m:=re.match(r'(?:x86|arm64)_l_([0-9a-fA-F]+):',l))];positions=[x[0] for x in labels];body=text.split('body:             |',1)[1].splitlines()
 def filename(scope):
  seen=set()
  while scope not in seen:
   seen.add(scope);s=meta.get(scope,'')
   if s.startswith('!DIFile('):return s
   m=re.search(r'file: (!(\d+))',s) or re.search(r'scope: (!(\d+))',s)
   if not m:return ''
   scope=m[1]
  return ''
 def locations(id):
  result=[];seen=set()
  while id not in seen:
   seen.add(id);s=meta.get(id,'');ln=re.search(r'line: (\d+)',s);scope=re.search(r'scope: (!(\d+))',s)
   if ln and scope and '.bpf.c' in filename(scope[1]):result.append(int(ln[1]))
   m=re.search(r'inlinedAt: (!(\d+))',s)
   if not m:break
   id=m[1]
  return result
 for f in row['functions']:
  for slot in f['peak']:
   if slot['offset']>-512:continue
   events=[]
   for e in slot['accesses']:
    m=re.search(r'debug-location (!(\d+))',e['instruction']);method='direct'
    if not m:
     nearby=body[max(0,e['line']-4):min(len(body),e['line']+3)];m=next((z for l in nearby if (z:=re.search(r'debug-location (!(\d+))',l))),None);method='adjacent'
    locs=locations(m[1]) if m else [];loc=locs[-1] if locs else None;idx=bisect.bisect_right(positions,loc)-1 if loc else -1;pc=labels[idx][1] if idx>=0 else None
    events.append(dict(body_line=e['line'],block=e['block'],method=method,source_line=loc,P_pc=pc))
   counts=collections.Counter(e['P_pc'] for e in events if e['P_pc']);record=dict(request=row['request'],input_MIR=str(p),source=str(source),slot=slot['input_slot'],offset=slot['offset'],accesses=events,pc_counts=dict(counts));records.append(record);print(row['request'].split('post-')[-1],slot['input_slot'],slot['offset'],'P PC',counts.most_common(4))
(raw/'source-evidence.json').write_text(json.dumps(records,indent=2)+'\n')
