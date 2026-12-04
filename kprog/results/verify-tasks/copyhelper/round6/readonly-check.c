#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <assert.h>
typedef uint64_t __u64;typedef uint32_t __u32;typedef uint8_t __u8;
#define ARM64_SIM_TAG_RODATA_ADDR 8
#define ARM64_SIM_TAG_MAP_VALUE 3
static const unsigned char src[]="abcdefgh";
static volatile unsigned mask,choice,tag;
static unsigned calls,reads;
#define ARM64_SIM_L_UNSPECIFIED() ((mask >> choice++)&1U)
#define ARM64_SIM_L_READ_REG_PTR(R) ((R)==0?(void*)src:(void*)dest)
#define ARM64_SIM_L_REG_TAG(R) ((R)==0?tag:ARM64_SIM_TAG_MAP_VALUE)
static int bpf_probe_read_kernel(void *d,unsigned n,const void *s) {
 assert(s==src);assert(n<=sizeof(src));memcpy(d,s,n);calls++;return 0;
}
static __u64 ref(unsigned char *dest,unsigned n) {
 unsigned i=0;unsigned char v=0;
 while(i<n) {v=ARM64_SIM_L_UNSPECIFIED()?0:src[i];dest[i++]=v;if(!v)break;}
 return ((__u64)i<<8)|v;
}
static const __u32 src_copy_length[] = {9,8,7,6,5,4,3,2,1};
#undef ARM64_SIM_L_READONLY_COPY_LENGTH_INTO
#define ARM64_SIM_L_READONLY_COPY_LENGTH_INTO(OUTPUT, PTR) \
    do { (OUTPUT) = 0; \
        if (__builtin_constant_p(((__u64)(long)(PTR) - (__u64)(long)src)) && ((__u64)(long)(PTR) - (__u64)(long)src) < 9ULL) \
            (OUTPUT) = src_copy_length[((__u64)(long)(PTR) - (__u64)(long)src)]; \
    } while (0)
#define ARM64_SIM_L_COPY_READONLY8_INTO(HANDLED, RESULT, LIMIT, SOURCE, DEST) \
    do { \
        const __u8 *__a64_ro_src = ARM64_SIM_L_READ_REG_PTR(SOURCE); \
        __u32 __a64_ro_size; \
        ARM64_SIM_L_READONLY_COPY_LENGTH_INTO(__a64_ro_size, __a64_ro_src); \
        if (ARM64_SIM_L_REG_TAG(SOURCE) == ARM64_SIM_TAG_RODATA_ADDR && \
            ARM64_SIM_L_REG_TAG(DEST) == ARM64_SIM_TAG_MAP_VALUE && \
            __a64_ro_size) { \
            __u64 __a64_ro_limit = (LIMIT); \
            __u32 __a64_ro_count = 0; __u8 __a64_ro_byte = 0; \
            _Pragma("unroll") \
            for (__u32 __a64_ro_i = 0; __a64_ro_i < __a64_ro_size; ++__a64_ro_i) { \
                if (__a64_ro_i >= __a64_ro_limit) break; \
                __a64_ro_byte = ARM64_SIM_L_UNSPECIFIED() ? 0 : __a64_ro_src[__a64_ro_i]; \
                ++__a64_ro_count; \
                if (!__a64_ro_byte) break; \
            } \
            __u8 *__a64_ro_dst = ARM64_SIM_L_READ_REG_PTR(DEST); \
            __u32 __a64_ro_prefix = __a64_ro_count - (__a64_ro_count && !__a64_ro_byte); \
            if (__a64_ro_prefix) \
                bpf_probe_read_kernel(__a64_ro_dst, __a64_ro_prefix, __a64_ro_src); \
            if (__a64_ro_count && !__a64_ro_byte) __a64_ro_dst[__a64_ro_prefix] = 0; \
            (RESULT) = ((__u64)__a64_ro_count << 8) | __a64_ro_byte; \
            (HANDLED) = 1; \
        } \
    } while (0)

int main(void) {
 unsigned cases=0;
 for(unsigned bound=0;bound<12;bound++)for(unsigned faults=0;faults<512;faults++) {
  unsigned char a[32],b[32];memset(a,85,sizeof(a));memset(b,85,sizeof(b));unsigned char *dest=b;
  mask=faults;choice=0;tag=ARM64_SIM_TAG_RODATA_ADDR;
  __u64 want=ref(a,bound);unsigned choices=choice;
  choice=0;calls=0;int handled=0;__u64 got=0;
  ARM64_SIM_L_COPY_READONLY8_INTO(handled,got,bound,0,1);
  if(!handled || want!=got || memcmp(a,b,sizeof(a)) || choice!=choices || calls>1) {
   printf("mismatch bound=%u mask=%u handled=%d want=%llu got=%llu choices=%u/%u calls=%u\n",bound,faults,handled,(unsigned long long)want,(unsigned long long)got,choices,choice,calls);return 1;
  }
  cases++;
 }
 printf("%u readonly-prefix cases passed: independent faults, zero/count exits, count, last byte, suffix, at most one bulk read\n",cases);
 return 0;
}
