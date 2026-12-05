exec(open('/workspaces/kprog-raw/agenerr58/trace-source.py').read())
from verifier_shaping import color_stack_words
all_insns=[i for f in functions.values() for i in f]
targets=g.calls.indirect_targets(all_insns)
reads=set();access={};states={}
lo,hi,payload=g.collect_layout(all_insns,targets,g,stack_reads=reads,stack_accesses=access,source_states=states)
bias=((-min(0,lo)+7)//8)*8
words={i*8-bias for i in range((bias+max(0,hi)+7)//8) if None in reads or i*8-bias in reads}
live={};cells=color_stack_words(access,words,live)
pcs=[0x3b60,0x3d98,0x3fd0,0x4280,0x44b8,0x46f0,0x4928,0x4b6c,0x4ba4]
def slots(vals):return sorted((x+bias)//8 for x in vals if x is not None)
def normalize(v):
 if isinstance(v,set):return sorted(v,key=lambda x:(x is None,x or 0))
 if isinstance(v,dict):return {str(k):normalize(x) for k,x in v.items()}
 if isinstance(v,(list,tuple)):return [normalize(x) for x in v]
 return v
out=dict(stack_bias=bias,stack_min=lo,stack_max=hi,sites=[])
for pc in pcs:
 a=access[pc];x=dict(P=hex(pc),native=next(i.raw for i in all_insns if i.addr==pc),live_after_slots=slots(live[pc]),access=normalize(a));out['sites'].append(x)
 print(hex(pc),'live slots',x['live_after_slots'],'reads',slots(a['reads']),'writes',slots(a['writes']))
v=[0xb0bb00666bbbb00,0xbbb00666bbbb00,0xbb0bb00666bbbb00,0xbbbbb00666bbbb00,0xb0bbb00666bbbb00]
out.update(observed_packed_words=[hex(x) for x in v],equal_low32=hex(v[0]&0xffffffff),varying_fields=[i for i in range(16) if len({(x>>(4*i))&15 for x in v})>1],slot5_values=sorted({(x>>20)&15 for x in v}))
Path('/workspaces/kprog-raw/agenerr58/instruction-evidence.json').write_text(json.dumps(out,indent=2)+'\n')

# Reaching writes use the same conservative per-instruction access graph.
word=5*8-bias
parents={pc:set() for pc in access}
for pc,a in access.items():
 for dest in a['successors']:parents[dest].add(pc)
from collections import deque
before={pc:set() for pc in access};after={pc:set() for pc in access};queue=deque(access);queued=set(queue)
while queue:
 pc=queue.popleft();queued.remove(pc);a=access[pc]
 val=set().union(*(after[p] for p in parents[pc]))
 before[pc]=val
 if word in a['kills']:val=set()
 if word in a['writes'] or None in a['writes']:val=val|{pc}
 if val!=after[pc]:
  after[pc]=val
  for dest in a['successors']:
   if dest not in queued:queue.append(dest);queued.add(dest)
by={i.addr:i for i in all_insns}
entries=[dict(P=hex(pc),native=by[pc].raw,access=normalize(access[pc])) for pc in sorted(before[0x4ba4])]
out['slot5_reaching_writes_at_P4ba4']=entries
out['interpretation']=['Slots 3,4,5,26 are live after all eight predecessor adds. Slot 5 is consumed by P0x4ba4; 3,4,26 remain live after it.', 'The value-liveness analysis does not by itself authorize erasing tag metadata. The transformation preserves all tags and all updates, including dead value slots.', 'Fields 13,14,15 vary in the captured word. They are in the adjacent 32-bit group; field 5 reads only its own complete group.']
Path('/workspaces/kprog-raw/agenerr58/instruction-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
print('slot5 reaching writes:',[(x['P'],x['native']) for x in entries])

observable={}
for slot in (3,4,5,26):
 off=slot*8-bias;seen=set();todo=[0x4ba4];uses=set()
 while todo:
  pc=todo.pop()
  if pc in seen:continue
  seen.add(pc);a=access[pc]
  if off in a['reads'] or None in a['reads']:uses.add(pc)
  if off not in a['kills']:todo.extend(a['successors'])
 observable[str(slot)]=[dict(P=hex(pc),native=by[pc].raw) for pc in sorted(uses)]
out['observable_reads_before_redefinition_from_P4ba4']=observable
Path('/workspaces/kprog-raw/agenerr58/instruction-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
print('observable reads:', {slot:len(uses) for slot,uses in observable.items()})
