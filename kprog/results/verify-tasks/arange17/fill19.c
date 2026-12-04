
#include <stdint.h>
#include <string.h>
#include <stdio.h>
typedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64;
static unsigned char actual[4112], expected[4112]; static unsigned length, byte, offset, clobber;
#define ARM64_X0 0
#define ARM64_X1 1
#define ARM64_X2 2
#define ARM64_WIDTH_64 8
#define ARM64_WIDTH_8 1
#define ARM64_SIM_L_READ_REG(r) ((r)==1?byte:length)
#define ARM64_SIM_L_READ_REG_PTR(r) (actual+offset)
#define ARM64_SIM_L_STORE_ADDR(p,w,v) do { __u64 value=(v); memcpy(p,&value,w); } while(0)
#define ARM64_SIM_L_HELPER_CLOBBERS() (++clobber)
#define bpf_for(i,a,b) for(i=a;i<b;++i)
#define ARM64_SIM_L_NONSTACK_BOUNDED_MEMSET(MAXIMUM) \
    do { \
        __u8 __a64_fill_byte = (__u8)ARM64_SIM_L_READ_REG(ARM64_X1); \
        __u64 __a64_fill_len = ARM64_SIM_L_READ_REG(ARM64_X2); \
        __u8 *__a64_fill_dst = ARM64_SIM_L_READ_REG_PTR(ARM64_X0); \
        __u64 __a64_fill_word = (__u64)__a64_fill_byte * 0x0101010101010101ULL; \
        int __a64_fill_position; \
        bpf_for(__a64_fill_position, 0, (MAXIMUM) / 8) { \
            __u64 __a64_fill_index = (__u32)__a64_fill_position; \
            if (__a64_fill_index >= (__a64_fill_len >> 3)) break; \
            ARM64_SIM_L_STORE_ADDR(__a64_fill_dst + __a64_fill_index * 8, ARM64_WIDTH_64, __a64_fill_word); \
        } \
        _Pragma("unroll") \
        for (__u64 __a64_fill_j = 0; __a64_fill_j < 7; ++__a64_fill_j) \
            if (__a64_fill_j < (__a64_fill_len & 7ULL)) \
                ARM64_SIM_L_STORE_ADDR(__a64_fill_dst + (__a64_fill_len & ~7ULL) + __a64_fill_j, ARM64_WIDTH_8, __a64_fill_byte); \
        ARM64_SIM_L_HELPER_CLOBBERS(); \
    } while (0)

int main(void) { unsigned cases=0;unsigned maxima[]={0,7,8,9,63,64,65,4095}; unsigned bytes[]={0,1,127,255};
for(unsigned m=0;m<8;++m)for(offset=0;offset<8;++offset)for(unsigned b=0;b<4;++b)for(length=0;length<=maxima[m];++length){
byte=bytes[b];memset(actual,0xa5,sizeof(actual));memcpy(expected,actual,sizeof(actual));memset(expected+offset,byte,length);clobber=0;
ARM64_SIM_L_NONSTACK_BOUNDED_MEMSET(maxima[m]);if(memcmp(actual,expected,sizeof(actual))||clobber!=1)return 1;++cases;}
printf("bounded fill differential: %u cases passed, maxima 0/7/8/9/63/64/65/4095, exact bytes and extent\n",cases);}
