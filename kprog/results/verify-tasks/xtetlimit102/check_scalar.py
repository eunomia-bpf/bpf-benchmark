import dataclasses,json,sys
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit102');sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g
from x86_boolean_reduction import scalar_register_comparisons
R=Path('/workspaces/kprog-raw/xtetlimit102');D=Path('/workspaces/kprog-raw/xtetlimit100/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
ins,funcs,end,ro=g.parse_native_linked_program('trusted_x86',D)
art=json.loads((D/'artifacts.json').read_text());captured={};original=g.scalar_register_comparisons

def capture(insns,states,**kw):
 captured.update(insns=insns,states=states)
 return original(insns,states,**kw)
g.scalar_register_comparisons=capture
text=g.render_program('trusted_x86',ins,funcs,kind='raw',exit_addr=end,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in art['maps']],kernel_functions={})
facts=original(captured['insns'],captured['states'],isa=g)
assert facts[0x1e0d]==('X86_R12','X86_RCX',64,False)
assert facts[0x1f47]==('X86_RDI',6,32,True)
assert 'scalar operands in every context' in text
regs=(*dict.fromkeys(r[0] for r in g.REGS.values()),'X86_XMM0')
target=next(i for i in captured['insns'] if i.addr==0x1e0d)
cases=[]
for operands,expected in [(('r12d','ecx'),('X86_R12','X86_RCX',32,False)),(('r12d','-0x1'),('X86_R12',-1,32,True)),(('r12','-0x1'),('X86_R12',-1,64,True))]:
 assert original([dataclasses.replace(target,operands=operands)],captured['states'],isa=g)[target.addr]==expected
 cases.append('selected-'+repr(operands))
for name,changes in [('16-bit',{'operands':('r12w','cx')}),('stack-register',{'operands':('rsp','rcx')}),('different-width',{'operands':('r12','ecx')}),('different-op',{'mnemonic':'test'}),('relocation',{'reloc_symbol':'symbol'})]:
 assert not original([dataclasses.replace(target,**changes)],captured['states'],isa=g);cases.append(name)
assert not original([target],{},isa=g);cases.append('missing-context')
for tag in (0,2,16,17,65):
 states=dict(captured['states']);key=next(k for k in states if k[1]==target.addr);state=states[key]
 tags=list(state.tags);tags[regs.index('X86_R12')]=tag
 states[key]=dataclasses.replace(state,tags=tuple(tags))
 assert not original([target],states,isa=g);cases.append('tag-'+str(tag))
# A second incoming context must independently establish both scalar types.
key=next(k for k in captured['states'] if k[1]==target.addr);states=dict(captured['states']);state=states[key]
tags=list(state.tags);tags[regs.index('X86_RCX')]=17
states[(('extra-test-context',),target.addr)]=dataclasses.replace(state,tags=tuple(tags))
assert not original([target],states,isa=g);cases.append('mixed-context')
report={'recognized_comparisons':len(facts),'measured_comparison':hex(target.addr),'operands':facts[target.addr],'rejected_cases':cases,'recognized_P':list(map(hex,sorted(facts)))}
(R/'scalar-comparison-tests.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='recognized_P'}))
