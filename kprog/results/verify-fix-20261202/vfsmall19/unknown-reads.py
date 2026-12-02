import sys,json
from pathlib import Path
sys.path.insert(0,'/workspaces/repository/kprog/x86')
import trusted_specializer as ts
g=ts.gen;old=g.check_definedness;states={}
def checked(*a,**k):k['incoming_states']=states;return old(*a,**k)
g.check_definedness=checked
p=Path('/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall17/rotate/gen/x86_kvm_corpus_20261201_143829_608812-post-MtIuQx')
ins,fn,end,rd=g.parse_native_linked_program('trusted_x86',p)
g.render_program('trusted_x86',ins,fn,kind='raw',exit_addr=end,rodata16=rd,program_section='kretprobe')
allins=sorted(ins+sum(fn.values(),[]),key=lambda i:i.addr)
regs=tuple(dict.fromkeys(r[0] for r in g.REGS.values()))
for n,i in enumerate(allins):
 if i.addr not in {0x2dd1,0x2e83,0x2e9a,0x2eaf}:continue
 print('\nPC',hex(i.addr))
 for j in allins[max(0,n-5):n+3]:print(hex(j.addr),j.raw)
 for (ctx,pc),s in states.items():
  if pc==i.addr:print('state',ctx,[(r,str(s.aliases[k]),s.tags[k],s.constants[k]) for k,r in enumerate(regs)])
