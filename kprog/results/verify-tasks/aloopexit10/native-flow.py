import re,collections,pathlib
s=pathlib.Path('/workspaces/kprog-raw/aloopexit8/post-5sOQk2-P-disassembly.txt').read_text()
base=0x87a0; ins={}
for line in s.splitlines():
 m=re.match(r'\s*([0-9a-f]+):\s+[0-9a-f]{8}\s+(\S+)\s*(.*)',line)
 if m:ins[int(m[1],16)]=(m[2],m[3],line)
g={}
for pc,(op,args,line) in ins.items():
 t=re.search(r'0x([0-9a-f]+)\s+<',args)
 nxt=pc+4
 if op in ('ret','br'):g[pc]=[]
 elif op=='b':g[pc]=[int(t[1],16)] if t else []
 elif op.startswith('b.') or op in ('cbz','cbnz','tbz','tbnz'):g[pc]=[nxt]+([int(t[1],16)] if t else [])
 else:g[pc]=[nxt] if nxt in ins else []
rev=collections.defaultdict(list)
for a,bs in g.items():
 for b in bs:rev[b].append(a)
def walk(start,graph,stop=None):
 seen=set();todo=[start]
 while todo:
  p=todo.pop()
  if p in seen or p==stop:continue
  seen.add(p);todo.extend(graph.get(p,[]))
 return seen
store=base+0x3e0;load=base+0x4ec
anc=walk(load,rev); region=walk(store,g,load)&anc
print('Request post-5sOQk2; all 14 target objects share this native SHA-256.')
print('Entry P0 -> P0x4ec without P0x3e0:',load in walk(base,g,store))
print('P0x3e0 dominates P0x4ec:',load not in walk(base,g,store))
print('Store-to-reload ancestor region:',len(region),'instructions;',hex(min(region)-base),hex(max(region)-base))
print('All incoming direct edges to [P0x3e0,P0x4ec]:')
for a,bs in g.items():
 for b in bs:
  if store<=b<=load and b!=a+4:print(f'P{a-base:#x} -> P{b-base:#x}')
print('All calls/stores/register-x29 definitions on paths from store to reload:')
for p in sorted(region):
 op,args,line=ins[p]
 if op=='bl' or op.startswith('st') or (args.startswith('x29,') and op not in ('cmp','tst')):print(f'P{p-base:#x}: {op} {args}')
print('All branches into this region from outside it:')
for a,bs in g.items():
 for b in bs:
  if b in region and a not in region:print(f'P{a-base:#x} -> P{b-base:#x}')
# Kahn topological traversal distinguishes a backward layout edge from a cycle.
ind={p:0 for p in region}
for p in region:
 for q in g[p]:
  if q in region:ind[q]+=1
q=collections.deque(p for p,n in ind.items() if n==0);count=0
while q:
 p=q.popleft();count+=1
 for t in g[p]:
  if t in ind:
   ind[t]-=1
   if ind[t]==0:q.append(t)
print('Region is acyclic:',count==len(region))
print('Indirect br/blr instructions:',sum(op in ('br','blr') for op,args,line in ins.values()))
assert load not in walk(base,g,store)
assert count==len(region)
assert not any(op in ('br','blr') for op,args,line in ins.values())
