import importlib.util,sys,json
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-cptracee14');sys.path[:0]=[str(w/'kprog'),str(w/'kprog/x86/micro-prog')]
spec=importlib.util.spec_from_file_location('focused',w/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');g=importlib.util.module_from_spec(spec);sys.modules[spec.name]=g;spec.loader.exec_module(g)
from x86_abi import EntryPointer,PointerAlternatives
regs=(*dict.fromkeys(v[0] for v in g.REGS.values()),'X86_XMM0')
def run(ops):
 ins=[g.NativeInsn(i,f'{op} '+', '.join(args),op,tuple(args)) for i,(op,*args) in enumerate(ops)]
 states={};g.check_definedness(ins,{},len(ins),g,packet_abi=False,incoming_states=states)
 return states
base=[('sub','rsp','0x20'),('mov','QWORD PTR [rsp+0x8]','rdi')]
for label,write,expected in [('disjoint',('mov','DWORD PTR [rsp+0x10]','0'),True),('overlap',('mov','DWORD PTR [rsp+0x8]','0'),False)]:
 s=run(base+[write,('mov','rax','QWORD PTR [rsp+0x8]'),('add','rsp','0x20'),('ret',)])
 got=s[(),3].pointers.get(-24,False);assert isinstance(got,EntryPointer)==expected,(label,got)
 print(label,'passed')
common=[('sub','rsp','0x20'),('mov','rax','rsp'),('mov','rcx','QWORD PTR [rdi]'),('cmp','rcx','0'),('cmovne','rax','rcx')]
for width,expected in [('eax',False),('ax',None)]:
 s=run(common+[('mov',width,'0'),('mov','rdx','rax'),('add','rsp','0x20'),('ret',)])
 before=s[(),5].aliases[regs.index('X86_RAX')];after=s[(),6].aliases[regs.index('X86_RAX')]
 assert isinstance(before,PointerAlternatives),(width,before)
 assert after is expected,(width,after)
 print('overwrite-'+width,'passed')
ops=base+[('lea','r12','[rsp+0x10]'),('mov','eax','DWORD PTR [rdi]'),('test','eax','eax'),('je','0x8'),('mov','r12','QWORD PTR [rdi+0x8]'),('jmp','0x8'),('mov','DWORD PTR [r12]','0'),('mov','rax','QWORD PTR [rsp+0x8]'),('test','eax','eax'),('jne','0x3'),('add','rsp','0x20'),('ret',)]
s=run(ops);assert isinstance(s[(),9].pointers[-24],EntryPointer),s[(),9].pointers
print('fixed-loop-alternatives passed')
for label,ops,load_pc,expected in [
 ('active-cell',base+[('mov','rax','QWORD PTR [rsp+0x8]'),('add','rsp','0x20'),('ret',)],2,True),
 ('released-cell',base+[('add','rsp','0x20'),('mov','rax','QWORD PTR [rsp-0x18]'),('ret',)],3,False)]:
 ins=[g.NativeInsn(i,f'{op} '+', '.join(args),op,tuple(args)) for i,(op,*args) in enumerate(ops)]
 text=g.render_program(label.replace('-','_'),ins,{},kind='raw',exit_addr=len(ins),program_section='raw_tracepoint/test')
 block=text.split(f'x86_l_{load_pc:x}:',1)[1].split('x86_l_',1)[0]
 assert ('X86_SIM_L_WRITE_REG_PTR_TAG' in block)==expected,(label,block)
 print(label,'passed')
