from pathlib import Path
import subprocess,json
W=Path('/var/tmp/kprog-worktrees/kprog-arange76');R=Path('/workspaces/kprog-raw/arange76');S=Path('/var/tmp/kprog-tmp/arange76');S.mkdir(parents=True,exist_ok=True)
s=(W/'kprog/verifier_range_shaping.h').read_text();start=s.index('#undef ARM64_SIM_TAG_STORAGE_BYTES');end=s.index('/* Architectural bytes',start);macros=s[start:end]
start=s.index('#define ARM64_SIM_L_SCALAR_STACK_INVALIDATE()');end=s.index('\n#else',start);macros+='\n'+s[start:end]
h=r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <assert.h>
typedef uint64_t __u64;typedef uint32_t __u32;typedef uint8_t __u8;
typedef __u64 arm64_sim_tag_word __attribute__((may_alias));
#define KPROG_ARM64_STACK_TAG_SLOTS(C) (((C)+7U)/8U)
#define ARM64_SIM_STACK_BYTES 1024U
#define ARM64_SIM_STACK_SAVED_SCALAR 11U
#define ARM64_SIM_STACK_SAVED_SCALAR32 12U
'''
m=r'''
static _Alignas(8) __u8 __a64_stack_tag[ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES)+16];
static __u8 model[128];
static unsigned checks;
static void check(void){
 for(unsigned i=0;i<128;i++){__u8 out;ARM64_SIM_L_TAG_GET_INTO(out,i);assert(out==model[i]);checks++;}
 for(unsigned i=ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES);i<sizeof __a64_stack_tag;i++)assert(__a64_stack_tag[i]==0xa5);
}
int main(void){
 memset(__a64_stack_tag+ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES),0xa5,16);
 assert(ARM64_SIM_L_TAG_WORD_PTR(38)!=ARM64_SIM_L_TAG_WORD_PTR(42));
 for(unsigned i=0;i<128;i++)if(i!=38&&i!=42){assert(ARM64_SIM_L_TAG_WORD_PTR(i)!=ARM64_SIM_L_TAG_WORD_PTR(38));assert(ARM64_SIM_L_TAG_WORD_PTR(i)!=ARM64_SIM_L_TAG_WORD_PTR(42));}
 for(unsigned seed=0;seed<16;seed++){
  for(unsigned i=0;i<128;i++){model[i]=(i+seed)%16;ARM64_SIM_L_TAG_SET(i,model[i]);}
  for(unsigned i=0;i<128;i++)for(unsigned t=0;t<16;t++){ARM64_SIM_L_TAG_SET(i,t);model[i]=t;check();}
  for(unsigned i=0;i<128;i++){model[i]=(i+seed)%16;ARM64_SIM_L_TAG_SET(i,model[i]);}
  ARM64_SIM_L_SCALAR_STACK_INVALIDATE();
  for(unsigned i=0;i<128;i++)if(model[i]==11||model[i]==12)model[i]=0;
  check();
 }
 printf("{\"tag_comparisons\":%u,\"storage_bytes\":%u,\"slot38_slot42_independent\":true,\"bounds_and_scalar_invalidation\":true}\n",checks,ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES));
}
'''
p=S/'tags.c';p.write_text(h+macros+m);b=S/'tags';subprocess.run(['cc','-O2','-Werror',str(p),'-o',str(b)],check=True,stdin=subprocess.DEVNULL);out=subprocess.check_output([str(b)],text=True,stdin=subprocess.DEVNULL);json.loads(out);(R/'tag-equivalence.json').write_text(out);print(out.strip())
