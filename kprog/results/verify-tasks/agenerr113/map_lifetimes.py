from pathlib import Path
import json,re,collections
R=Path('/workspaces/kprog-raw/agenerr113');A={int(k,16):v for k,v in json.loads((R/'native-accesses.json').read_text()).items()};pred=collections.defaultdict(set)
for pc,a in A.items():
 for t in a['successors']:pred[t].add(pc)
source=Path('/var/tmp/kprog-tmp/agenerr113/old.bpf.c').read_text();ins={int(pc,16):text for pc,text in re.findall(r'/\* 0x([a-f0-9]+): (.*?) \*/',source)}
entry=0x2f5c; fields={'fp-120':[20,21,22,23],'fp-136':[25,27,28,29,30,31],'fp-152':[8,10,11,12,13,14,15]};rows=[]
for slot in sorted(set(sum(fields.values(),[]))|{3,4,5,26}):
 word=slot*8-288;todo=list(pred[entry]);seen=set();defs=set();writes=set();last_reads=set();entry_paths=set()
 while todo:
  pc=todo.pop()
  if pc in seen:continue
  seen.add(pc);a=A[pc]
  if word in a['writes'] or 'all' in a['writes']:writes.add(pc)
  if word in a['kills'] or 'all' in a['kills']:defs.add(pc);continue
  if not pred[pc]:entry_paths.add(pc)
  todo.extend(pred[pc])
 # The first preceding read on each reverse path is that path's last use.
 todo=list(pred[entry]);seen2=set()
 while todo:
  pc=todo.pop()
  if pc in seen2:continue
  seen2.add(pc);a=A[pc]
  if word in a['reads'] or 'all' in a['reads']:last_reads.add(pc);continue
  if word in a['kills'] or 'all' in a['kills']:continue
  todo.extend(pred[pc])
 fwd=json.loads((R/'lifetime-check.json').read_text());future=next(x for x in fwd['entries'] if x['P']=='0x2f5c')['lifetimes'][str(slot)]
 describe=lambda ss:[dict(P=hex(pc),instruction=ins.get(pc,'')) for pc in sorted(ss)]
 rows.append(dict(slot=slot,native_word=word,fields=[f for f,v in fields.items() if slot in v],dead_before_next_definition=not future['first_reads'],reaching_full_definitions=describe(defs),reaching_partial_writes=describe(writes-defs),last_reads=describe(last_reads),entry_without_definition=list(map(hex,sorted(entry_paths))),future=future))
out=dict(B=20015,P=hex(entry),retained_source_commit='e423aa906b3ce2c2d47af569f6e58f40fd72100b',before_observed_classes=2475,after_observed_classes=None,fields=fields,slots=rows,all_measured_field_slots_dead=all(x['dead_before_next_definition'] for x in rows if x['fields']))
assert out['all_measured_field_slots_dead'];(R/'native-lifetime-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
print('measured fields',len(fields),'logical slots',sum(map(len,fields.values())),'all dead before next definition; preserved slots 3,4,5,26')
for x in rows:
 if x['slot'] in [3,20,25,10]:print('slot',x['slot'],'reaching definitions',len(x['reaching_full_definitions']),'last uses',len(x['last_reads']),'next reads',x['future']['first_reads'][:3])
