import sys,json,collections
from pathlib import Path
sys.path.insert(0,'kprog/x86');import trusted_specializer as s
G=s.gen
p=Path('/workspaces/kprog-raw/xlsframe109/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v')
insns,functions,exit_addr,rodata=G.parse_native_linked_program('trusted_x86',p)
regs=tuple(dict.fromkeys(r[0] for r in G.REGS.values()));full=(1<<64)-1;all_bits=(1<<(len(regs)*64))-1
mask=lambda values:sum((bits&full)<<(64*regs.index(reg)) for reg,bits in values if reg in regs)
by={i.addr:i for i in insns};following={a.addr:b.addr for a,b in zip(insns,insns[1:])};edges={};effects={};parents=collections.defaultdict(set)
for i in insns:
 children=[following.get(i.addr,exit_addr)];reads,writes=mask(i.effects.reads),mask(i.effects.writes)
 if i.mnemonic=='ret':children=[];reads=all_bits
 elif i.mnemonic=='call':reads=all_bits;writes=0
 elif i.mnemonic.startswith('j'):
  target=i.reloc_target if i.reloc_target is not None else G.branch_target(i.operands[0]);children=[target]+([] if i.mnemonic=='jmp' else children)
 edges[i.addr]=children;effects[i.addr]=(reads,writes)
 for c in children:parents[c].add(i.addr)
live=dict.fromkeys(by,0);q=collections.deque(reversed(by));queued=set(q)
while q:
 pc=q.popleft();queued.remove(pc);reads,writes=effects[pc];out=0
 for c in edges[pc]:out|=live.get(c,all_bits)
 new=reads|(out&~writes)
 if new!=live[pc]:
  live[pc]=new
  for p in parents[pc]:
   if p not in queued:q.append(p);queued.add(p)
rows=[]
for pc in [0x349a,0x3920]:
 dead=[r for n,r in enumerate(regs) if r!='X86_RSP' and not(live[pc]&(full<<(n*64)))];rows.append(dict(P=hex(pc),dead_registers=dead,instruction=by[pc].raw));print(rows[-1])
Path('/workspaces/kprog-raw/xlsframe112/liveness-initial.json').write_text(json.dumps(rows,indent=2)+'\n')
