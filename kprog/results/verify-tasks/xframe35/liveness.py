from pathlib import Path
from collections import deque,defaultdict,Counter
import json,re,csv
raw=Path('/workspaces/kprog-raw/xframe35')
for req in ['post-MtIuQx','post-6yvtCV']:
 info=json.loads((raw/(req+'-representatives.json')).read_text());slots=[x['slot'] for x in info['representatives']];bits={s:1<<i for i,s in enumerate(slots)};full=(1<<len(slots))-1
 blocks={};parents=defaultdict(set);read_locs=set();active=False;current=None
 with Path(info['source']).open() as f:
  for l in f:
   if l.startswith('body:             |'):active=True;continue
   if not active:continue
   m=re.match(r'  bb\.(\d+)',l)
   if m:current=int(m[1]);blocks[current]={'use':0,'kill':0,'succ':[],'branches':[],'events':[]};continue
   if current is None:continue
   b=blocks[current]
   if l.lstrip().startswith('successors:'):
    b['succ']=[int(n) for n in re.findall(r'%bb\.(\d+)',l)]
    for n in b['succ']:parents[n].add(current)
   if re.match(r'\s+J(?!MP|AL)[A-Za-z0-9_]+ ',l):b['branches'].append(l.strip())
   m=re.search(r'%stack\.(\d+), (-?\d+)',l)
   if not m or int(m[1]) not in bits:continue
   bit=bits[int(m[1])];store=l.lstrip().startswith(('STD ','STD_imm ')) and int(m[2])==0
   load='= LDD ' in l and int(m[2])==0
   if store:b['kill']|=bit;b['events'].append((True,bit))
   elif load:
    b['use']|=bit & ~b['kill'];b['events'].append((False,bit));loc=re.search(r'debug-location !(\d+)',l)
    if loc:read_locs.add(loc[1])
 before=dict.fromkeys(blocks,0);after=dict(before);q=deque(blocks);queued=set(q)
 while q:
  n=q.popleft();queued.remove(n);b=blocks[n];live=0
  for t in b['succ']:live|=before[t]
  after[n]=live;incoming=b['use']|(live & ~b['kill'])
  if incoming!=before[n]:
   before[n]=incoming
   for p in parents[n]-queued:q.append(p);queued.add(p)
 records=[];hist=Counter();crossed=Counter()
 for n,b in blocks.items():
  for branch in b['branches']:
   loc=re.search(r'debug-location !(\d+)',branch)
   if not loc or loc[1] not in read_locs:continue
   # Include every branch at a representative-read source site, so packed tag tests and surrounding width/address conditions are all retained.
   live=after[n];live_slots=[s for s in slots if live & bits[s]];hist[len(live_slots)*8]+=1
   crossed.update(live_slots);records.append([n,loc[1],branch.split(', debug-location')[0],len(live_slots)*8,','.join(map(str,live_slots))])
 with (raw/(req+'-tag-site-liveness.tsv')).open('w') as f:
  w=csv.writer(f,delimiter='\t');w.writerow(['block','source_location','read_site_condition','live_representative_bytes','live_slots']);w.writerows(records)
 summary={'request':req,'basis':'conservative whole-cell CFG liveness; every condition sharing a representative-read source location, including tag and surrounding address/width tests','representative_bytes':len(slots)*8,'read_site_conditions':len(records),'live_bytes_histogram':dict(sorted(hist.items())),'representatives':[{'slot':s,'bytes':8,'conditions_crossed':crossed[s]} for s in slots]}
 (raw/(req+'-liveness-summary.json')).write_text(json.dumps(summary,indent=2));print(req,'conditions',len(records),'live bytes',dict(sorted(hist.items())),flush=True)
