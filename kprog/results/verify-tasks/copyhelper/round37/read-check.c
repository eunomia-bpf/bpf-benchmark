#include <stdint.h>
#include <stdio.h>
typedef uint64_t __u64;typedef int64_t __s64;typedef uint8_t __u8;
#define ARM64_SP 31
#define ARM64_SIM_TAG_STACK 1
#define ARM64_SIM_TAG_ABI 3
#define ARM64_SIM_TAG_RELOC_ADDR 4
#define ARM64_WIDTH_64 3
#define ARM64_SIM_L_KNOWN_NONSTACK_BASE known
#define KPROG_ARM64_MEM_BASE_SRC(S) (S)
#define KPROG_ARM64_MEM_BASE_SRC_SP_REGISTER 1
static int known; static unsigned tag,route; static __s64 __a64_sp=16,at;static unsigned char memory[256];
#define ARM64_SIM_L_REG_TAG_INTO(O,B) ((O)=tag)
#define ARM64_SIM_L_READ_REG_PTR_INTO(O,B) ((O)=memory+(B))
#define ARM64_SIM_L_STACK_READ_INTO(O,A,W) do {route=1;at=(A);(O)=7;}while(0)
#define ARM64_SIM_L_LOAD_PTR_AT_INTO(O,P,A) do {route=2;at=(P)-((void*)memory)+(A);(O)=memory+7;}while(0)
#define ARM64_SIM_L_UNSUPPORTED_OPCODE() do {route=9;}while(0)
#define KPROG_ARM64_LOAD_BYTES_OFFSET_INTO(O,P,A,W) do {route=4;at=(P)-((void*)memory)+(A);(O)=7;}while(0)
#include "kprog/formal/generated/arm64_mem_dispatch.h"
#include "read-before.h"
static __u64 before(int b,int off,int wid){__u8 src;__u64 v;KPROG_ARM64_MEM_READ_SRC_INTO(src,b==ARM64_SP,tag,wid);ARM64_SIM_L_MEM_READ_DISPATCH_INTO(v,b,off,wid,src);return v;}
#undef ARM64_SIM_L_MEM_READ_DISPATCH_INTO
#include "read-after.h"
static __u64 after(int b,int off,int wid){__u64 v;ARM64_SIM_L_MEM_READ_DISPATCH_INTO(v,b,off,wid,0);return v;}
int main(void){unsigned long n=0;for(tag=0;tag<256;tag++)for(known=-1;known<32;known++)for(int b=0;b<32;b++)for(int o=-2;o<3;o++)for(int z=0;z<4;z++){
route=0;at=0;__u64 v=before(b,o,z);unsigned r=route;__s64 a=at;route=0;at=0;__u64 u=after(b,o,z);if(v!=u||r!=route||a!=at){printf("mismatch %u %d %d %d %d",tag,known,b,o,z);return 1;}n++;}printf("%lu read-route, address and value comparisons passed",n);return 0;}
