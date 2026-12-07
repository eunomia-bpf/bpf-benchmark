#include <stdint.h>
#include <stdio.h>
#include <inttypes.h>
static uint32_t remainder(uint32_t n,uint32_t r) {
 uint32_t ecx,eax,edi,esi=0;
 __asm__ volatile("movl %[n],%[ecx]\n\tmovl %[r],%[eax]\n\tsubl %[r],%[ecx]\n\tmovl $0,%[edi]\n\tcmovb %[edi],%[ecx]\n\tsetb %b[edi]\n\tja 1f\n\tmovl %[n],%[eax]\n1:\tmovb %b[edi],%b[esi]\n\taddl %[eax],%[esi]\n\tmovl %[r],%[edi]\n\tsubl %[esi],%[edi]"
 :[ecx] "=&r"(ecx),[eax] "=&r"(eax),[edi] "=&r"(edi),[esi] "+&r"(esi)
 :[n] "r"(n),[r] "r"(r):"cc");
 return edi;
}
static void cap(uint32_t used,uint32_t *skip,uint32_t *kept) {
 uint32_t z,s,k;
 __asm__ volatile("xorl %[z],%[z]\n\tmovl %[u],%[s]\n\tsubl $127,%[s]\n\tmovl $127,%[k]\n\tcmovb %[u],%[k]\n\tcmovb %[z],%[s]"
 :[z] "=&r"(z),[s] "=&r"(s),[k] "=&r"(k):[u] "r"(used):"cc");
 *skip=s;*kept=k;
}
int main(void) {
 uint32_t values[]={0,1,2,126,127,128,255,256,4095,4096,4097,0x7fffffffU,0x80000000U,0xfffffffeU,0xffffffffU};
 unsigned checks=0;
 for(unsigned i=0;i<sizeof(values)/sizeof(*values);i++) {
  uint32_t u=values[i],s,k;cap(u,&s,&k);
  if(s!=(u<127?0:u-127)||k!=(u<127?u:127)||(uint64_t)u-k!=s)return 1;
  checks++;
  for(unsigned j=0;j<sizeof(values)/sizeof(*values);j++) {
   uint32_t n=values[j],r=values[i],actual=remainder(n,r),want=n<r?r-n-1:0;
   if(actual!=want||actual>r)return 2;
   checks++;
  }
 }
 printf("native arithmetic cases: %u passed\n",checks);
 puts("remaining = n < r ? r - n - 1 : 0; remaining <= r for all uint32 inputs");
 puts("skip = used < 127 ? 0 : used - 127; kept = min(used,127)");
 puts("advance = uint64(used) - kept = skip; 0 <= advance <= 3969 if used <= 4096");
 puts("used=0xffffffff is a local-cap input: skip=0xffffff80; its earlier exclusion is needed");
 return 0;
}
