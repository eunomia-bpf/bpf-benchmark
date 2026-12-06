#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <inttypes.h>
struct state { uint64_t offset; uint32_t name; uint32_t pad; uint64_t cursor; uint32_t remaining; uint32_t consumed; unsigned char borrow, above; uint64_t base; };
_Static_assert(__builtin_offsetof(struct state, borrow)==32, "layout");
__attribute__((noinline)) static void main_fragment(struct state *s) {
 __asm__ volatile (
 "movq 0(%%rbx), %%r15\n\t"
 "movl 8(%%rbx), %%ebp\n\t"
 "movl %%r15d, %%r13d\n\t"
 "movq 40(%%rbx), %%r12\n\t"
 "add %%r12, %%r15\n\t"
 /* P0xf38..0xf63, with field store observed in the result struct. */
 "xor %%esi, %%esi\n\t"
 "mov %%ebp, %%ecx\n\t"
 "mov %%r13d, %%eax\n\t"
 "sub %%r13d, %%ecx\n\t"
 "mov $0, %%edi\n\t"
 "cmovb %%edi, %%ecx\n\t"
 "setb %%dil\n\t"
 "ja 1f\n\t"
 "mov %%ebp, %%eax\n\t"
 "1: sub %%r12, %%r15\n\t"
 "mov %%dil, %%sil\n\t"
 "add %%eax, %%esi\n\t"
 "mov %%r13d, %%edi\n\t"
 "sub %%esi, %%edi\n\t"
 "mov %%edi, 24(%%rbx)\n\t"
 "sub %%rsi, %%r15\n\t"
 "setb 32(%%rbx)\n\t"
 "cmp $0xfff, %%r15\n\t"
 "seta 33(%%rbx)\n\t"
 "mov %%r15, 16(%%rbx)\n\t"
 "mov %%esi, 28(%%rbx)\n\t"
 : : "b"(s) : "rax","rcx","rsi","rdi","r12","r13","r15","rbp","cc","memory");
}
__attribute__((noinline)) static void callback_fragment(struct state *s) {
 __asm__ volatile (
 "movq 0(%%rbx), %%r8\n\t"
 "movl 8(%%rbx), %%r15d\n\t"
 "movq 40(%%rbx), %%rdi\n\t"
 "add %%rdi, %%r8\n\t"
 /* P0x4b46..0x4b86; closure load/store observed in the result struct. */
 "sub %%rdi, %%r8\n\t"
 "movl 0(%%rbx), %%ebp\n\t"
 "xor %%eax, %%eax\n\t"
 "xor %%r9d, %%r9d\n\t"
 "mov %%r15d, %%esi\n\t"
 "mov %%ebp, %%ecx\n\t"
 "sub %%ebp, %%esi\n\t"
 "cmovb %%eax, %%esi\n\t"
 "setb %%al\n\t"
 "ja 1f\n\t"
 "mov %%r15d, %%ecx\n\t"
 "1: mov %%al, %%r9b\n\t"
 "add %%ecx, %%r9d\n\t"
 "mov %%ebp, %%eax\n\t"
 "sub %%r9d, %%eax\n\t"
 "mov %%eax, 24(%%rbx)\n\t"
 "mov $1, %%eax\n\t"
 "sub %%r9, %%r8\n\t"
 "setb 32(%%rbx)\n\t"
 "cmp $0xfff, %%r8\n\t"
 "seta 33(%%rbx)\n\t"
 "mov %%r8, 16(%%rbx)\n\t"
 "mov %%r9d, 28(%%rbx)\n\t"
 : : "b"(s) : "rax","rcx","rsi","rdi","r8","r9","r15","rbp","cc","memory");
}
static uint64_t cases;
static void check(uint32_t remaining,uint32_t name,uint64_t base) {
 struct state a={.offset=remaining,.name=name,.base=base},b=a;
 main_fragment(&a);callback_fragment(&b);
 uint32_t consumed=(name<remaining?name:remaining)+(name<remaining);
 uint32_t after=remaining-consumed;
 if(a.cursor!=after || b.cursor!=after || a.remaining!=after || b.remaining!=after || a.consumed!=consumed || b.consumed!=consumed || a.borrow || b.borrow || a.above || b.above) {
  fprintf(stderr,"fragment mismatch L=%u name=%u\n",remaining,name);exit(1);
 }
 ++cases;
}
int main(void) {
 for(uint32_t remaining=0;remaining<=4096;++remaining) {
  for(uint32_t name=0;name<remaining;++name)check(remaining,name,0);
  check(remaining,remaining,0);check(remaining,remaining+1,0);check(remaining,UINT32_MAX,0);
  for(unsigned j=0;j<2;++j) {
   uint64_t base=j?UINT64_MAX-2048:UINT64_C(0xffff888012345000);
   check(remaining,0,base);check(remaining,remaining,base);check(remaining,UINT32_MAX,base);
  }
 }
 /* A low-32 relation alone does not bound the pointer displacement. */
 struct state outside={.offset=UINT64_C(0x100000000)+4086,.name=0};main_fragment(&outside);
 if(!outside.above || outside.cursor==outside.remaining)return 2;
 printf("{\"native_fragment_cases\":%"PRIu64",\"fragments_per_case\":2,\"range_counterexamples\":1}\n",cases);
 return 0;
}
