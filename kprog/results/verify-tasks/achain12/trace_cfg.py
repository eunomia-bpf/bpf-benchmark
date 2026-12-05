from pathlib import Path
import re,json,sys,collections
sys.setrecursionlimit(20000)
p=Path('/workspaces/kprog-raw/achain11/P-disassembly.txt')
ins={}
for l in p.read_text().splitlines():
 m=re.match(r'\s*([0-9a-f]+):\s+[0-9a-f]{8}\s+(.+)',l)
 if m:ins[int(m[1],16)]=m[2].split('//')[0].strip()
succ={}
for a,s in ins.items():
 op=s.split()[0]; fall=[a+4] if a+4 in ins else []
 if op in ('ret','br'):succ[a]=[]
 elif op=='b' or op.startswith('b.') or op in ('cbz','cbnz','tbz','tbnz'):
  t=int(re.search(r'(?:,\s*|\s)([0-9a-f]+)\s*<',s)[1],16)
  succ[a]=([t] if t in ins else [])+([] if op=='b' else fall)
 else:succ[a]=fall
# SCC without any external library call edges
idx={};low={};stk=[];on=set();scc=[]
def visit(v):
 idx[v]=low[v]=len(idx);stk.append(v);on.add(v)
 for w in succ[v]:
  if w not in idx:visit(w);low[v]=min(low[v],low[w])
  elif w in on:low[v]=min(low[v],idx[w])
 if low[v]==idx[v]:
  c=[]
  while True:
   w=stk.pop();on.remove(w);c.append(w)
   if w==v:break
  scc.append(c)
for a in ins:
 if a not in idx:visit(a)
def path(start,end,allowed=None):
 q=collections.deque([start]);prev={start:None}
 while q:
  a=q.popleft()
  for b in succ[a]:
   if allowed is not None and b not in allowed:continue
   if b==end:
    ans=[a]
    while prev[ans[-1]] is not None:ans.append(prev[ans[-1]])
    return list(reversed(ans))+[end]
   if b not in prev:prev[b]=a;q.append(b)
 return []
def compact(path):
 spans=[]
 for a in path:
  if spans and spans[-1][-1]+4==a:spans[-1].append(a)
  else:spans.append([a])
 return [f'{s[0]:x}-{s[-1]:x}' if len(s)>1 else f'{s[0]:x}' for s in spans]
cycle=next(c for c in scc if 0x2a38 in c)
cycpath=path(0x2a38,0x2a38,set(cycle))
print('hotspot SCC size',len(cycle),'range',hex(min(cycle)),hex(max(cycle)))
print('shortest hotspot cycle:',','.join(compact(cycpath)))
print('cycle w22/w13/x14 updates:', ' | '.join(f'{a:x}: {ins[a]}' for a in cycpath if re.match(r'\w+\s+(?:w22|w13|x14)[,\s]',ins[a])))
print('cycle branch choices:', ' | '.join(f'{a:x}: {ins[a]} -> {b:x}' for a,b in zip(cycpath,cycpath[1:]) if len(succ[a])>1))
print('numeric byte-copy SCC',len(next(c for c in scc if 0x34d4 in c)))
D=Path('/workspaces/kprog-raw/achain12')
(D/'cfg-evidence.json').write_text(json.dumps(dict(instructions={hex(a):s for a,s in ins.items()},successors={hex(a):[hex(b) for b in v] for a,v in succ.items()},hotspot_scc=[hex(a) for a in sorted(cycle)],shortest_hotspot_cycle=[dict(P=hex(a),instruction=ins[a]) for a in cycpath],cycle_spans=compact(cycpath)),indent=2)+'\n')
checks={}
for a in (0xd50,0x34d4,0x3544):
 back=path(a,0x2a38);checks[hex(a)]=dict(reaches_hotspot=bool(back),path=compact(back))
 print(hex(a),'can return to P0x2a38:',bool(back))
# Count SCCs at every load that defines the observed current-node register.
loads=[]
for a,s in ins.items():
 if re.match(r'ldr\s+x14[,\s]',s):
  c=next(c for c in scc if a in c);loads.append(dict(P=hex(a),instruction=s,scc_size=len(c),self_edge=a in succ[a]))
print('x14 memory-read sites:',len(loads),'cyclic:',sum(v['scc_size']>1 or v['self_edge'] for v in loads))
selection={}
for lo,hi in ((0xd38,0xd6c),(0x2a18,0x2aa4),(0x34b8,0x3558)):
 selection[f'{lo:x}-{hi:x}']=[dict(P=hex(a),instruction=s,successors=[hex(b) for b in succ[a]]) for a,s in ins.items() if lo<=a<=hi]
import hashlib
summary=dict(request='post-pG39bL',architecture='arm64',application='tracee',task_base_commit='817f52eed1',retained_source_commit='4c50b016f411b645d4a35bb4912f275209cb5539',native_disassembly_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),native_instruction_count=len(ins),hotspot_scc_size=len(cycle),hotspot_self_edge=0x2a38 in succ[0x2a38],return_checks=checks,current_node_memory_reads=loads,selections=selection,byte_copy_scc=[dict(P=hex(a),instruction=ins[a]) for a in sorted(next(c for c in scc if 0x34d4 in c))],branch_model='Conditional and direct branches use decoded targets; calls to leaf services return to the following instruction; return ends a path. No br or blr occurs.',generation_count=0,verdict_load_count=0,diagnostic_load_count=0)
(D/'instruction-evidence.json').write_text(json.dumps(summary,indent=2)+'\n')
owner={a:i for i,c in enumerate(scc) for a in c};edges={i:set() for i in range(len(scc))}
weighted={int(r['P'],16) for r in loads};weight={i:sum(a in weighted for a in c) for i,c in enumerate(scc)}
for a,targets in succ.items():
 for b in targets:
  if owner[a]!=owner[b]:edges[owner[a]].add(owner[b])
from functools import lru_cache
@lru_cache(None)
def max_reads(c):return weight[c]+max((max_reads(n) for n in edges[c]),default=0)
summary['max_x14_load_sites_on_CFG_path_from_entry']=max_reads(owner[0])
summary['bound_kind']='Finite control-flow expansion at the current-node read sites; syntactic CFG path bound, not a numeric traversal induction variable.'
(D/'instruction-evidence.json').write_text(json.dumps(summary,indent=2)+'\n')
print('CFG upper bound on current-node x14 reads per entry:',max_reads(owner[0]))
