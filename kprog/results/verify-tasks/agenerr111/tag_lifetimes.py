import json,collections
from pathlib import Path
R=Path('/workspaces/kprog-raw/agenerr111');raw=json.loads((R/'native-accesses.json').read_text());A={int(k,16):v for k,v in raw.items()};out={}
for slot in range(36):
 word=slot*8-288;todo=[0x346c];seen=set();reads=set();kills=set();exits=set()
 while todo:
  pc=todo.pop()
  if pc in seen:continue
  seen.add(pc);a=A[pc]
  if word in a['reads'] or 'all' in a['reads']:reads.add(pc);continue
  if word in a['kills'] or 'all' in a['kills']:kills.add(pc);continue
  if not a['successors']:exits.add(pc)
  todo.extend(a['successors'])
 out[slot]=dict(native_word=word,live=bool(reads),first_reads=[hex(p) for p in sorted(reads)],first_definitions=[hex(p) for p in sorted(kills)],exits_without_auxiliary_read=[hex(p) for p in sorted(exits)],visited=len(seen))
(R/'tag-lifetime-paths.json').write_text(json.dumps(out,indent=2)+'\n')
print('live slots',[k for k,v in out.items() if v['live']]);print('dead slots',sum(not v['live'] for v in out.values()))
for slot in [3,4,5,26]:print(slot,out[slot]['first_reads'])
