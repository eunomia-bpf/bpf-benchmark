import importlib.util,json,sys
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit124'); R=Path('/workspaces/kprog-raw/xtetlimit124');d=Path('/workspaces/kprog-raw/xtetlimit114/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
spec=importlib.util.spec_from_file_location('adapter',W/'kprog/x86/trusted_specializer.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
ins,funcs,end,ro=a.gen.parse_native_linked_program('trusted_x86',d);art=json.loads((d/'artifacts.json').read_text());states={}
old=a.gen.boolean_result_fold
def capture(ii,ss,*args,**kw):
 states.update(ss);fact=old(ii,ss,*args,**kw)
 if fact:(R/('fold-'+str(kw.get('unrolled',False))+'.json')).write_text(json.dumps(fact,indent=2)+'\n')
 return fact
a.gen.boolean_result_fold=capture
text=a.gen.render_program('trusted_x86',ins,funcs,kind='raw',exit_addr=end,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in art['maps']],kernel_functions={})

from dataclasses import replace
iv=a.gen.indexed_loop_values(ins,set())
fact=old(ins,states,iv,a.gen,end,unrolled=False)
required={0x1cfa,0x20b8,0x2104,0x20cb,0x2113,0x20d5,0x211d}
assert required <= fact['frame_restores'].keys(),fact['frame_restores']
# A second overlapping write removes the affected immutable restore facts.
mutated=[replace(i,operands=('QWORD PTR [rsp+0x30]',i.operands[1])) if i.addr==0x16f7 else i for i in ins]
changed=old(mutated,states,iv,a.gen,end,unrolled=False)
assert changed is None or not {0x20cb,0x2113} & changed['frame_restores'].keys()
# The packed assignment preserves every selected and unselected bit.
for lanes in range(16):
 for lane in range(4):
  for value in range(2):
   assert (lanes ^ ((lanes ^ ((-value)&0xffffffff)) & (1<<lane))) == ((lanes&~(1<<lane))|(value<<lane))
(R/'focused.json').write_text(json.dumps(dict(required_sites=sorted(map(hex,required)),selected_restores=len(fact['frame_restores']),overlap_rejected=True,boolean_cases=128),indent=2)+'\n')
# A changed source RSP alias invalidates the live allocated-frame proof.
regs=(*dict.fromkeys(r[0] for r in a.gen.REGS.values()),'X86_XMM0')
bad=dict(states)
for key,state in states.items():
 if key[1]==0x1cfa:
  aliases=list(state.aliases);aliases[regs.index('X86_RSP')]+=8
  bad[key]=replace(state,aliases=tuple(aliases))
assert old(ins,bad,iv,a.gen,end,unrolled=False) is None
print('focused cases passed; changed RSP alias rejected')

from x86_abi import TAG_SCALAR, TAG_CODE
selected=a.gen.scalar_conditional_moves(ins,states,isa=a.gen)
assert 0x1658 in selected
cm=next(i for i in ins if i.addr==0x1658)
key=next(k for k in states if k[1]==0x1658)
for reg in selected[0x1658][:2]:
 tags=list(states[key].tags);tags[regs.index(reg)]=TAG_CODE
 changed=dict(states);changed[key]=replace(states[key],tags=tuple(tags))
 assert 0x1658 not in a.gen.scalar_conditional_moves(ins,changed,isa=a.gen)
assert not a.gen.scalar_conditional_moves([cm],{},isa=a.gen)
(R/'cmov-recognition.json').write_text(json.dumps(dict(selected_sites=list(map(hex,selected)),non_scalar_rejected=True,missing_context_rejected=True),indent=2)+'\n')
print('CMOV32 source-context tests passed',list(map(hex,selected)))
