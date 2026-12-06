import importlib.util,json,sys
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit129'); R=Path('/workspaces/kprog-raw/xtetlimit129');d=Path('/workspaces/kprog-raw/xtetlimit127/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
spec=importlib.util.spec_from_file_location('adapter',W/'kprog/x86/trusted_specializer.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
import x86_abi
from dataclasses import replace
records=[]
for width in [16,32,64]:
 for source in ['edi' if width==32 else 'di' if width==16 else 'rdi','ecx' if width==32 else 'cx' if width==16 else 'rcx','DWORD PTR [rdi]' if width==32 else 'WORD PTR [rdi]' if width==16 else 'QWORD PTR [rdi]']:
  dst={16:'cx',32:'ecx',64:'rcx'}[width]
  ii=[a.gen.NativeInsn(0,'mov ecx,4','mov',('ecx','0x4'),end_addr=1),a.gen.NativeInsn(1,'cmp edi,4','cmp',('edi','0x4'),end_addr=2),a.gen.NativeInsn(2,'cmovb','cmovb',(dst,source),end_addr=3),a.gen.NativeInsn(3,'nop','nop',(),end_addr=4)]
  incoming={}
  x86_abi.check_definedness(ii,{},4,a.gen,incoming_states=incoming)
  regs=(*dict.fromkeys(r[0] for r in a.gen.REGS.values()),'X86_XMM0')
  at=next(st for (_,pc),st in incoming.items() if pc==3)
  tag=at.tags[regs.index('X86_RCX')]
  assert (tag==x86_abi.TAG_SCALAR) if width==32 and 'PTR' not in source else (tag==x86_abi.TAG_ALL)
  records.append(dict(width=width,source=source,result_tag=tag))
(R/'cmov-tag-source-unit.json').write_text(json.dumps(records,indent=2)+'\n')
print('CMOV tag transfer:',len(records),'register/memory cases passed; other widths remain conservative')
