#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint8_t __u8;
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_TAG_STACK 1
#define ARM64_SIM_TAG_RETURN 2
#define ARM64_SIM_STACK_SAVED_SCALAR32 3
struct state { __u8 tags[256]; __u64 payload[256],pointer[256],events[256]; unsigned n; } s;
#define ARM64_SIM_L_STACK_INDEX(x) ((__u64)(x))
#define ARM64_SIM_L_STACK_SP() 0
#define ARM64_SIM_L_TAG_GET_INTO(v,x) ((v)=s.tags[(x)])
#define ARM64_SIM_L_STACK_PAYLOAD_STORE(x,v) (s.payload[(x)]=(v))
#define ARM64_SIM_L_STACK_PAYLOAD_LOAD(x) (s.payload[(x)])
#define ARM64_SIM_L_STACK_POINTER_TAG(x) ((x)==4)
#define ARM64_SIM_L_STACK_POINTER_READ_INTO(v,x) ((v)=s.pointer[(x)])
#define ARM64_SIM_L_STACK_POINTER_SAVE(x,v) (s.pointer[(x)]=(v))
#define ARM64_SIM_L_TAG_SET(x,v) (s.events[s.n++]=(x),s.tags[(x)]=(v))
#define ARM64_SIM_L_SCALAR_STACK_ALIAS_WRITE() (s.n=0)
#define OLD(DST, DTAG, SRC, STAG, LEN, COPY) \
    do { \
        if ((DTAG) == ARM64_SIM_TAG_STACK) { \
            __u64 __a64_mt_dst = ARM64_SIM_L_STACK_INDEX(DST); \
            __u64 __a64_mt_len = (LEN); \
            for (__u64 __a64_mt_i = 0; __a64_mt_i < __a64_mt_len; __a64_mt_i++) { \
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
            } \
        } else { ARM64_SIM_L_SCALAR_STACK_ALIAS_WRITE(); } \
    } while (0)
#define NEW(DST, DTAG, SRC, STAG, LEN, COPY) \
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

int main(void) {
 unsigned cases=0;
 for(unsigned d=0;d<8;d++) for(unsigned z=0;z<16;z++)
 for(unsigned n=0;n<=128;n++) for(unsigned dt=0;dt<2;dt++)
 for(unsigned st=0;st<2;st++) for(unsigned copy=0;copy<2;copy++) {
  struct state init={0},before;
  for(unsigned i=0;i<256;i++){init.tags[i]=i%5;init.payload[i]=i*17;init.pointer[i]=i*31;}
  unsigned src=(z<8?64:256)+(z%8),dst=64+d;
  s=init; OLD(dst,dt,src,st,n,copy); before=s;
  s=init; NEW(dst,dt,src,st,n,copy);
  if(memcmp(&s,&before,sizeof(s))) {printf("mismatch %u %u %u %u %u %u\n",d,z,n,dt,st,copy);return 1;}
  cases++;
 }
 printf("shadow-tag complete-state and event-order equivalence: %u cases passed\n",cases);
 return 0;
}
