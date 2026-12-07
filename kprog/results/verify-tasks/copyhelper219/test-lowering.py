import sys,json,copy,re
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-copyhelper219');sys.path[:0]=[str(w/'kprog'),str(w/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g
import verifier_shaping as s
r=Path('/workspaces/kprog-raw/copyhelper219')
ins,*_=g.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper216/gen-v2/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
copies=s.x86_strided_copy_loops(ins,{},isa=g,native_counter=True)
lines=[];s.append_x86_native_counter_copy(lines,copies[0x395],isa=g)
emitted='\n'.join(lines)+'\n';(r/'emitted-loop.txt').write_text(emitted)
old=Path('/workspaces/kprog-raw/copyhelper216/semantic-check.c').read_text();start=old.index('#if defined(__bpf__)');end=old.index('x86_l_114d:')
names={'X86_RAX':'X86_RCX','X86_RCX':'X86_RSI','X86_RBP':'X86_R15','X86_R12':'X86_RDX'}
render=re.sub(r'\bX86_R(?:AX|CX|BP|12)\b',lambda m:names[m[0]],emitted).replace('x86_l_3ae','x86_l_114d')
new=old[:start]+render+old[end:]
new=new.replace('typedef uint64_t __u64;','typedef uint64_t __u64;\ntypedef uint32_t __u32;\n#define bpf_for(pos,start,end) for ((pos)=(start); (pos)<(end); ++(pos))')
(r/'semantic-check.c').write_text(new)
negative={}
for name,pc,field,value in [('nonzero_entry',0x393,'operands',('eax','ecx')),('stride_changed',0x3a5,'operands',('rcx','0x8')),('count_modified',0x3a9,'operands',('rcx','rax')),('source_alias',0x398,'operands',('rax','QWORD PTR [rax+rax*1]'))]:
 body=copy.deepcopy(ins);i=next(i for i in body if i.addr==pc);object.__setattr__(i,field,value);negative[name]=0x395 not in s.x86_strided_copy_loops(body,{},isa=g,native_counter=True)
 if not negative[name]:raise RuntimeError(name)
report=dict(loop='0x395',mask=copies[0x395][3],negative_cases=negative,native_context=[dict(P=hex(i.addr),mnemonic=i.mnemonic,operands=i.operands) for i in ins if 0x38b<=i.addr<=0x3cf])
(r/'loop-evidence.json').write_text(json.dumps(report,indent=2)+'\n');print('native loop',report['loop'],'mask',report['mask'],'negative cases',len(negative))
