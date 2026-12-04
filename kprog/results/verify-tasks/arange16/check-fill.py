from pathlib import Path
s=Path('kprog/verifier_range_shaping.h').read_text();macro=s[s.index('#define ARM64_SIM_L_GROUPED_MEMSET()'):s.rindex('\n#endif')]
prefix=r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef uint8_t __u8; typedef uint64_t __u64; typedef int64_t __s64;
static unsigned char actual[4112], expected[4112];
static uint64_t length, byte; static unsigned offset, transfer, clobber;
#define ARM64_X0 0
#define ARM64_X1 1
#define ARM64_X2 2
#define ARM64_REG_NONE 0
#define ARM64_AUX_MEM(...) 0
#define ARM64_WIDTH_64 8
#define ARM64_WIDTH_8 1
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_L_READ_REG(r) ((r)==1 ? byte : length)
#define ARM64_SIM_L_READ_REG_PTR(r) (actual+offset)
#define ARM64_SIM_L_REG_TAG(r) 6
#define ARM64_SIM_L_MEM_WRITE(r,i,a,b,pos,w,v,t) do { uint64_t value=(v); if ((pos)>length || (w)>length-(pos)) abort(); memcpy(actual+offset+(pos), &value, (w)); } while(0)
#define ARM64_SIM_L_MEMORY_TAG_TRANSFER(dst,tag,src,st,n,x) do { if ((n)!=length) abort(); ++transfer; } while(0)
#define ARM64_SIM_L_HELPER_CLOBBERS() (++clobber)
'''
suffix=r'''
int main(void) {
 unsigned long cases=0;
 for (offset=0;offset<8;++offset) for(byte=0;byte<256;++byte) for(length=0;length<=4096;++length) {
  memset(actual,0xa5,sizeof(actual)); memcpy(expected,actual,sizeof(actual)); memset(expected+offset,byte,length);
  transfer=clobber=0; ARM64_SIM_L_GROUPED_MEMSET();
  if(memcmp(actual,expected,sizeof(actual)) || transfer!=1 || clobber!=1) return 1;
  ++cases;
 }
 printf("fill equivalence: %lu cases, lengths 0..4096, offsets 0..7, bytes 0..255\n",cases);
}
'''
Path('/var/tmp/kprog-tmp/arange14/check-fill.c').write_text(prefix+macro+suffix)
