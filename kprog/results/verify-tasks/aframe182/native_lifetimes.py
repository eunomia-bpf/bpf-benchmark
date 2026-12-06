from pathlib import Path
import json,collections
R=Path('/workspaces/kprog-raw/aframe182');n=json.loads((R/'native-liveness.json').read_text());A={int(k,16):v for k,v in json.loads((R/'native-accesses.json').read_text()).items()};pred=collections.defaultdict(set)
for pc,a in A.items():
 for target in a['successors']:pred[target].add(pc)
def describe(pcs):return [dict(P=hex(pc),instruction=n['insns'][hex(pc)]) for pc in sorted(pcs)]
entries=[]
for entry in [0x12e8,0x133c]:
 slots=[]
 for slot in range(n['size']//8):
  word=slot*8-n['bias'];todo=[entry];seen=set();reads=set();defs=set();exits=set()
  while todo:
   pc=todo.pop()
   if pc in seen:continue
   seen.add(pc);a=A[pc]
   if word in a['reads'] or 'all' in a['reads']:reads.add(pc);continue
   if word in a['kills'] or 'all' in a['kills']:defs.add(pc);continue
   if not a['successors']:exits.add(pc)
   todo.extend(a['successors'])
  row=dict(slot=slot,native_word=word,dead_saved_representative_before_definition=not reads,first_reads=describe(reads),first_definitions=describe(defs),exits_without_read=describe(exits))
  if slot in [2,15]:
   todo=list(pred[entry]);seen=set();prior_defs=set();last_reads=set()
   while todo:
    pc=todo.pop()
    if pc in seen:continue
    seen.add(pc);a=A[pc]
    if word in a['kills'] or 'all' in a['kills']:prior_defs.add(pc);continue
    if word in a['reads'] or 'all' in a['reads']:last_reads.add(pc)
    todo.extend(pred[pc])
   row.update(reaching_definitions=describe(prior_defs),prior_native_reads=describe(last_reads))
  slots.append(row)
 entries.append(dict(P=hex(entry),slots=slots,live_slots=[r['slot'] for r in slots if not r['dead_saved_representative_before_definition']]))
fields={'fp-160':dict(tag_word_slots=[8,10,11,12,13,14,15],varying_slot=15,varying_nibble=7,native_word=-168,live_sibling_slots=[8,10,11,12,13,14],mapping_evidence=[dict(B=7525,operation='load fp-160'),dict(B=7526,operation='clear bits 28..31'),dict(B=7527,operation='store fp-160',P='0x12e8',native='strh w28, [sp, #120]')]),'fp-168':dict(tag_word_slots=list(range(8)),varying_slot=2,varying_nibble=2,native_word=-272,live_sibling_slots=[5,6,7],mapping_evidence=[dict(B=4047,P='0x4ec',native='str x9, [sp, #16]'),dict(B=4513,P='0xdd4',native='str x9, [sp, #16]')])}
for ent in entries:
 for slot in [2,15]:assert ent['slots'][slot]['dead_saved_representative_before_definition']
out=dict(request='post-HZ4h1r',retained_source='6b88f118bfa96ac8fc76387ab478c7f69a4f9873',native_sha256=n['native_sha256'],method='native CFG first saved-representative read or definition; native byte writes and helper effects preserved',entries=entries,fields=fields)
(R/'native-lifetime-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
for ent in entries:
 print(ent['P'],'live slots',ent['live_slots'])
 for slot in [2,15]:print('dead slot',slot,'first definitions',[(d['P'],d['instruction']) for d in ent['slots'][slot]['first_definitions'][:5]])
