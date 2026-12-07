import sys,json,re,hashlib
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit144');R=Path('/workspaces/kprog-raw/xtetlimit144');G=Path('/workspaces/kprog-raw/xtetlimit139/candidate-gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
sys.path.insert(0,str(W/'kprog/x86'));import trusted_specializer as t
m=json.loads((G/'artifacts.json').read_text())
insns,functions,exit_addr,rodata=t.gen.parse_native_linked_program('trusted_x86',G)
captured={}
def trace(frame,event,arg):
 if frame.f_code.co_name == 'render_program' and event == 'return':
  captured.update(frame.f_locals)
 return trace if frame.f_code.co_name == 'render_program' else None
sys.settrace(trace)
s=t.gen.render_program('trusted_x86',insns,functions,kind='raw',exit_addr=exit_addr,rodata16=rodata,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=x['name'],value_offset=x.get('value_offset')) for x in m['maps']],kernel_functions={})
sys.settrace(None)

facts={hex(pc):list(regs) for pc,regs in captured.get('byte_joins',{}).items() if regs}
(R/'join-canonicalization.json').write_text(json.dumps(dict(candidate='d3027ec42d',proved=facts,folds=captured.get('result_folds',[])),indent=2)+'\n')
assert all('X86_RBP' in facts[hex(pc)] for pc in [0x1cf5,0x1d1f])
s=t.x86_affine_ranges(s,[insns,*functions.values()],isa=t.gen)
s=s.replace('#include \"../x86_sim_local_bpf.h\"','#include '+json.dumps('/var/tmp/kprog-worktrees/kprog-xtetlimit144/kprog/x86/x86_sim_local_bpf.h'))
s=s.replace(chr(10)+'x86_l_',chr(10)+chr(10).join(t.x86_range_identity_declarations())+'x86_l_',1)
S=Path('/var/tmp/kprog-tmp/xtetlimit144');S.mkdir(parents=True,exist_ok=True);(S/'trusted_x86.bpf.c').write_text(s);print('rendered',len(s),'bytes')
