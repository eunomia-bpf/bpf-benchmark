import importlib.util,sys,subprocess,ast,json
from pathlib import Path
r=Path('/var/tmp/kprog-worktrees/kprog-copyhelper146');raw=Path('/workspaces/kprog-raw/copyhelper146');sys.path[:0]=[str(r/'kprog'),str(r/'kprog/x86/micro-prog')]
s=importlib.util.spec_from_file_location('iteratorcheck',r/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');isa=importlib.util.module_from_spec(s);sys.modules[s.name]=isa;s.loader.exec_module(isa)
insns,functions,end,_=isa.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper125/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
from verifier_shaping import x86_strided_copy_loops,append_x86_strided_copy,append_x86_qword_copy_pair
loops=x86_strided_copy_loops(insns,{i.addr:4095 for i in insns},isa=isa);copy=loops[0x43a9];w,index,counter,mask=copy
print('P',[(hex(i.addr),i.raw) for i in w]);assert index!='X86_RSP' and counter!='X86_RSP'
oldtext=subprocess.check_output(['git','show','016bd6f1be:kprog/verifier_shaping.py'],cwd=r,text=True,stdin=subprocess.DEVNULL)
node=next(n for n in ast.parse(oldtext).body if isinstance(n,ast.FunctionDef) and n.name=='append_x86_strided_copy');ns={'append_x86_qword_copy_pair':append_x86_qword_copy_pair,'append_x86_stack_reload_compare':lambda lines,i,mask,isa:lines.append('flags = cmp32(regs[C] + 0U, length);')};exec(compile(ast.Module(body=[node],type_ignores=[]),'<prior-emitter>','exec'),ns)
class Stub:
 def __getattr__(self,k):return getattr(isa,k)
 def append_step(self,lines,i,indent=''):
  if i is w[0]:lines.append('regs[I] = (unsigned)regs[C];')
  elif i is w[1]:lines.append('regs[V] = read_word(regs[I]);')
  elif i is w[2]:lines.append('write_word(regs[I], regs[V]);')
  elif i is w[6]:lines.append('regs[C] = (unsigned)regs[I];')
  else:raise AssertionError(i)
stub=Stub();source=isa.parse_mem_terms(w[1].operands[1])[0];dest=isa.parse_mem_terms(w[2].operands[0])[0];value=isa.reg_info(w[1].operands[0])[0]
regs=list(dict.fromkeys([index,counter,value,source,dest,'X86_RSP']));ids={v:i for i,v in enumerate(regs)}
common='''#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef uint32_t __u32; typedef uint64_t __u64;
#define X86_WIDTH_32 32
#define X86_WIDTH_64 64
#define X86_SIM_TAG_MAP_VALUE 1
#define KPROG_X86_SBB_RESULT(a,b,c) ((a)-(b)-(c))
#define X86_SIM_L_SET_SUB_FLAGS(a,b,c,w) (flags=cmp32((a),(b)))
#define X86_REG_NONE 0
#define X86_MEM_AUX(a,b) 0
#define bpf_for(p,a,b) for ((p)=(a);(p)<(b);++(p))
#define X86_SIM_L_WRITE_REG_WIDTH(r,v,w) (regs[r]=((w)==32?(uint64_t)(uint32_t)(v):(uint64_t)(v)))
#define X86_SIM_L_READ_REG(r) regs[r]
#define X86_SIM_L_READ_REG_PTR(r) regs[r]
#define X86_SIM_L_REG_TAG(r) domain
#define X86_SIM_L_READ_MEM_VALUE(...) length
#define KPROG_PTR_ADD64_BITS(p,o) ((p)+(o))
#define KPROG_X86_MEM_LOAD(p,w) read_word(p)
#define KPROG_X86_MEM_STORE(p,w,v) write_word((p)-4096,(v))
unsigned char memory[8192]; uint64_t regs[6], flags, trace; unsigned length,domain;
uint64_t read_word(unsigned off){uint64_t v;memcpy(&v,memory+off,8);trace=trace*33+off;return v;}
void write_word(unsigned off,uint64_t v){memcpy(memory+off,&v,8);trace=trace*33+off+8192;}
uint64_t cmp32(unsigned a,unsigned b){unsigned r=a-b;return (a<b)|((uint64_t)!__builtin_parity(r&255)<<2)|((a^b^r)&16)|((uint64_t)(r==0)<<6)|((r>>31)<<7)|((uint64_t)(((a^b)&(a^r))>>31)<<11);}
'''
common+='\n'.join('#define '+k+' '+str(v) for k,v in ids.items())+'\n'+f'#define I {ids[index]}\n#define C {ids[counter]}\n#define V {ids[value]}\n'
funcs=[]
for label,emit in [('old',ns['append_x86_strided_copy']),('new',append_x86_strided_copy)]:
 lines=[];emit(lines,copy,isa=stub)
 if label=='new':
  body='\n'.join(lines);assert f'WRITE_REG_WIDTH({counter},' not in body.split('bpf_for',1)[1].split('\n\t\t}',1)[0]
 funcs.append('void '+label+'(void){\n'+'\n'.join(lines)+f'\nx86_l_{w[-1].end_addr:x}:;\n}}')
tail='''
void reference(void){unsigned more; do {regs[I]=(unsigned)regs[C];regs[V]=read_word(regs[I]);write_word(regs[I],regs[V]);regs[I]=(unsigned)(regs[C]+8);regs[C]=(unsigned)(regs[C]+16);flags=cmp32(regs[C],length);more=(unsigned)regs[C]<=length;regs[C]=(unsigned)regs[I];}while(more);}
struct result {unsigned char mem[8192];uint64_t reg[6],f,t;};
void run(void (*fn)(void),unsigned seed,struct result *out){for(unsigned j=0;j<8192;j++)memory[j]=(j*71+seed*13)&255;for(unsigned j=0;j<6;j++)regs[j]=0x1234567800000000ULL+j;regs[C]=0;regs[I]=0;regs['''+str(ids[source])+''']=0;regs['''+str(ids[dest])+''']=4096;flags=seed;trace=0;fn();memcpy(out->mem,memory,sizeof memory);memcpy(out->reg,regs,sizeof regs);out->f=flags;out->t=trace;}
int main(void){struct result a,b,c;unsigned tests=0;for(domain=0;domain<2;domain++)for(length=8;length<=4095;length++){run(reference,length,&a);run(old,length,&b);run(new,length,&c);if(memcmp(&a,&b,sizeof a)||memcmp(&a,&c,sizeof a)){printf("mismatch %u %u\\n",length,domain);return 1;}tests++;}printf("%u differential cases: memory, ordered accesses, registers, comparison flags agree\\n",tests);return 0;}
'''
scratch=Path('/var/tmp/kprog-tmp/copyhelper146');scratch.mkdir(parents=True,exist_ok=True);c=scratch/'iterator-test.c';c.write_text(common+'\n'.join(funcs)+tail)
p=subprocess.run(['cc','-O2','-D__bpf__',str(c),'-o',str(scratch/'iterator-test')],capture_output=True,text=True,stdin=subprocess.DEVNULL);assert p.returncode==0,p.stderr[:2000]
p=subprocess.run([str(scratch/'iterator-test')],capture_output=True,text=True,stdin=subprocess.DEVNULL);print(p.stdout.strip());assert p.returncode==0,p.stderr
(raw/'iterator-check.json').write_text(json.dumps({'cases':8176,'result':p.stdout.strip(),'P':'0x43a9','counter':counter,'index':index,'source':source,'dest':dest,'native':[{'P':hex(i.addr),'instruction':i.raw} for i in w]},indent=2)+'\n')

for replacement in [(w,index,'X86_RSP',mask),(w,'X86_RSP',counter,mask)]:
 lines=[];append_x86_strided_copy(lines,replacement,isa=stub);body='\n'.join(lines);assert 'regs[I] = (unsigned)regs[C];' in body
print('RSP index/counter retain decoded first MOV')
