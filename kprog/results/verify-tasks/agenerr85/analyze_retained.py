"""Summarize retained instruction states without submitting a program."""
import collections,gzip,json,re
from pathlib import Path
R=Path('/workspaces/kprog-raw/agenerr85')
selected=set(range(18876,18926))|set(range(26030,26051))|set(range(26546,26567))|set(range(23094,23120))
linepat=re.compile(r'^(\d+): (.*)'); regpat=re.compile(r'(?<!\S)(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
counts=collections.defaultdict(collections.Counter); values=collections.defaultdict(lambda:collections.defaultdict(lambda:collections.defaultdict(collections.Counter)))
shapes=collections.defaultdict(lambda:collections.defaultdict(collections.Counter));instructions={};aliases=collections.defaultdict(collections.Counter)
def normalize(st):
 st=re.sub(r'\s+refs=[0-9,]+','',st)
 st=re.sub(r'(?:id|ref_id|ref_obj_id)=\d+,?','',st)
 return st.replace('(,','(').replace(',,',',').strip()
with gzip.open('/workspaces/kprog-raw/agenerr84/diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=linepat.match(line)
  if not m or int(m[1]) not in selected:continue
  n=int(m[1]);body=m[2].strip()
  if re.match(r'^\([a-f0-9]{2}\)',body):
   kind='instruction';ins,_,st=body.partition(';');instructions.setdefault(n,ins.strip())
  elif regpat.match(body):kind='snapshot';st=body
  else:kind='note';st=''
  counts[n][kind]+=1
  if not st:continue
  ts=list(regpat.finditer(st));cs={};ids=collections.defaultdict(list)
  for i,t in enumerate(ts):
   raw=st[t.end():ts[i+1].start() if i+1<len(ts) else len(st)].strip();v=normalize(raw)
   values[n][kind][t[1]][v]+=1;cs[t[1]]=v
   for label,num in re.findall(r'\b(id|ref_id|ref_obj_id)=(\d+)',raw): ids[num].append(t[1]+':'+label)
  if ts:
   shapes[n][kind][json.dumps(cs,sort_keys=True)]+=1
   alias=sorted(sorted(v) for v in ids.values() if len(v)>1)
   aliases[n][json.dumps(alias)]+=1
out={'source_commit':'f90d6ed7965889ef8e78a9b07d759e0ef4dd72e6','capture':'/workspaces/kprog-raw/agenerr84/diagnostic/full-state.log.gz','normalization':'Numeric identities removed only from value histograms; alias equivalence patterns retained separately. Snapshot records and instruction records counted separately. These summaries do not assert that checker states can merge.','instructions':{str(n):{'counts':dict(counts[n]),'instruction':instructions.get(n),'normalized_shapes':{k:len(v) for k,v in shapes[n].items()},'alias_patterns':dict(aliases[n]),'values':{kind:{k:dict(v) for k,v in regs.items()} for kind,regs in values[n].items()}} for n in sorted(counts)}}
(R/'retained-state-values.json').write_text(json.dumps(out,indent=2)+'\n')
for n in [18905,18906,26034,26035,26036,26550,26551,26552,23115]:
 d=out['instructions'][str(n)];print('B'+str(n),d['counts'],'shapes',d['normalized_shapes'])
