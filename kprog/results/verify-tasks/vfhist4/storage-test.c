#define X86_SIM_ENABLE_STACK 1
#define X86_SIM_STACK_BYTES 24U
#define X86_SIM_STACK_VALUE_WORDS(M) M(1) M(2)
#include "/var/tmp/kprog-worktrees/kprog-vfhist4/kprog/x86/x86_sim_inline.h"
volatile unsigned selector;
int main(void) {
 int first=11, second=22;
 for (unsigned sample=0;sample<8;++sample) {
  selector=sample; unsigned path=selector;
  X86_SIM_L_DECLARE_STACK_VALUES();
  struct x86_sim_inline_value one={&X86_SIM_L_SV_PTR(1)};
  struct x86_sim_inline_value two={&X86_SIM_L_SV_PTR(2)};
  if (*one.pointer || *two.pointer || X86_SIM_L_SV_TAG_GET(1)) return 1;
  *one.pointer=path&1 ? &first : &second;
  X86_SIM_L_SV_TAG_SET(1, X86_SIM_TAG_MAP_VALUE);
  *two.pointer=*one.pointer;
  X86_SIM_L_SV_TAG_SET(2, X86_SIM_L_SV_TAG_GET(1));
  if (path&2) { *one.pointer=0; X86_SIM_L_SV_TAG_SET(1,X86_SIM_TAG_SCALAR); }
  if (*two.pointer!=(path&1 ? &first : &second) || X86_SIM_L_SV_TAG_GET(2)!=X86_SIM_TAG_MAP_VALUE) return 2;
  if ((path&2) && (*one.pointer || X86_SIM_L_SV_TAG_GET(1))) return 3;
 }
 return 0;
}
