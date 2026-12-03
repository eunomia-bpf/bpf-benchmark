unsigned long test(unsigned long *p, unsigned long *tag) {
 *tag=11;
 asm volatile("" : "+r"(p));
 unsigned long x;
 asm volatile("%0 = *(u64 *)(%1 + 0)" : "=r"(x) : "r"(p), "m"(*p));
 return *tag+x;
}
unsigned long pure(unsigned long *p, unsigned long *tag) {
 *tag=11;
 asm("" : "+r"(p));
 unsigned long x;
 asm volatile("%0 = *(u64 *)(%1 + 0)" : "=r"(x) : "r"(p), "m"(*p));
 return *tag+x;
}
unsigned long snapshot(unsigned long *p, unsigned long *tag) {
 *tag=11;
 unsigned long saved=*tag;
 asm volatile("" : "+r"(p));
 unsigned long x;
 asm volatile("%0 = *(u64 *)(%1 + 0)" : "=r"(x) : "r"(p), "m"(*p));
 *tag=saved;
 return *tag+x;
}
unsigned long private_tag(unsigned long *p) {
 unsigned long tag[2] = {0};
 tag[0]=11;
 asm volatile("" : "+r"(p));
 unsigned long x;
 asm volatile("%0 = *(u64 *)(%1 + 0)" : "=r"(x) : "r"(p), "m"(*p));
 return tag[0]+x;
}
