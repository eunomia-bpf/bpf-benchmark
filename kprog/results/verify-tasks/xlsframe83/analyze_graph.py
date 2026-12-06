from pathlib import Path
import json,random,os,select
root=Path('/workspaces/kprog-raw/xlsframe83')
try:
 fd=os.pidfd_open(int((root/'measure.pid').read_text()));select.select([fd],[],[]);os.close(fd)
except ProcessLookupError:pass
x=json.loads((root/'graph.json').read_text());nb=x['neighbors'];n=len(nb);sizes={int(k):v for k,v in x['sizes'].items()};slots=x['slots']
def width(c):
 w={}
 for i,k in c.items():w[k]=max(w.get(k,0),sizes[slots[i]])
 return sum(w.values())
base={int(k):v for k,v in x['colors'].items()};rng=random.Random(83);rows=[];best=base
for trial in range(64):
 rank=list(range(n));rng.shuffle(rank);rank={v:i for i,v in enumerate(rank)}
 colors={};pending=set(range(n));sat=[set() for _ in range(n)]
 while pending:
  i=max(pending,key=lambda j:(len(sat[j]),nb[j].bit_count(),rank[j]))
  color=0
  while color in sat[i]:color+=1
  colors[i]=color;pending.remove(i)
  for j in pending:
   if nb[i]>>j&1:sat[j].add(color)
 assert all(colors[i]!=colors[j] for i in range(n) for j in range(i) if nb[i]>>j&1)
 rows.append(width(colors))
 if width(colors)<width(best):best=colors
clique=[]
for start in sorted(range(n),key=lambda i:-nb[i].bit_count()):
 c=[start];possible=nb[start]
 while possible:
  candidates=[i for i in range(n) if possible>>i&1]
  i=max(candidates,key=lambda j:(nb[j]&possible).bit_count());c.append(i);possible &= nb[i]
 if len(c)>len(clique):clique=c
result=dict(cells=n,baseline_bytes=width(base),minimum_variant_bytes=min(rows),maximum_variant_bytes=max(rows),variants=len(rows),best_colors=len(set(best.values())),clique_cells=len(clique),clique_slots=[slots[i] for i in clique],clique_bytes=sum(sizes[slots[i]] for i in clique))
(root/'graph-analysis.json').write_text(json.dumps(result,indent=2)+'\n');(root/'best-colors.json').write_text(json.dumps(best));print(json.dumps(result))
