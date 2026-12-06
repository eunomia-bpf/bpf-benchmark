from pathlib import Path
import json,collections,re
R=Path('/workspaces/kprog-raw/xlsframe105')
ins=json.loads(Path('/workspaces/kprog-raw/xlsframe104/native-facts.json').read_text());by={i['P']:n for n,i in enumerate(ins)}
parents=collections.defaultdict(list);indirect=[]
for n,i in enumerate(ins):
 pc=i['P'];targets=[];op=i['op']
 if op not in {'ret','jmp'} and n+1<len(ins):targets.append(ins[n+1]['P'])
 if op.startswith('j'):
  m=re.match(r'([0-9a-f]+)',i['args'][0])
  if m:targets.append(int(m[1],16))
  else:indirect.append(pc)
 for t in targets:
  if t in by:parents[t].append(pc)
stores=json.loads((R/'slot-stores.json').read_text());out=[]
for target,cell in [(0x74d6,-264),(0x74da,-256)]:
 defining={int(i['P'],16):i for i in stores if i['slot']<cell+8 and i['slot']+i['width']//8>cell}
 seen=set();todo=list(parents[target]);found=set();roots=set();calls=set()
 while todo:
  pc=todo.pop()
  if pc in seen:continue
  seen.add(pc)
  if pc in defining:found.add(pc);continue
  if ins[by[pc]]['op']=='call':calls.add(pc)
  if not parents[pc]:roots.add(pc)
  todo.extend(parents[pc])
 out.append(dict(target=hex(target),cell=cell,method='backward direct-CFG MOV-definition candidates; calls and indirect transfers listed separately',candidate_definitions=[defining[p] for p in sorted(found)],calls_before_definition=[hex(p) for p in sorted(calls)],roots_without_mov_definition=[hex(p) for p in sorted(roots)],indirect_transfers=[hex(p) for p in indirect],nodes_visited=len(seen)))
(R/'reaching-stores.json').write_text(json.dumps(out,indent=2)+'\n')
for a in out:print(json.dumps(dict(P=a['target'],cell=a['cell'],candidate_definitions=len(a['candidate_definitions']),source_tags=sorted({x['source_tags'] for x in a['candidate_definitions']}),calls=len(a['calls_before_definition']),roots=len(a['roots_without_mov_definition']),indirect=len(a['indirect_transfers']))))
