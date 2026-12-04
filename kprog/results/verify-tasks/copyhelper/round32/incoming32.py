import sys,json
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-copyhelper32');sys.path[:0]=[str(w/'kprog'),str(w/'kprog/arm64')]
import trusted_specializer as s
from arm64_abi import collect_layout
r=Path('/workspaces/kprog-raw/copyhelper32');out=[]
for row in [l.split('\t') for l in (r/'requests.tsv').read_text().splitlines()]:
 functions,ro=s.gen.parse_native_linked_program(s.gen.Bench('trusted_arm64',row[3],'raw'),r/'generated32'/(row[0]+'-'+row[2]))
 insns=[i for seq in functions.values() for i in seq];states={};targets=s.gen.calls.indirect_targets(insns)
 collect_layout(insns,targets,s.gen,source_states=states)
 pcs=[(0x2550,23),(0x2550,13),(0x2a50,8),(0x2a50,15),(0x24f8,25),(0x24f8,8),(0x2500,12)] if row[2]=='post-BGQq50' else [(0x2700,8),(0x2614,13),(0x22d4,9),(0x22d4,11)]
 for pc,reg in pcs:
  for (context,addr),state in states.items():
   if addr==pc:
    out.append(dict(post=row[2],native=hex(pc),register='x'+str(reg),context=str(context),alias=str(state.aliases[reg]),constant=state.constants[reg],maximum=state.maxima[reg],may_payload=state.ghost[reg]))
(r/'incoming32.json').write_text(json.dumps(out,indent=2)+'\n')
for x in out:print(x['post'],x['native'],x['register'],'alias',x['alias'],'constant',x['constant'],'maximum',x['maximum'],'may_payload',x['may_payload'])
