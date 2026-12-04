import sys,json,inspect
from pathlib import Path
from collections import deque
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xrangetr3/kprog/x86')
import trusted_specializer as a
from verifier_shaping import x86_scalar_copy_loops,x86_stack_string_zero_tails
scope={'deque':deque}
code=inspect.getsource(x86_stack_string_zero_tails)
code=code.replace('        if state is None or not isinstance(bound, int) or not external(state, destination): continue',"        print('copy',hex(load.addr),'bound',bound,'destination',destination,'alias',state.aliases[ri[destination]],'tags',state.tags[ri[destination]],'source',state.aliases[ri[source]],flush=True)\n        if state is None or not isinstance(bound, int) or not external(state, destination): continue")
code=code.replace('            if facts.get(load.addr):',"            if last in {15,63} and not facts.get(load.addr):\n                print('missing',hex(load.addr),'origin',origin,'last',last,'kills',[(hex(pc),by[pc].mnemonic,by[pc].operands) for pc,value in facts.items() if value and not transfer(by[pc],True)],flush=True)\n            if facts.get(load.addr):")
exec(code,scope)
for row in Path('/workspaces/kprog-raw/xrangetr3/requests.tsv').read_text().splitlines():
 row=row.split('\t')
 if row[2] not in {'post-1JRXvY','post-6ZvgvX','post-nQ2pqw'}:continue
 root=Path('/workspaces/kprog-raw/xrangetr2/current')/(row[0]+'-'+row[2])
 insns,subs,exit_,rd=a.gen.parse_native_linked_program('trusted_x86',root)
 states={};a.gen.check_definedness(insns,{},exit_,a.gen,incoming_states=states,packet_abi=False)
 print(row[2],flush=True)
 print(scope['x86_stack_string_zero_tails'](insns,x86_scalar_copy_loops(insns,isa=a.gen),states,isa=a.gen),flush=True)
