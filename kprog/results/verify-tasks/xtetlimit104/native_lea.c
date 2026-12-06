#include <stdint.h>
#include <stdio.h>
#include <assert.h>
int main(void) {
uint64_t values[]={0,1,2,3,4,999,1000,UINT32_MAX,1ULL<<32,(1ULL<<63)-1,1ULL<<63,UINT64_MAX-3,UINT64_MAX};
unsigned cases=0;
for(unsigned i=0;i<sizeof(values)/sizeof(*values);i++) for(unsigned j=0;j<sizeof(values)/sizeof(*values);j++) {
uint64_t a=values[i],b=values[j],out,before,after;
__asm__ volatile("pushfq; popq %1; leaq 0(%3,%4,1),%0; pushfq; popq %2" : "=&r"(out), "=&r"(before), "=&r"(after) : "r"(a), "r"(b) : "memory");
assert(out == a + (b << 0) + (uint64_t)(int64_t)0); assert(before==after);cases++;
__asm__ volatile("pushfq; popq %1; leaq 12(%3,%4,1),%0; pushfq; popq %2" : "=&r"(out), "=&r"(before), "=&r"(after) : "r"(a), "r"(b) : "memory");
assert(out == a + (b << 0) + (uint64_t)(int64_t)12); assert(before==after);cases++;
__asm__ volatile("pushfq; popq %1; leaq -12(%3,%4,1),%0; pushfq; popq %2" : "=&r"(out), "=&r"(before), "=&r"(after) : "r"(a), "r"(b) : "memory");
assert(out == a + (b << 0) + (uint64_t)(int64_t)-12); assert(before==after);cases++;
__asm__ volatile("pushfq; popq %1; leaq 0(%3,%4,2),%0; pushfq; popq %2" : "=&r"(out), "=&r"(before), "=&r"(after) : "r"(a), "r"(b) : "memory");
assert(out == a + (b << 1) + (uint64_t)(int64_t)0); assert(before==after);cases++;
__asm__ volatile("pushfq; popq %1; leaq 12(%3,%4,2),%0; pushfq; popq %2" : "=&r"(out), "=&r"(before), "=&r"(after) : "r"(a), "r"(b) : "memory");
assert(out == a + (b << 1) + (uint64_t)(int64_t)12); assert(before==after);cases++;
__asm__ volatile("pushfq; popq %1; leaq -12(%3,%4,2),%0; pushfq; popq %2" : "=&r"(out), "=&r"(before), "=&r"(after) : "r"(a), "r"(b) : "memory");
assert(out == a + (b << 1) + (uint64_t)(int64_t)-12); assert(before==after);cases++;
__asm__ volatile("pushfq; popq %1; leaq 0(%3,%4,4),%0; pushfq; popq %2" : "=&r"(out), "=&r"(before), "=&r"(after) : "r"(a), "r"(b) : "memory");
assert(out == a + (b << 2) + (uint64_t)(int64_t)0); assert(before==after);cases++;
__asm__ volatile("pushfq; popq %1; leaq 12(%3,%4,4),%0; pushfq; popq %2" : "=&r"(out), "=&r"(before), "=&r"(after) : "r"(a), "r"(b) : "memory");
assert(out == a + (b << 2) + (uint64_t)(int64_t)12); assert(before==after);cases++;
__asm__ volatile("pushfq; popq %1; leaq -12(%3,%4,4),%0; pushfq; popq %2" : "=&r"(out), "=&r"(before), "=&r"(after) : "r"(a), "r"(b) : "memory");
assert(out == a + (b << 2) + (uint64_t)(int64_t)-12); assert(before==after);cases++;
__asm__ volatile("pushfq; popq %1; leaq 0(%3,%4,8),%0; pushfq; popq %2" : "=&r"(out), "=&r"(before), "=&r"(after) : "r"(a), "r"(b) : "memory");
assert(out == a + (b << 3) + (uint64_t)(int64_t)0); assert(before==after);cases++;
__asm__ volatile("pushfq; popq %1; leaq 12(%3,%4,8),%0; pushfq; popq %2" : "=&r"(out), "=&r"(before), "=&r"(after) : "r"(a), "r"(b) : "memory");
assert(out == a + (b << 3) + (uint64_t)(int64_t)12); assert(before==after);cases++;
__asm__ volatile("pushfq; popq %1; leaq -12(%3,%4,8),%0; pushfq; popq %2" : "=&r"(out), "=&r"(before), "=&r"(after) : "r"(a), "r"(b) : "memory");
assert(out == a + (b << 3) + (uint64_t)(int64_t)-12); assert(before==after);cases++;
} printf("{\"native_LEA_cases\":%u,\"flags_preserved\":true}\n",cases);return 0;}
