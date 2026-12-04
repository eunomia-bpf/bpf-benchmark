#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8;
#undef __always_inline
#define __always_inline __attribute__((always_inline)) inline
#define bpf_for(i,a,b) for(i=(a);i<(int)(b);++i)
struct arm64_sim_bpf_byte_span { __u8 byte[4095]; };
struct x86_sim_bpf_byte_span { __u8 byte[4095]; };
static unsigned long origin; static int fault_start,forced_failure,choice_at,choice_pos;
#define ARM64_SIM_L_UNSPECIFIED() (choice_pos++==choice_at)
static int bpf_probe_read_kernel(void *d,unsigned n,const void *s) {
 unsigned long off=(unsigned long)s-origin;
 if((fault_start>=0 && off+n>(unsigned)fault_start) || (forced_failure && n>1)) {memset(d,0,n);return -1;}
 memcpy(d,s,n);return 0;
}
static __u64 reference(unsigned char *d,unsigned char *s,unsigned n,int arm) {
 unsigned i=0;unsigned char v=0;
 for(;i<n;) {if(arm && (int)i==choice_at)v=0;else bpf_probe_read_kernel(&v,1,s+i);d[i++]=v;if(!v)break;}
 return ((__u64)i<<8)|v;
}
static __always_inline __u64 arm64_sim_bpf_copy_scalar8(
    struct arm64_sim_bpf_byte_span *dest,
    __u64 source, __u64 bound)
{
    __u32 limit = (__u32)bound & 4095U;
    __u32 index = 0;
    __u8 value = 0;
    int next;
    bpf_for(next, 0, limit) {
        index = (__u32)next;
        __u64 address = source + index;
        if (address < 4096ULL || ARM64_SIM_L_UNSPECIFIED())
            value = 0;
        else
            bpf_probe_read_kernel(&value, sizeof(value), (const void *)(long)address);
        dest->byte[index++] = value;
        if (!value) break;
    }
    return ((__u64)index << 8) | value;
}

#define __bpf__ 1
#define ARM64_SIM_L_DEFAULT_READ_FAULT 1
#define ARM64_X8 8
#define ARM64_X9 9
#define ARM64_X10 10
#define ARM64_X22 22
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_TAG_MAP_VALUE 3
#define ARM64_WIDTH_32 32
#define ARM64_WIDTH_64 64
#define ARM64_OP_TST_IMM 0
#define ARM64_REG_NONE 0
#define ARM64_MOD_NONE 0
#define ARM64_AUX_ALU(A,B,C) 0
#define ARM64_SIM_L_REG_TAG(R) ((R)==22 ? 3 : 0)
#define ARM64_SIM_L_READ_REG_PTR(R) ((void *)(uintptr_t)regs[R])
#define ARM64_SIM_L_READ_REG_RAW(R) (regs[R])
#define ARM64_SIM_L_WRITE_REG_WIDTH(R,V,W) (regs[R]=(W)==32 ? (__u32)(V) : (V))
#define ARM64_SIM_RUN_KNOWN_OP3(...) (flags=(regs[10]&255) ? 0 : 4)
#define ARM64_SIM_L_SET_SUB_FLAGS(A,B,W) (flags=(A)==(B) ? 6 : (A)<(B) ? 8 : 2)
static unsigned long long regs[31];static unsigned flags;
static int represented(void *destination,void *source) {
 regs[8]=(unsigned long long)source;regs[22]=(unsigned long long)destination;regs[9]=0;
#if defined(ARM64_SIM_L_DEFAULT_READ_FAULT) && (defined(__bpf__) || defined(__BPF__))
    {
        if (ARM64_SIM_L_REG_TAG(ARM64_X8) == ARM64_SIM_TAG_SCALAR &&
            ARM64_SIM_L_REG_TAG(ARM64_X22) == ARM64_SIM_TAG_MAP_VALUE) {
            __u64 __a64_copy_result = arm64_sim_bpf_copy_scalar8(
                ARM64_SIM_L_READ_REG_PTR(ARM64_X22), ARM64_SIM_L_READ_REG_RAW(ARM64_X8), 4095ULL);
            __u64 __a64_copy_count = __a64_copy_result >> 8;
            __u64 __a64_copy_byte = __a64_copy_result & 255ULL;
            ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X9, __a64_copy_count, ARM64_WIDTH_64);
            ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X10, __a64_copy_byte, ARM64_WIDTH_32);
            if (!__a64_copy_byte) {
                ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_TST_IMM, ARM64_X10, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_WIDTH_32, ARM64_AUX_ALU(0, ARM64_MOD_NONE, 0), 255ULL);
                goto arm64_l_120;
            }
            ARM64_SIM_L_SET_SUB_FLAGS(__a64_copy_count, 4095ULL, ARM64_WIDTH_64);
            goto arm64_l_124;
        }
    }
#endif
 return -1;
arm64_l_120:return 0;
arm64_l_124:return 1;
}

int main(void) {
 unsigned cases=0;
 for(unsigned overlap=0;overlap<2;overlap++)for(int fault=-1;fault<=4095;fault+=17)
 for(int zero=-1;zero<=4095;zero+=17)for(int choice=-1;choice<2;choice++) {
  unsigned char a[9000],b[9000];unsigned src=4096,dst=overlap?src+1:0;
  memset(a,65,sizeof(a));if(zero>=0)a[src+zero]=0;memcpy(b,a,sizeof(a));
  fault_start=fault;forced_failure=0;choice_at=choice;choice_pos=0;origin=(unsigned long)(a+src);
  __u64 want=reference(a+dst,a+src,4095,1);
  choice_pos=0;origin=(unsigned long)(b+src);
  int exit=represented(b+dst,b+src);
  unsigned count=want>>8,last=want&255;
  if(memcmp(a,b,sizeof(a)) || regs[9]!=count || regs[10]!=last || exit!=(last!=0) || flags!=(last?6:4))return 1;
  cases++;
 }
 printf("%u emitted-loop semantic cases passed: bytes, overlap, suffix, count, last byte, both exits and NZCV flags\n",cases);
 return 0;
}
