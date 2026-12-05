#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
typedef uint8_t __u8; typedef uint64_t __u64;
#define ARM64_X0 0
#define ARM64_X1 1
#define ARM64_X2 2
#define ARM64_WIDTH_64 8
#define ARM64_WIDTH_8 1
static uint8_t dst[8192]; static uint64_t regs[3];
static unsigned n,clobbers; static struct {uint64_t off,width,value;} events[8192], saved[8192];
#define ARM64_SIM_L_READ_REG(R) regs[R]
#define ARM64_SIM_L_READ_REG_PTR(R) dst
#define ARM64_SIM_L_STORE_ADDR(P,W,V) do {events[n].off=(P)-dst;events[n].width=(W);events[n++].value=(V);}while(0)
#define ARM64_SIM_L_HELPER_CLOBBERS() (++clobbers)
#define OLD() \
    do { \
        __u8 __a64_fill_byte = (__u8)ARM64_SIM_L_READ_REG(ARM64_X1); \
        __u64 __a64_fill_word = (__u64)__a64_fill_byte * 0x0101010101010101ULL; \
        __u64 __a64_fill_len = ARM64_SIM_L_READ_REG(ARM64_X2); \
        __u8 *__a64_fill_dst = ARM64_SIM_L_READ_REG_PTR(ARM64_X0); \
        __u64 __a64_fill_i = 0, __a64_fill_bulk = __a64_fill_len & ~7ULL; \
        for (; __a64_fill_i < (__a64_fill_len & ~63ULL); __a64_fill_i += 64) { \
            _Pragma("unroll") \
            for (__u64 __a64_fill_j = 0; __a64_fill_j < 64; __a64_fill_j += 8) \
                ARM64_SIM_L_STORE_ADDR(__a64_fill_dst + __a64_fill_i + __a64_fill_j, ARM64_WIDTH_64, __a64_fill_word); \
        } \
        for (__u64 __a64_fill_j = 0; __a64_fill_j < (__a64_fill_len & 56ULL); __a64_fill_j += 8) \
            ARM64_SIM_L_STORE_ADDR(__a64_fill_dst + (__a64_fill_len & ~63ULL) + __a64_fill_j, ARM64_WIDTH_64, __a64_fill_word); \
        for (__a64_fill_i = 0; __a64_fill_i < (__a64_fill_len & 7ULL); ++__a64_fill_i) \
            ARM64_SIM_L_STORE_ADDR(__a64_fill_dst + __a64_fill_bulk + __a64_fill_i, ARM64_WIDTH_8, __a64_fill_byte); \
        ARM64_SIM_L_HELPER_CLOBBERS(); \
    } while (0)
#define NEW() \
    do { \
        __u8 __a64_fill_byte = (__u8)ARM64_SIM_L_READ_REG(ARM64_X1); \
        __u64 __a64_fill_word = (__u64)__a64_fill_byte * 0x0101010101010101ULL; \
        __u64 __a64_fill_len = ARM64_SIM_L_READ_REG(ARM64_X2); \
        __u8 *__a64_fill_dst = ARM64_SIM_L_READ_REG_PTR(ARM64_X0); \
        __u64 __a64_fill_i = 0, __a64_fill_bulk = __a64_fill_len & ~7ULL; \
        for (; __a64_fill_i < (__a64_fill_len & ~63ULL); __a64_fill_i += 64) { \
            _Pragma("unroll") \
            for (__u64 __a64_fill_j = 0; __a64_fill_j < 64; __a64_fill_j += 8) \
                ARM64_SIM_L_STORE_ADDR(__a64_fill_dst + __a64_fill_i + __a64_fill_j, ARM64_WIDTH_64, __a64_fill_word); \
        } \
        _Pragma("unroll") \
        for (__u64 __a64_fill_j = 0; __a64_fill_j < 56; __a64_fill_j += 8) \
            if (__a64_fill_j < (__a64_fill_len & 56ULL)) \
                ARM64_SIM_L_STORE_ADDR(__a64_fill_dst + (__a64_fill_len & ~63ULL) + __a64_fill_j, ARM64_WIDTH_64, __a64_fill_word); \
        _Pragma("unroll") \
        for (__a64_fill_i = 0; __a64_fill_i < 7; ++__a64_fill_i) \
            if (__a64_fill_i < (__a64_fill_len & 7ULL)) \
                ARM64_SIM_L_STORE_ADDR(__a64_fill_dst + __a64_fill_bulk + __a64_fill_i, ARM64_WIDTH_8, __a64_fill_byte); \
        ARM64_SIM_L_HELPER_CLOBBERS(); \
    } while (0)
int main(void) {unsigned cases=0;for(unsigned len=0;len<=4096;len++)for(unsigned byte=0;byte<256;byte+=17){
 regs[1]=byte;regs[2]=len;n=0;clobbers=0;OLD();unsigned oldn=n;
 for(unsigned i=0;i<n;i++)saved[i]=events[i];if(clobbers!=1)return 1;
 n=0;clobbers=0;NEW();if(n!=oldn||clobbers!=1)return 2;
 for(unsigned i=0;i<n;i++)if(events[i].off!=saved[i].off||events[i].width!=saved[i].width||events[i].value!=saved[i].value)return 3;
 cases++;}printf("ordered store traces and clobbers agree: %u cases\n",cases);return 0;}
