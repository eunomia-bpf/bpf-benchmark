#include <stdint.h>
#include <stdio.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint8_t __u8;
#define ARM64_SP 31
#define ARM64_SIM_TAG_MAP_VALUE 8
#define ARM64_SIM_TAG_STACK 1
#define ARM64_SIM_TAG_RELOC_ADDR 4
#define ARM64_SIM_TAG_ABI 3
#define ARM64_SIM_TAG_SCALAR 0
#define KPROG_ABI_KIND_SKB 2
static unsigned tag, __a64_sim_is_xdp, __a64_sim_abi_kind, observed;
static __u64 raw, env;
static __s64 off,pre;
#define ARM64_SIM_L_REG_TAG_INTO(O,B) ((O)=tag)
#define ARM64_SIM_L_READ_REG_PTR_INTO(O,B) ((O)=(void *)(uintptr_t)raw)
#define ARM64_SIM_L_ADDRESS_OPACITY(V) __asm__ volatile("" : "+r"(V))
#define ARM64_SIM_L_READ_REG_RAW_INTO(O,B) ((O)=raw)
#define ARM64_SIM_L_MEM_BASE_OFF_INTO(O,A,I,M) ((O)=off)
#define KPROG_ARM64_MEM_PREPOST_PRE_DELTA(A,M) (pre)
#define ARM64_SIM_L_UNSPECIFIED() (observed++,env)
#define before(OUTPUT, BASE, INDEX, AUX, IMM) \
    do { \
        int __a64_fault_result = 0; \
        if ((BASE) != ARM64_SP) { \
            __u8 __a64_fault_tag; ARM64_SIM_L_REG_TAG_INTO(__a64_fault_tag, (BASE)); \
            if (__a64_fault_tag == ARM64_SIM_TAG_MAP_VALUE) { \
                void *__a64_fault_pointer; \
                ARM64_SIM_L_READ_REG_PTR_INTO(__a64_fault_pointer, (BASE)); \
                ARM64_SIM_L_ADDRESS_OPACITY(__a64_fault_pointer); \
                __a64_fault_result = __a64_fault_pointer == (void *)0; \
            } else if (__a64_fault_tag != ARM64_SIM_TAG_STACK && \
                __a64_fault_tag != ARM64_SIM_TAG_RELOC_ADDR && \
                !((__a64_sim_is_xdp || __a64_sim_abi_kind == KPROG_ABI_KIND_SKB) && \
                  __a64_fault_tag == ARM64_SIM_TAG_ABI)) { \
                if (__a64_fault_tag == ARM64_SIM_TAG_SCALAR) { \
                    __u64 __a64_fault_raw; __s64 __a64_fault_off; \
                    ARM64_SIM_L_READ_REG_RAW_INTO(__a64_fault_raw, (BASE)); \
                    ARM64_SIM_L_MEM_BASE_OFF_INTO(__a64_fault_off, (AUX), (INDEX), (IMM)); \
                    __a64_fault_result = (__a64_fault_raw + (__u64)__a64_fault_off + \
                        (__u64)KPROG_ARM64_MEM_PREPOST_PRE_DELTA((AUX), (IMM))) < 4096ULL; \
                } \
                if (!__a64_fault_result) __a64_fault_result = !!ARM64_SIM_L_UNSPECIFIED(); \
            } \
        } \
        (OUTPUT) = __a64_fault_result; \
    } while (0)
#define after(OUTPUT, BASE, INDEX, AUX, IMM) \
    do { \
        int __a64_fault_result = 0; \
        if ((BASE) != ARM64_SP) { \
            __u8 __a64_fault_tag; ARM64_SIM_L_REG_TAG_INTO(__a64_fault_tag, (BASE)); \
            if (__a64_fault_tag == ARM64_SIM_TAG_MAP_VALUE) { \
                void *__a64_fault_pointer; \
                ARM64_SIM_L_READ_REG_PTR_INTO(__a64_fault_pointer, (BASE)); \
                __a64_fault_result = __a64_fault_pointer == (void *)0; \
            } else if (__a64_fault_tag != ARM64_SIM_TAG_STACK && \
                __a64_fault_tag != ARM64_SIM_TAG_RELOC_ADDR && \
                !((__a64_sim_is_xdp || __a64_sim_abi_kind == KPROG_ABI_KIND_SKB) && \
                  __a64_fault_tag == ARM64_SIM_TAG_ABI)) { \
                if (__a64_fault_tag == ARM64_SIM_TAG_SCALAR) { \
                    __u64 __a64_fault_raw; __s64 __a64_fault_off; \
                    ARM64_SIM_L_READ_REG_RAW_INTO(__a64_fault_raw, (BASE)); \
                    ARM64_SIM_L_MEM_BASE_OFF_INTO(__a64_fault_off, (AUX), (INDEX), (IMM)); \
                    __a64_fault_result = (__a64_fault_raw + (__u64)__a64_fault_off + \
                        (__u64)KPROG_ARM64_MEM_PREPOST_PRE_DELTA((AUX), (IMM))) < 4096ULL; \
                } \
                if (!__a64_fault_result) __a64_fault_result = !!ARM64_SIM_L_UNSPECIFIED(); \
            } \
        } \
        (OUTPUT) = __a64_fault_result; \
    } while (0)
int main(void){unsigned count=0; const __u64 values[]={0,1,4095,4096,0x8000000000000000ULL,UINT64_MAX}; for(unsigned b=0;b<2;b++)for(tag=0;tag<16;tag++)for(__a64_sim_is_xdp=0;__a64_sim_is_xdp<2;__a64_sim_is_xdp++)for(__a64_sim_abi_kind=0;__a64_sim_abi_kind<3;__a64_sim_abi_kind++)for(unsigned v=0;v<6;v++)for(unsigned e=0;e<6;e++)for(off=-16;off<=16;off+=16)for(pre=-16;pre<=16;pre+=16){int a,z;raw=values[v];env=values[e];observed=0;before(a,b?31:0,0,0,0);unsigned n=observed;observed=0;after(z,b?31:0,0,0,0);if(a!=z||n!=observed)return 1;count++;}printf("%u fault-routing cases passed including address wrap, nullability and environment observation count",count);}
