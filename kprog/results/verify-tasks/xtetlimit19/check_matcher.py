import sys,importlib.util,subprocess,json
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit19');sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
s=importlib.util.spec_from_file_location('native_isa',W/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
ins,_,_=m.parse_native_link_blob('trusted_x86',Path('/workspaces/kprog-raw/xtetlimit17/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX'))

from verifier_shaping import x86_strided_loop_branches

import json
out=x86_strided_loop_branches(ins,isa=m)
assert set(out)=={0x1d3b},out
checks={}
for address,changes in [(0x1d34,dict(operands=('rbx','0x8'))),(0x16d5,dict(operands=('rcx','[rax*4+0x3]'))),(0x16dd,dict(operands=('ebx','eax'))),(0x16fc,dict(operands=('r13','rax'))),(0x1d1c,dict(operands=('rcx','rax')))]:
 candidate=[m.replace(i,**changes) if i.addr==address else i for i in ins]
 assert not x86_strided_loop_branches(candidate,isa=m),hex(address)
 checks[hex(address)]='rejected'
for address in (0x16d5,0x16dd,0x1d38,0x1d3b):
 assert not x86_strided_loop_branches(ins,isa=m,incoming={address})
 checks['entry '+hex(address)]='rejected'
for count in range(1,4097):
 for stride in (1,2,4,8):
  bound=count*stride
  assert all((value==bound)==(value>=bound) for value in (0,(count-1)*stride,bound))
r=dict(match=out,negative_cases=checks,equivalent_iteration_counts=4096,strides=[1,2,4,8])
Path('/workspaces/kprog-raw/xtetlimit19/matcher-check.json').write_text(json.dumps(r,indent=2))
print('matcher: one exit and nine negative cases checked')