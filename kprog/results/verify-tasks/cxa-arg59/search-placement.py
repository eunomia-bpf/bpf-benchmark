"""Measure legal private-frame placements on the captured interference graph."""
import json,random,time
from pathlib import Path
raw=Path('/workspaces/kprog-raw/cxa-arg57')

def search(path):
 graph=json.loads(path.read_text());webs=graph['webs'];adj=[set(x)for x in graph['neighbors']];n=len(webs)
 word_starts=sum(1<<k for k in range(0,8192,8))
 best=(graph['extent'],{int(k):v for k,v in graph['positions'].items()});rng=random.Random(90481)
 def extent(pos):return max(pos[i]+webs[i]['size']for i in pos)
 def validate(pos):
  for i,w in enumerate(webs):
   if pos[i]%w['alignment']:raise ValueError('unaligned placement')
   for j in adj[i]:
    if max(pos[i],pos[j])<min(pos[i]+w['size'],pos[j]+webs[j]['size']):raise ValueError('live-cell overlap')
 def place(order):
  pos={}
  for i in order:
   mask=(1<<webs[i]['size'])-1;busy=0
   for j in adj[i]&pos.keys():busy|=((1<<webs[j]['size'])-1)<<pos[j]
   offset=0
   while busy&(mask<<offset):offset+=webs[i]['alignment']
   pos[i]=offset
  return extent(pos),pos
 def simplify(seed):
  order=[];remaining=set(range(n));degrees=[len(x)for x in adj]
  ties=[rng.random()if seed else i for i in range(n)]
  while remaining:
   i=min(remaining,key=lambda j:(degrees[j],-webs[j]['size'],ties[j]));remaining.remove(i);order.append(i)
   for j in adj[i]&remaining:degrees[j]-=1
  return place(reversed(order))
 def saturated(seed):
  busy=[0]*n;remaining=set(range(n));pos={};ties=[rng.random()for _ in range(n)]
  while remaining:
   def key(i):
    mask=busy[i]
    if webs[i]['alignment']==8:
     for shift in [1,2,4]:mask|=mask>>shift
     mask&=word_starts
    return mask.bit_count(),len(adj[i])*(1+(0.2*ties[i]if seed%2 else 0)),ties[i]
   i=max(remaining,key=key);remaining.remove(i);offset=0;mask=(1<<webs[i]['size'])-1
   while busy[i]&(mask<<offset):offset+=webs[i]['alignment']
   pos[i]=offset;mask<<=offset
   for j in adj[i]&remaining:busy[j]|=mask
  return extent(pos),pos
 lower=0;lower_clique=[]
 for first in sorted(range(n),key=lambda i:-len(adj[i])):
  clique=[first];possible=set(adj[first])
  while possible:
   i=max(possible,key=lambda j:(len(adj[j]&possible),webs[j]['size']));clique.append(i);possible&=adj[i]
  weight=sum(webs[i]['size']for i in clique)
  if weight>lower:lower=weight;lower_clique=clique
 started=time.monotonic();trials=0
 for trial in range(96):
  result=simplify(trial)if trial<48 else saturated(trial)
  trials+=1
  if result[0]<best[0]:validate(result[1]);best=result
  if best[0]==lower:break
 validate(best[1]);report=dict(graph=path.name,source_commit=graph['source_commit'],webs=n,baseline=graph['extent'],best=best[0],clique_lower_bound=lower,lower_clique=[dict(index=i,**webs[i])for i in lower_clique],trials=trials,seconds=time.monotonic()-started,positions=best[1])
 (raw/(path.stem+'-search.json')).write_text(json.dumps(report)+'\n')
 print(json.dumps({k:v for k,v in report.items()if k not in {'positions','lower_clique'}}),flush=True)

if __name__=='__main__':
 import sys
 for path in map(Path,sys.argv[1:]):search(path)
