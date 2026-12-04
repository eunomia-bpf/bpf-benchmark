from pathlib import Path
import subprocess, sys
R=Path('/workspaces/kprog-raw/aframe46');W=Path(sys.argv[1]);s=(W/'kprog/verifier_range_shaping.h').read_text();a=s.index('#define ARM64_SIM_L_NONSTACK_BOUNDED_MEMSET');macro=s[a:s.index('#else',a)]
prefix=r'''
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
'''
suffix=r'''
int main(void) { unsigned cases=0;unsigned maxima[]={0,7,8,9,63,64,65,256,368,4095,4096}; unsigned bytes[]={0,1,127,255};
for(unsigned m=0;m<11;++m)for(offset=0;offset<8;++offset)for(unsigned b=0;b<4;++b)for(length=0;length<=maxima[m];++length){
byte=bytes[b];memset(actual,0xa5,sizeof(actual));memcpy(expected,actual,sizeof(actual));memset(expected+offset,byte,length);clobber=0;
ARM64_SIM_L_NONSTACK_BOUNDED_MEMSET(maxima[m]);if(memcmp(actual,expected,sizeof(actual))||clobber!=1)return 1;++cases;}
printf("bounded fill differential: %u cases passed, maxima 0/7/8/9/63/64/65/256/368/4095/4096, exact bytes and extent\n",cases);}
'''
(R/'fill19.c').write_text(prefix+macro+suffix)
subprocess.run(['clang-18','-O2',str(R/'fill19.c'),'-o','/var/tmp/kprog-tmp/aframe46/fill-check'],check=True,stdin=subprocess.DEVNULL)
subprocess.run(['/var/tmp/kprog-tmp/aframe46/fill-check'],check=True,stdin=subprocess.DEVNULL)
