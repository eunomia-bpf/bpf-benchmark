
#include <stdint.h>
#include <string.h>
#include <stdio.h>
typedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64;
static __u64 regs[3]; static int clobbers;
#define ARM64_X0 0
#define ARM64_X1 1
#define ARM64_X2 2
#define ARM64_WIDTH_64 8
#define ARM64_WIDTH_8 1
#define ARM64_SIM_L_READ_REG(R) regs[R]
#define ARM64_SIM_L_READ_REG_PTR(R) ((__u8 *)(uintptr_t)regs[R])
#define ARM64_SIM_L_HELPER_CLOBBERS() (++clobbers)
#define bpf_for(I,L,H) for ((I)=(L); (I)<(int)(H); ++(I))
#define ARM64_SIM_L_STORE_ADDR(P,W,V) do { __u64 v_=(V); memcpy((P),&v_,(W)); } while(0)
#define ARM64_SIM_L_NONSTACK_BOUNDED_MEMSET(MAXIMUM) \
    do { \
        __u8 __a64_fill_byte = (__u8)ARM64_SIM_L_READ_REG(ARM64_X1); \
        __u64 __a64_fill_len = ARM64_SIM_L_READ_REG(ARM64_X2); \
        __u8 *__a64_fill_dst = ARM64_SIM_L_READ_REG_PTR(ARM64_X0); \
        __u64 __a64_fill_word = (__u64)__a64_fill_byte * 0x0101010101010101ULL; \
        __u64 __a64_fill_bulk = __a64_fill_len >> 3; \
        int __a64_fill_position; \
        bpf_for(__a64_fill_position, 0, __a64_fill_bulk + (__a64_fill_len & 7)) { \
            __u64 __a64_fill_index = (__u32)__a64_fill_position & ((1U << (32 - __builtin_clz((unsigned)((MAXIMUM) / 8 + 6)))) - 1); \
            __u64 __a64_fill_offset = __a64_fill_index < __a64_fill_bulk ? \
                __a64_fill_index * 8 : __a64_fill_bulk * 7 + __a64_fill_index; \
            if (__a64_fill_offset >= __a64_fill_len) break; \
            __u64 __a64_fill_step = __a64_fill_index < __a64_fill_bulk ? 8 : 1; \
            ARM64_SIM_L_STORE_ADDR(__a64_fill_dst + __a64_fill_offset, __a64_fill_step, __a64_fill_word); \
        } \
        ARM64_SIM_L_HELPER_CLOBBERS(); \
    } while (0)

int main(void) {
 unsigned char got[4120], expected[4120]; unsigned count=0;
 for(unsigned n=0;n<=4095;n++) for(unsigned b=0;b<4;b++) for(unsigned o=0;o<8;o++) {
  unsigned char byte=(unsigned char[]){0,1,128,255}[b];
  memset(got,0x55,sizeof got); memset(expected,0x55,sizeof expected);
  memset(expected+8+o,byte,n); regs[0]=(uintptr_t)(got+8+o); regs[1]=byte; regs[2]=n; clobbers=0;
  ARM64_SIM_L_NONSTACK_BOUNDED_MEMSET(4095);
  if(memcmp(got,expected,sizeof got)||clobbers!=1) return 1;
  count++;
 }
 printf("semantic cases %u passed\n",count);
}
