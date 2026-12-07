#define ARM64_SIM_ENABLE_STACK 1
#define ARM64_SIM_STACK_BYTES 64U
#define ARM64_SIM_STACK_BIAS 32LL
static unsigned payload_writes;
#define ARM64_SIM_L_STACK_PAYLOAD_LOAD(INDEX) (__a64_stack_payload[(INDEX)])
#define ARM64_SIM_L_STACK_PAYLOAD_STORE(INDEX, VALUE) do { __a64_stack_payload[(INDEX)] = (VALUE); ++payload_writes; } while (0)
#include "kprog/arm64/arm64_sim_local_bpf.h"
#include <assert.h>
unsigned long native_lab_entry_input(unsigned int kind) { return 0x100000UL; }
void arm64_sim_unsupported_opcode(void) { abort(); }
void check(unsigned char tag, unsigned long relative, unsigned width, unsigned off, unsigned src) {
 ARM64_SIM_ENTRY_RAW((void *)0);
 __a64_n=1; __a64_z=0; __a64_c=1; __a64_v=0;
 __a64_sp=-32; __a64_x30.x=relative; __a64_x30_tag=tag;
 __a64_x29.x=relative; __a64_x29_tag=tag; payload_writes=0;
 for(unsigned i=0;i<8;i++) __a64_stack_payload[i]=0x55;
 ARM64_SIM_L_MEM_WRITE_REG(ARM64_SP, ARM64_REG_NONE, ARM64_AUX_MEM(ARM64_REG_NONE, ARM64_MOD_NONE, 0, 0), off, 0, width, src);
 assert(__a64_n==1 && __a64_z==0 && __a64_c==1 && __a64_v==0);
 unsigned long expected=relative+((tag==ARM64_SIM_TAG_RETURN || tag==ARM64_SIM_TAG_STACK)?0x100000UL:0);
 for(unsigned i=0;i<width;i++) assert(__a64_stack.b[off+i]==((expected>>(8*i))&255));
 if(width==ARM64_WIDTH_64 && off==16 && (tag==ARM64_SIM_TAG_RETURN || tag==ARM64_SIM_TAG_STACK)) {
  assert(__a64_stack_payload[2]==relative);
  assert(payload_writes == 1U);
  __u64 restored; ARM64_SIM_L_MEM_PAYLOAD_INTO(restored, ARM64_SP, ARM64_REG_NONE, ARM64_AUX_MEM(ARM64_REG_NONE, ARM64_MOD_NONE, 0, 0), off, 0, expected, tag);
  assert(restored==relative);
 } else { assert(__a64_stack_payload[2]==0x55); assert(payload_writes==0); }
}
int main(void) {
 unsigned char tags[]={ARM64_SIM_TAG_RETURN,ARM64_SIM_TAG_STACK,ARM64_SIM_TAG_SCALAR};
 for(unsigned src=ARM64_X29;src<=ARM64_X30;src++)
 for(unsigned i=0;i<3;i++) for(unsigned w=4;w<=8;w+=4) for(unsigned off=16;off<=17;off++) {
  check(tags[i],0,w,off,src);check(tags[i],24,w,off,src);check(tags[i],~0UL,w,off,src);
 }
 return 0;
}
