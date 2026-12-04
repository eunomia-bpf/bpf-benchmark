
#include <stdint.h>
#include <string.h>
#include <stdio.h>
#define __u8 uint8_t
#define __u32 uint32_t
#define __u64 uint64_t
#define __always_inline inline __attribute__((always_inline))
#define bpf_for(i,a,b) for((i)=(a);(i)<(b);++(i))
static unsigned fault, pos;
#define ARM64_SIM_L_UNSPECIFIED() (pos++==fault)
#define bpf_probe_read_kernel(dst,size,src) memcpy(dst,src,size)
struct arm64_sim_bpf_byte_span { __u8 byte[4095]; };
static __always_inline __u64 arm64_sim_bpf_copy_scalar8(
    struct arm64_sim_bpf_byte_span *dest __attribute__((btf_decl_tag("arg:nonnull"))),
    __u64 source, __u64 bound, int scalar_address)
{
    __u32 limit = (__u32)bound & 4095U;
    __u32 index = 0;
    __u8 value = 0;
    int next;
    bpf_for(next, 0, limit) {
        index = (__u32)next;
        __u64 address = source + index;
        if ((scalar_address && address < 4096ULL) || ARM64_SIM_L_UNSPECIFIED())
            value = 0;
        else
            bpf_probe_read_kernel(&value, sizeof(value), (const void *)(long)address);
        dest->byte[index++] = value;
        if (!value) break;
    }
    return ((__u64)index << 8) | value;
}

static __u64 r[11]; static int flags, source_tag;
#define ARM64_SIM_TAG_ABI 2
#define ARM64_SIM_ABI_KIND_RAW 0
#define __a64_sim_abi_kind 0
#define R0 0
#define R2 2
#define R8 8
#define R9 9
#define R10 10
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_TAG_MAP_VALUE 1
#define ARM64_SIM_L_REG_TAG(reg) ((reg)==R2 ? source_tag:1)
#define ARM64_SIM_L_READ_REG_PTR(reg) ((void *)(uintptr_t)r[reg])
#define ARM64_SIM_L_READ_REG_RAW(reg) r[reg]
#define ARM64_SIM_L_WRITE_REG_WIDTH(reg,val,width) (r[reg]=(val))
#define ARM64_WIDTH_64 64
#define ARM64_WIDTH_32 32
#define ARM64_SIM_RUN_KNOWN_OP3(...) (flags=1)
#define ARM64_SIM_L_SET_SUB_FLAGS(...) (flags=2)
static int candidate(void) {
    if ((ARM64_SIM_L_REG_TAG(R2) == ARM64_SIM_TAG_SCALAR ||
         (ARM64_SIM_L_REG_TAG(R2) == ARM64_SIM_TAG_ABI && __a64_sim_abi_kind == ARM64_SIM_ABI_KIND_RAW)) &&
        ARM64_SIM_L_REG_TAG(R8) == ARM64_SIM_TAG_MAP_VALUE) {
        __u64 __a64_copy_result = arm64_sim_bpf_copy_scalar8(
            ARM64_SIM_L_READ_REG_PTR(R8), ARM64_SIM_L_READ_REG_RAW(R2), 4095ULL,
            ARM64_SIM_L_REG_TAG(R2) == ARM64_SIM_TAG_SCALAR);
        __u64 __a64_copy_count = __a64_copy_result >> 8;
        __u64 __a64_copy_byte = __a64_copy_result & 255ULL;
        ARM64_SIM_L_WRITE_REG_WIDTH(R9, __a64_copy_count, ARM64_WIDTH_64);
        ARM64_SIM_L_WRITE_REG_WIDTH(R0, __a64_copy_count, ARM64_WIDTH_64);
        ARM64_SIM_L_WRITE_REG_WIDTH(R10, __a64_copy_byte, ARM64_WIDTH_32);
        if (!__a64_copy_byte) {
            ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_TST_IMM, R10, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_WIDTH_32, ARM64_AUX_ALU(0, ARM64_MOD_NONE, 0), 255ULL);
            goto L36;
        }
        ARM64_SIM_L_SET_SUB_FLAGS(__a64_copy_count, 4095ULL, ARM64_WIDTH_64);
        goto L1000;
    }
return -1;
L36: return 1;
L1000: return 2;
}
int main(void) {
 static unsigned char src[4095], dst[4100]; unsigned cases=0;
 fault=0;pos=0; arm64_sim_bpf_copy_scalar8((void *)dst,0,1,1); if(pos!=0||dst[0]) return 3;
 fault=0;pos=0; arm64_sim_bpf_copy_scalar8((void *)dst,0,1,0); if(pos!=1||dst[0]) return 4;

 for(source_tag=0;source_tag<=2;source_tag+=2) for (unsigned zero=0;zero<=4095;++zero) for(unsigned mode=0;mode<3;++mode) {
  memset(src,123,sizeof(src)); if(zero<4095)src[zero]=0;
  fault=mode==0?5000:mode==1?zero:zero/2;pos=0;
  memset(dst,77,sizeof(dst));r[R2]=(uintptr_t)src;r[R8]=(uintptr_t)dst;
  r[R0]=r[R9]=r[R10]=999; flags=0; int exit=candidate();
  unsigned count=0;unsigned char byte=0;
  while(count<4095) {byte=count==fault?0:src[count];++count;if(!byte)break;}
  if(r[R9]!=count||r[R0]!=count||r[R10]!=byte||exit!=(byte?2:1)||flags!=(byte?2:1))return 1;
  for(unsigned j=0;j<4100;++j)if(dst[j]!=(j<count?(j==fault?0:src[j]):77))return 2;
  ++cases;
 }
 printf("copy differential: %u cases passed; count, byte, exit, flag path, destination extent checked\n",cases);
}
