#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint8_t __u8;
struct state { uint8_t tag[128]; uint64_t payload[128],pointer[128]; int aliases; } state;
int sp;
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_TAG_STACK 1
#define ARM64_SIM_TAG_RETURN 2
#define ARM64_SIM_STACK_SAVED_SCALAR32 5
#define ARM64_SIM_L_STACK_INDEX(x) ((__u64)(x))
#define ARM64_SIM_L_STACK_SP() sp
#define ARM64_SIM_L_TAG_GET_INTO(out,n) ((out)=state.tag[(n)])
#define ARM64_SIM_L_TAG_SET(n,v) (state.tag[(n)]=(v))
#define ARM64_SIM_L_STACK_PAYLOAD_STORE(n,v) (state.payload[(n)]=(v))
#define ARM64_SIM_L_STACK_PAYLOAD_LOAD(n) (state.payload[(n)])
#define ARM64_SIM_L_STACK_POINTER_TAG(t) ((t)==3||(t)==4)
#define ARM64_SIM_L_STACK_POINTER_READ_INTO(out,n) ((out)=state.pointer[(n)])
#define ARM64_SIM_L_STACK_POINTER_SAVE(n,v) (state.pointer[(n)]=(v))
#define ARM64_SIM_L_SCALAR_STACK_ALIAS_WRITE() (state.aliases++)
#define OLD(DST, DTAG, SRC, STAG, LEN, COPY) \
    do { \
        if ((DTAG) == ARM64_SIM_TAG_STACK) { \
            __u64 __a64_mt_dst = ARM64_SIM_L_STACK_INDEX(DST); \
            __u64 __a64_mt_len = (LEN); \
            for (__u64 __a64_mt_i = 0; __a64_mt_i < __a64_mt_len;) { \
                __u64 __a64_mt_at = __a64_mt_dst + __a64_mt_i; \
                if (!__a64_mt_i || !(__a64_mt_at & 7U)) { \
                    __u8 __a64_mt_tag = ARM64_SIM_TAG_SCALAR; \
                    if ((COPY) && (STAG) == ARM64_SIM_TAG_STACK && \
                        (__s64)(SRC)+(__s64)__a64_mt_i>=ARM64_SIM_L_STACK_SP() && \
                        (__s64)(DST)+(__s64)__a64_mt_i>=ARM64_SIM_L_STACK_SP() && \
                        !(__a64_mt_at & 7U) && __a64_mt_len - __a64_mt_i >= 8U) { \
                        __u64 __a64_mt_src = ARM64_SIM_L_STACK_INDEX(SRC) + __a64_mt_i; \
                        if (!(__a64_mt_src & 7U)) { \
                            ARM64_SIM_L_TAG_GET_INTO(__a64_mt_tag, __a64_mt_src >> 3); \
                            if (__a64_mt_tag == ARM64_SIM_TAG_STACK || __a64_mt_tag == ARM64_SIM_TAG_RETURN) \
                                ARM64_SIM_L_STACK_PAYLOAD_STORE(__a64_mt_at >> 3, ARM64_SIM_L_STACK_PAYLOAD_LOAD(__a64_mt_src >> 3)); \
                            if (ARM64_SIM_L_STACK_POINTER_TAG(__a64_mt_tag) || __a64_mt_tag == ARM64_SIM_STACK_SAVED_SCALAR32) { \
                                __u64 __a64_mt_pointer; \
                                ARM64_SIM_L_STACK_POINTER_READ_INTO(__a64_mt_pointer, __a64_mt_src >> 3); \
                                ARM64_SIM_L_STACK_POINTER_SAVE(__a64_mt_at >> 3, __a64_mt_pointer); \
                            } \
                        } \
                    } \
                    ARM64_SIM_L_TAG_SET(__a64_mt_at >> 3, (__a64_mt_tag)); \
                } \
                __u64 __a64_mt_step = 8U - (__a64_mt_at & 7U); \
                if (__a64_mt_len - __a64_mt_i <= __a64_mt_step) \
                    break; \
                __a64_mt_i += __a64_mt_step; \
            } \
        } else { ARM64_SIM_L_SCALAR_STACK_ALIAS_WRITE(); } \
    } while (0)
void old(int dst,int dt,int src,int st,int len,int copy){OLD(dst,dt,src,st,len,copy);}
#define NEW(DST, DTAG, SRC, STAG, LEN, COPY) \
    do { \
        if ((DTAG) == ARM64_SIM_TAG_STACK) { \
            __u64 __a64_mt_dst = ARM64_SIM_L_STACK_INDEX(DST); \
            __u64 __a64_mt_len = (LEN); \
            /* The source kind and helper result are invariant for the transfer. */ \
            if (!(COPY) || (STAG) != ARM64_SIM_TAG_STACK) { \
                for (__u64 __a64_mt_i = 0; __a64_mt_i < __a64_mt_len;) { \
                    __u64 __a64_mt_at = __a64_mt_dst + __a64_mt_i; \
                    ARM64_SIM_L_TAG_SET(__a64_mt_at >> 3, ARM64_SIM_TAG_SCALAR); \
                    __u64 __a64_mt_step = 8U - (__a64_mt_at & 7U); \
                    if (__a64_mt_len - __a64_mt_i <= __a64_mt_step) break; \
                    __a64_mt_i += __a64_mt_step; \
                } \
            } else for (__u64 __a64_mt_i = 0; __a64_mt_i < __a64_mt_len;) { \
                __u64 __a64_mt_at = __a64_mt_dst + __a64_mt_i; \
                { \
                    __u8 __a64_mt_tag = ARM64_SIM_TAG_SCALAR; \
                    if ( \
                        (__s64)(SRC)+(__s64)__a64_mt_i>=ARM64_SIM_L_STACK_SP() && \
                        (__s64)(DST)+(__s64)__a64_mt_i>=ARM64_SIM_L_STACK_SP() && \
                        !(__a64_mt_at & 7U) && __a64_mt_len - __a64_mt_i >= 8U) { \
                        __u64 __a64_mt_src = ARM64_SIM_L_STACK_INDEX(SRC) + __a64_mt_i; \
                        if (!(__a64_mt_src & 7U)) { \
                            ARM64_SIM_L_TAG_GET_INTO(__a64_mt_tag, __a64_mt_src >> 3); \
                            if (__a64_mt_tag == ARM64_SIM_TAG_STACK || __a64_mt_tag == ARM64_SIM_TAG_RETURN) \
                                ARM64_SIM_L_STACK_PAYLOAD_STORE(__a64_mt_at >> 3, ARM64_SIM_L_STACK_PAYLOAD_LOAD(__a64_mt_src >> 3)); \
                            if (ARM64_SIM_L_STACK_POINTER_TAG(__a64_mt_tag) || __a64_mt_tag == ARM64_SIM_STACK_SAVED_SCALAR32) { \
                                __u64 __a64_mt_pointer; \
                                ARM64_SIM_L_STACK_POINTER_READ_INTO(__a64_mt_pointer, __a64_mt_src >> 3); \
                                ARM64_SIM_L_STACK_POINTER_SAVE(__a64_mt_at >> 3, __a64_mt_pointer); \
                            } \
                        } \
                    } \
                    ARM64_SIM_L_TAG_SET(__a64_mt_at >> 3, (__a64_mt_tag)); \
                } \
                __u64 __a64_mt_step = 8U - (__a64_mt_at & 7U); \
                if (__a64_mt_len - __a64_mt_i <= __a64_mt_step) \
                    break; \
                __a64_mt_i += __a64_mt_step; \
            } \
        } else { ARM64_SIM_L_SCALAR_STACK_ALIAS_WRITE(); } \
    } while (0)
void new(int dst,int dt,int src,int st,int len,int copy){NEW(dst,dt,src,st,len,copy);}

int main(void){unsigned long cases=0;
for(int seed=0;seed<4;seed++)for(sp=0;sp<=16;sp+=16)
for(int dst=0;dst<32;dst++)for(int src=0;src<16;src++)
for(int len=0;len<=32;len++)for(int dt=0;dt<3;dt++)for(int st=0;st<3;st++)for(int copy=0;copy<2;copy++){
 memset(&state,0,sizeof(state));for(int i=0;i<128;i++){state.tag[i]=(i+seed)%6;state.payload[i]=100+i;state.pointer[i]=300+i;}
 struct state initial=state;old(dst,dt,src,st,len,copy);struct state expected=state;state=initial;new(dst,dt,src,st,len,copy);
 if(memcmp(&state,&expected,sizeof(state))){fprintf(stderr,"mismatch dst=%d src=%d len=%d dt=%d st=%d copy=%d sp=%d seed=%d\n",dst,src,len,dt,st,copy,sp,seed);return 1;}cases++;
}printf("{\"equivalent_transfer_cases\":%lu}\n",cases);return 0;}
