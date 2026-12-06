from pathlib import Path
import subprocess,json,re,collections
root=Path('/var/tmp/kprog-worktrees/kprog-aframe214');tmp=Path('/var/tmp/kprog-tmp/aframe214');raw=Path('/workspaces/kprog-raw/aframe214')
parent=subprocess.check_output(['git','show','HEAD:kprog/arm64/arm64_sim_local_bpf.h'],cwd=root,text=True,stdin=subprocess.DEVNULL)
candidate=(root/'kprog/arm64/arm64_sim_local_bpf.h').read_text()
prefix='''
typedef unsigned long long __u64;typedef long long __s64;typedef unsigned int __u32;typedef unsigned char __u8;
#define ARM64_SP 31
#define ARM64_WIDTH_32 4
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_TAG_STACK 2
#define KPROG_ARM64_GPR_COUNT 31
#define KPROG_ARM64_GPR_CELL(R) (R)
#define KPROG_ARM64_REG_WRITABLE(R) ((R)!=30)
#define KPROG_ARM64_APPLY_WIDTH(V,W) ((W)==4?(__u64)(__u32)(V):(__u64)(V))
#define KPROG_ARM64_WRITE_ARM(X) (X)
#define KPROG_ARM64_WRITE_ARM_NARROW 1
union cell {__u64 x;void *ptr;};
static union cell cells[31];static union cell *__a64_cells[31];
static __u8 tags[31];static __u8 *__a64_tag_cells[31];
static __s64 __a64_sp;static __u64 stage,released;
#define ARM64_SIM_L_STACK_BASE_INTO(O) ((O)=0x12340000ULL)
#define ARM64_SIM_L_MATERIALIZE_INTO(O,V,T) ((O)=(V)+((T)==2?0x12340000ULL:(T)==3?0x56780000ULL:0))
#define ARM64_SIM_L_STACK_RELEASE(O) (released=(O))
static __u64 effect(__u64 v,unsigned n){stage=stage*10+n;return v;}
'''
mac=lambda s:s[s.index('#define ARM64_SIM_L_WRITE_REG_INDEX'):s.index('#define ARM64_SIM_L_WRITE_REG_MAP_PTR')]
body='''
#ifndef ARM64_SIM_L_WRITE_REG_PTR_STABLE_TAG
#define ARM64_SIM_L_WRITE_REG_PTR_STABLE_TAG(R,V,T) ARM64_SIM_L_WRITE_REG_PTR_TAG(R,V,T)
#endif

static void dynamic(unsigned r,__u64 v,unsigned t,unsigned w){ARM64_SIM_L_WRITE_REG_WIDTH(effect(r,1),effect(v,2),w);ARM64_SIM_L_WRITE_REG_PTR_TAG(effect(r,3),effect(v,4),effect(t,5));}
static void constant(unsigned r,__u64 v,unsigned t,unsigned w){switch(r){
'''+''.join(f'case {i}: if(w==4)ARM64_SIM_L_WRITE_REG_WIDTH({i},effect(v,2),4);else ARM64_SIM_L_WRITE_REG_WIDTH({i},effect(v,2),8);ARM64_SIM_L_WRITE_REG_PTR_TAG({i},effect(v,4),effect(t,5));break;\n' for i in range(35))+'''}}
int test(unsigned r,__u64 v,unsigned t){for(unsigned i=0;i<31;i++){__a64_cells[i]=&cells[i];__a64_tag_cells[i]=&tags[i];}dynamic(r,v,t,4);constant(9,v,t,8);return (__u32)(cells[9].x+stage+released);}
'''
body+='\nstatic void stable(unsigned r,__u64 v,unsigned t){switch(r){'+''.join(f'case {i}:ARM64_SIM_L_WRITE_REG_PTR_STABLE_TAG({i},effect(v,4),t);break;\n' for i in range(35))+'}}\n'
body+='\nstatic void literal(unsigned r,__u64 v,unsigned t){switch(t){'+''.join(f'case {t}:switch(r){{'+''.join(f'case {i}:ARM64_SIM_L_WRITE_REG_PTR_TAG({i},effect(v,4),{t});break;\n' for i in range(35))+'}break;\n' for t in range(8))+'}}\n'
body=body.replace('int test(', 'static void stable(unsigned,__u64,unsigned);static void literal(unsigned,__u64,unsigned);\nint test(').replace('dynamic(r,v,t,4);constant(9,v,t,8);', 'dynamic(r,v,t,4);constant(9,v,t,8);stable(9,v,t);literal(9,v,t);')
main='''
extern int printf(const char *,...);
int main(void){__u64 h=0;unsigned cases=0;for(unsigned mode=0;mode<4;mode++)for(unsigned r=0;r<35;r++)for(unsigned t=0;t<8;t++)for(unsigned w=4;w<=8;w+=4)for(unsigned z=0;z<8;z++){
for(unsigned i=0;i<31;i++){cells[i].x=0xdead0000ULL+i;tags[i]=7;__a64_cells[i]=&cells[i];__a64_tag_cells[i]=&tags[i];}
__a64_sp=0x1234;stage=released=0;__u64 v=(0x123456789abcdef0ULL*(z+1));if(mode==3)literal(r,v,t);else if(mode==2)stable(r,v,t);else if(mode)constant(r,v,t,w);else dynamic(r,v,t,w);
for(unsigned i=0;i<31;i++)h=(h^cells[i].x^tags[i])*1099511628211ULL;h=(h^stage^released^__a64_sp)*1099511628211ULL;cases++;}printf("%u %llu\\n",cases,h);}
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
assert p.returncode==0, p.stdout+p.stderr
(raw/'writes-unit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
