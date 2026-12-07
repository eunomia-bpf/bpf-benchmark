"""Attribute visits to natural loops and retain incoming-state targets."""
import bisect, collections, csv, json, re, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe165')
B=Path('/workspaces/kprog-raw/xframe163/rdi/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o')
with B.open('rb') as f:
 e=ELFFile(f); ins=list(struct.iter_unpack('<BBhi',e.get_section_by_name('kprobe/trusted').data()))
n=len(ins); leaders={0}; branches={}
for b,(op,regs,off,imm) in enumerate(ins):
 if op&7 in (5,6) and op&0xf0 not in (0x80,0x90):
  target=b+1+(imm if op==0x06 else off)
  assert 0<=target<n
  branches[b]=[target]+([] if op&0xf0==0 else [b+1])
  leaders.add(target)
  if b+1<n:leaders.add(b+1)
 elif op==0x95:
  branches[b]=[]
  if b+1<n:leaders.add(b+1)
starts=sorted(leaders);end=starts[1:]+[n]
succ={a:branches.get(z-1,[z] if z<n else []) for a,z in zip(starts,end)}
pred={a:[] for a in starts}
for a,targets in succ.items():
 for b in targets:pred[b].append(a)
seen={0};post=[];todo=[(0,iter(succ[0]))]
while todo:
 a,it=todo[-1]
 try:
  b=next(it)
  if b not in seen:seen.add(b);todo.append((b,iter(succ[b])))
 except StopIteration:post.append(a);todo.pop()
rpo=list(reversed(post));rank={b:i for i,b in enumerate(rpo)};idom={0:0}
def intersect(a,b):
 while a!=b:
  while rank[a]>rank[b]:a=idom[a]
  while rank[b]>rank[a]:b=idom[b]
 return a
changed=True;iterations=0
while changed:
 changed=False;iterations+=1
 for b in rpo[1:]:
  ps=[p for p in pred[b] if p in idom]
  if not ps:continue
  v=ps[0]
  for p in ps[1:]:v=intersect(v,p)
  if idom.get(b)!=v:idom[b]=v;changed=True
def dominates(a,b):
 while rank[b]>rank[a]:b=idom[b]
 return a==b
loops={}
for tail,targets in succ.items():
 if tail not in idom:continue
 for head in targets:
  if head not in idom or not dominates(head,tail):continue
  loop=loops.setdefault(head,dict(blocks={head},tails=[]));loop['tails'].append(tail)
  work=[tail] if tail!=head else []
  while work:
   b=work.pop()
   if b in loop['blocks']:continue
   loop['blocks'].add(b);work.extend(pred[b])
counts={int(x['B']):int(x['visits']) for x in csv.DictReader((R/'diagnostic/visits.tsv').open(),delimiter='\t') if int(x['B'])<n}
btf=json.loads((R/'btf.json').read_text());ix=[x['B'] for x in btf]
def mapping(b):
 k=bisect.bisect_right(ix,b)-1
 q=btf[k] if k>=0 else {}
 if not q.get('line'):
  for j in range(k,max(-1,k-15),-1):
   if btf[j].get('line'):return dict(closest=q,preceding_nonzero=btf[j])
 return dict(closest=q)
rows=[]
for head,l in loops.items():
 blocks=l['blocks'];visits=sum(counts.get(b,0) for a in blocks for b in range(a,end[bisect.bisect_left(starts,a)]))
 rows.append(dict(head_B=head,header_visits=counts.get(head,0),body_visits=visits,block_count=len(blocks),backedge_blocks=l['tails'],header_mapping=mapping(head),top_B=sorted((dict(B=b,visits=counts.get(b,0)) for a in blocks for b in range(a,end[bisect.bisect_left(starts,a)])),key=lambda x:-x['visits'])[:8]))
rows.sort(key=lambda x:-x['body_visits'])
report=dict(request='post-0s9h2j',generating_commit='ff1588f7e232fe40690d056c4f926d21a91fa17b',method='Natural loops from CFG backedges whose targets dominate their sources; nested loops retain overlapping visit totals.',blocks=len(starts),reachable_blocks=len(idom),dominator_iterations=iterations,loops=rows)
(R/'loop-head-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print('CFG blocks',len(starts),'natural loops',len(rows),'iterations',iterations)
for x in rows[:8]:print('head',x['head_B'],'visits',x['header_visits'],'body visits',x['body_visits'],'blocks',x['block_count'])
