from pathlib import Path
import subprocess,json,re,collections
root=Path('/var/tmp/kprog-worktrees/kprog-aframe213');tmp=Path('/var/tmp/kprog-tmp/aframe213');raw=Path('/workspaces/kprog-raw/aframe213')
parent=subprocess.check_output(['git','show','HEAD:kprog/arm64/arm64_sim_local_bpf.h'],cwd=root,text=True,stdin=subprocess.DEVNULL)
candidate=(root/'kprog/arm64/arm64_sim_local_bpf.h').read_text()
prefix='''
typedef unsigned long long __u64;typedef long long __s64;typedef unsigned int __u32;typedef unsigned char __u8;
#define ARM64_SP 31
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_TAG_STACK 2
#define ARM64_SIM_TAG_RETURN 3
#define ARM64_SIM_L_KNOWN_NONSTACK_BASE 9
#define KPROG_ARM64_GPR_COUNT 31
#define KPROG_ARM64_GPR_CELL(R) (R)
union cell {__u64 x;void *ptr;};
static union cell cells[31];static union cell *__a64_cells[31];
static __u8 tags[31];static __u8 *__a64_tag_cells[31];
static __s64 __a64_sp;static __u64 stage;static unsigned outputs;
#define ARM64_SIM_L_STACK_BASE_INTO(O) ((O)=0x12340000ULL)
#define ARM64_SIM_L_RETURN_BASE_INTO(O) ((O)=0x56780000ULL)
static __u64 effect(__u64 v){stage=stage*10+1;return v;}
static __u64 output[2];
static __u64 *out(void){outputs++;return &output[0];}
'''
def mac(s):
 names=['ARM64_SIM_L_MATERIALIZE_INTO','ARM64_SIM_L_READ_REG_RAW_VALUE','ARM64_SIM_L_READ_REG_RAW_INTO','ARM64_SIM_L_REG_TAG_VALUE','ARM64_SIM_L_REG_TAG_INTO','ARM64_SIM_L_READ_REG_INTO_CAPTURED','ARM64_SIM_L_READ_REG_INTO','ARM64_SIM_L_READ_REG']
 lines=s.splitlines();out=[]
 for name in names:
  for i,line in enumerate(lines):
   if line.startswith('#define '+name+'('):
    block=[line]
    while block[-1].endswith('\\'):
     i+=1;block.append(lines[i])
    out.append('\n'.join(block));break
 return '\n'.join(out)+'\n'

body='''
static void dynamic(unsigned r){ARM64_SIM_L_READ_REG_INTO(*out(),effect(r));output[1]=ARM64_SIM_L_READ_REG(effect(r));}
static void constant(unsigned r){switch(r){
'''+''.join(f'case {i}:ARM64_SIM_L_READ_REG_INTO(*out(),{i});output[1]=ARM64_SIM_L_READ_REG({i});break;\n' for i in range(35))+'''}}
int test(unsigned r){for(unsigned i=0;i<31;i++){__a64_cells[i]=&cells[i];__a64_tag_cells[i]=&tags[i];}dynamic(r);constant(9);return (__u32)(output[0]+output[1]+stage+outputs);}
'''
main='''
extern int printf(const char *,...);
int main(void){__u64 h=0;unsigned cases=0;for(unsigned mode=0;mode<2;mode++)for(unsigned r=0;r<35;r++)for(unsigned t=0;t<8;t++)for(unsigned z=0;z<16;z++){
for(unsigned i=0;i<31;i++){cells[i].x=0x123456789abcdef0ULL*(z+1)+i;tags[i]=t;__a64_cells[i]=&cells[i];__a64_tag_cells[i]=&tags[i];}
__a64_sp=(__s64)(0xabcdef0123456789ULL*(z+1));stage=0;outputs=0;output[0]=output[1]=0;if(mode)constant(r);else dynamic(r);
h=(h^output[0]^output[1]^stage^outputs)*1099511628211ULL;cases++;}printf("%u %llu\\n",cases,h);}
'''
result={}
for n,s in [('parent',parent),('candidate',candidate)]:
 src=tmp/'fixture.c';src.write_text(prefix+mac(s)+body+main);result[n]={}
 for level in [0,2]:
  exe=tmp/'fixture';p=subprocess.run(['clang-18',f'-O{level}','-w',str(src),'-o',str(exe)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
  if p.returncode:raise RuntimeError(p.stderr[:3000])
  result[n]['O'+str(level)]=subprocess.check_output([str(exe)],stdin=subprocess.DEVNULL,text=True).strip()
 src.write_text(prefix+mac(s)+body)
 obj=tmp/(n+'.o');subprocess.run(['clang-18','-target','bpf','-O2','-g','-w','-c',str(src),'-o',str(obj)],check=True,stdin=subprocess.DEVNULL,capture_output=True)
 ir=tmp/(n+'.ll');subprocess.run(['clang-18','-target','bpf','-O2','-Xclang','-disable-llvm-passes','-emit-llvm','-S',str(src),'-o',str(ir)],check=True,stdin=subprocess.DEVNULL,capture_output=True)
 ops=collections.Counter(re.findall(r'^  (?:%[^=]+ = )?([a-z]+) ',ir.read_text(),re.M));result[n]['instructions']=sum(ops.values());result[n]['allocations']=ops['alloca']
assert len({result[n]['O'+str(o)] for n in result for o in [0,2]})==1,result
p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(tmp/'parent.o'),str(tmp/'candidate.o')],stdin=subprocess.DEVNULL,capture_output=True,text=True);result['bsame']={'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
(raw/'reads-unit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
