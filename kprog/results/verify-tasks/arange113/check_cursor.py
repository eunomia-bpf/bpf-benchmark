from pathlib import Path
import subprocess,json
R=Path('/workspaces/kprog-raw/arange113');S=Path('/var/tmp/kprog-tmp/arange113')
source=r"""#include <stdint.h>
#include <assert.h>
#include <stdio.h>
int main(void) {
 unsigned long cases=0,stores=0; unsigned edges=0;
 for(uint32_t r=0;r<=4096;r++) for(uint32_t n=0;n<=r;n++) {
  uint32_t remaining=n&7U, i=n&0xf8U, native_i=i;
  if(!remaining) {cases++; continue;}
  uint64_t origin=r-n,cursor=(origin+i)&4095ULL;
  assert(cursor==origin+i);assert(cursor<=4096-remaining);
  for(unsigned width=4;width;width>>=1) if(remaining>=width) {
   uint64_t native_address=origin+native_i;
   assert(cursor==native_address);assert(cursor+width<=4096);
   if(cursor==0 || cursor+width==4096) edges++;
   stores++;
   if(width==4) native_i|=4U;
   else if(width==2) native_i+=2U;
   if(width!=1) {i+=width;cursor+=width;}
   assert(i==native_i);remaining-=width;
  }
  assert(remaining==0);cases++;
 }
 printf("%lu endpoint pairs, %lu ordered store addresses, %u boundary stores\n",cases,stores,edges);
} """
(S/'cursor-equivalence.c').write_text(source)
subprocess.run(['clang-18','-O2',str(S/'cursor-equivalence.c'),'-o',str(S/'cursor-equivalence')],stdin=subprocess.DEVNULL,capture_output=True,check=True)
p=subprocess.run([str(S/'cursor-equivalence')],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True)
(R/'cursor-equivalence.json').write_text(json.dumps(dict(passed=True,stdout=p.stdout,domain='0 <= N <= R <= 4096; W10=N&0xf8; tail=N&7',checks=['ordered store addresses and widths','destination interval','ORR #4 / ADD #2 W10 equivalence','unchanged final-byte W10','empty tail'],effects='existing load and store macros retained in order; helper, source fault, register and tag effects remain in those macros'),indent=2)+'\n')
print(p.stdout.strip())
