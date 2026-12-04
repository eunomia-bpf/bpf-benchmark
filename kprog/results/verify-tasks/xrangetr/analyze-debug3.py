import sys,json
from pathlib import Path
from collections import deque
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xrangetr/kprog/x86')
import trusted_specializer as a
from verifier_shaping import x86_scalar_copy_loops
R=Path('/workspaces/kprog-raw/xrangetr');scope={'deque':deque}
code=(R/'zero-tails.txt').read_text()
code=code.replace('            if facts.get(load.addr):', '''            if last in {15,63} and not facts.get(load.addr):
                print('missing',hex(load.addr),'origin',origin,'last',last,'kills',[(hex(pc),by[pc].mnemonic,by[pc].operands) for pc,value in facts.items() if value and not transfer(by[pc],True)],flush=True)
            if facts.get(load.addr):''')
exec(code,scope)
for row in json.loads((R/'baseline.json').read_text()):
 if row['post'] not in {'post-1JRXvY','post-6ZvgvX','post-nQ2pqw'}:continue
 insns,subs,exit_,rd=a.gen.parse_native_linked_program('trusted_x86',Path(row['B']).parent)
 states={};a.gen.check_definedness(insns,{},exit_,a.gen,incoming_states=states,packet_abi=False)
 print(row['post'],flush=True)
 regs=list(dict.fromkeys(r[0] for r in a.gen.REGS.values()));ri={r:n for n,r in enumerate(regs)}
 for c in x86_scalar_copy_loops(insns,isa=a.gen).values():
  load=next(i for i in c[0] if i.mnemonic=='movzx');st=states[(),load.addr]
  print(hex(load.addr),'bound',c[1],'source',c[5],st.aliases[ri[c[5]]],'dest',c[6],st.aliases[ri[c[6]]],st.tags[ri[c[6]]],'sp',st.aliases[ri['X86_RSP']],flush=True)
 print(scope['x86_stack_string_zero_tails'](insns,x86_scalar_copy_loops(insns,isa=a.gen),states,isa=a.gen),flush=True)
