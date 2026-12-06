from pathlib import Path
import ast,textwrap,subprocess,json
W=Path('/var/tmp/kprog-worktrees/kprog-arange132');R=Path('/workspaces/kprog-raw/arange132');S=Path('/var/tmp/kprog-tmp/arange132/unit');S.mkdir(parents=True,exist_ok=True)
source=(W/'kprog/verifier_shaping.py').read_text();tree=ast.parse(source)
node=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='emit_store')
env=dict(stores={0xba0:(8,'ARM64_X11','ARM64_X12'),0xbec:(4,'ARM64_X10','ARM64_X8'),0xbfc:(2,'ARM64_X10','ARM64_X8'),0xc0c:(1,'ARM64_X10','ARM64_X8')},shared_origin=True)
exec(textwrap.dedent(ast.get_source_segment(source,node)),env)
h=(W/'kprog/arm64/arm64_sim_local_bpf.h').read_text();start=h.index('#define ARM64_SIM_L_MATERIALIZE_INTO');end=h.index('\n} while (0)',start)+len('\n} while (0)');original=h[start:end]
preamble="""#include <stdint.h>
#include <stdio.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8;
static __u64 raw,stack_base,return_base,observed; static __u8 tag;static int writes;
#define ARM64_SIM_TAG_STACK 4U
#define ARM64_SIM_TAG_RETURN 10U
#define ARM64_SIM_L_STACK_BASE_INTO(O) ((O)=stack_base)
#define ARM64_SIM_L_RETURN_BASE_INTO(O) ((O)=return_base)
#define ARM64_SIM_L_READ_REG_RAW_INTO(O,R) ((O)=raw)
#define ARM64_SIM_L_REG_TAG_INTO(O,R) ((O)=tag)
#define ARM64_SIM_L_ADDRESS_OPACITY(O) ((void)(O))
#define ARM64_SIM_L_READ_REG(R) 0ULL
#define ARM64_SIM_L_STACK_READ(O,W) 0ULL
#define ARM64_SIM_L_STORE_ADDR(A,W,V) do {observed=(V);writes++;}while(0)
"""
functions=''
for i,pc in enumerate(env['stores']):functions+='static void candidate'+str(i)+'(void){ __u64 __a64_copy_origin=0; __u8 *__a64_copy_dest_base=0;'+env['emit_store'](pc)+'}\n'
main="""int main(void){unsigned long cases=0; const __u64 values[]={0,1,0x7fffffffffffffffULL,0x8000000000000000ULL,~0ULL};
for(unsigned t=0;t<256;t++)for(unsigned v=0;v<5;v++)for(unsigned s=0;s<5;s++)for(unsigned r=0;r<5;r++){
tag=t;raw=values[v];stack_base=values[s];return_base=values[r];__u64 expected;ARM64_SIM_L_MATERIALIZE_INTO(expected,raw,tag);
void(*f[])(void)={candidate0,candidate1,candidate2,candidate3};for(unsigned k=0;k<4;k++){writes=0;f[k]();if(observed!=expected || writes!=1)return 1;cases++;}}
printf("coordinate materialization cases: %lu\\n",cases);return 0;}
"""
(S/'test.c').write_text(preamble+original+'\n'+functions+main)
subprocess.run(['cc','-std=gnu11','-O2',str(S/'test.c'),'-o',str(S/'test')],check=True,stdin=subprocess.DEVNULL)
p=subprocess.run([str(S/'test')],check=True,capture_output=True,text=True,stdin=subprocess.DEVNULL)
(R/'materialization-test.json').write_text(json.dumps(dict(status='passed',cases=128000,all_byte_tags=True,widths=[8,4,2,1],stdout=p.stdout),indent=2)+'\n');print(p.stdout.strip())
