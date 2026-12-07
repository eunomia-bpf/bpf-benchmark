from pathlib import Path
import re,gzip,collections,json
R=Path('/workspaces/kprog-raw/agenerr158');P=Path('/workspaces/kprog-raw/agenerr157/diagnostic/full-state.log.gz')
targets={43377,44317,45243,47098};values={b:collections.defaultdict(set) for b in targets};counts=collections.Counter();state={};anchor=None;anchors=collections.Counter();pattern=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=');inst=re.compile(r'^(\d+): \([a-f0-9]{2}\)')
def update(s,clear=False):
 if clear:state.clear()
 matches=list(pattern.finditer(s))
 for i,m in enumerate(matches):
  key=m[1].removesuffix('_w');v=s[m.end():matches[i+1].start() if i+1<len(matches) else len(s)].strip()
  state[key]=v
with gzip.open(P,'rt',errors='replace') as f:
 for line in f:
  if line.startswith('from '):update(line.split(':',1)[1],True);anchor=line.split(':',1)[0]
  m=inst.match(line)
  if m:
   b=int(m[1])
   if b in targets:
    counts[b]+=1;anchors[(b,anchor)]+=1
    for k,v in state.items():values[b][k].add(re.sub(r'id=\d+', 'id=*',v))
   if ';' in line:update(line.split(';',1)[1])
  elif re.match(r'^\d+: R',line):update(line.split(':',1)[1])
report={'source_capture':str(P),'method':'Replay instruction state annotations from branch full-state anchors; mark_precise backtracking is ignored. Register/stack fields are captured state, not an independent liveness proof. Scalar IDs are normalized only in the report.','joins':[]}
for b in sorted(targets):
 x={'B':b,'visits':counts[b],'anchors':[{ 'edge':a,'visits':n} for (bb,a),n in anchors.most_common() if bb==b][:8], 'differing':{k:sorted(v) for k,v in values[b].items() if len(v)>1},'fixed':{k:next(iter(v)) for k,v in values[b].items() if len(v)==1}}
 report['joins'].append(x)
 print('B',b,'visits',counts[b],'varying',','.join(x['differing']))
(R/'join-states.json').write_text(json.dumps(report,indent=2)+'\n')
