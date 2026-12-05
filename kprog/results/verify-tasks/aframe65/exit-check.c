#include <stdint.h>
#include <assert.h>
#include <stdio.h>
typedef uint64_t __u64;
#define ARM64_X9 9
#define ARM64_X10 10
#define ARM64_X11 11
#define ARM64_X12 12
#define ARM64_WIDTH_64 64
#define ARM64_WIDTH_32 32
#define ARM64_WIDTH_8 8
#define ARM64_SIM_L_READ_REG(i) r[i]
#define ARM64_SIM_L_WRITE_REG_WIDTH(i,v,w) (r[i]=(v))
#define ARM64_SIM_L_SET_LOGIC_FLAGS(v,w) (flags=4,assert((v)==0 && (w)==32))
#define ARM64_SIM_L_SET_SUB_FLAGS(a,b,w) (flags=6,assert((a)==(b) && (w)==64))
static void check(unsigned n,unsigned count,unsigned byte){
__u64 r[13]={0}; r[9]=n;r[10]=0;r[11]=91;r[12]=173;
__u64 __a64_copy_result=byte?byte:(__u64)count<<8;int flags=-1,target=-1;
            __a64_copy_result = (__a64_copy_result & 255ULL) ?
                (ARM64_SIM_L_READ_REG(ARM64_X9) << 8) | (__a64_copy_result & 255ULL) :
                (__a64_copy_result & (4095ULL << 8));
            ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X10, __a64_copy_result >> 8, ARM64_WIDTH_64);
            if (__a64_copy_result) {
                ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X11, __a64_copy_result >> 8, ARM64_WIDTH_64);
                ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X12, __a64_copy_result & 255ULL, ARM64_WIDTH_8);
            }
            if (!(__a64_copy_result & 255ULL) && __a64_copy_result) {
                ARM64_SIM_L_SET_LOGIC_FLAGS(0, ARM64_WIDTH_32);
                goto arm64_l_31ac;
            }
            ARM64_SIM_L_SET_SUB_FLAGS(ARM64_SIM_L_READ_REG(ARM64_X9), ARM64_SIM_L_READ_REG(ARM64_X9), ARM64_WIDTH_64);
            goto arm64_l_3350;
arm64_l_3350: target=0;goto done;
arm64_l_31ac: target=1;
done:
assert(r[9]==n && r[10]==count);
assert(r[11]==(count?count:91) && r[12]==(count?byte:173));
assert(flags==(byte || !count ? 6:4)); assert(target==(byte || !count?0:1));
}
int main(void){unsigned long cases=0;for(unsigned n=0;n<=4095;n++){
if(!n){check(n,0,0);cases++;continue;}
for(unsigned c=1;c<=n;c++){check(n,c,0);cases++;}
for(unsigned b=1;b<=255;b++){check(n,n,b);cases++;}
}check(0xffffffffU,0xffffffffU,255);cases++;check(0x1000,0x1000,1);cases++;printf("%lu ",cases);puts("native exit states matched emitted updates");}
