#include <stdint.h>
#include <assert.h>
#include <string.h>
typedef uint8_t __u8;
typedef uint32_t __u32;
typedef uint64_t __u64;
typedef int64_t __s64;
typedef __u64 arm64_sim_tag_word __attribute__((may_alias));
#define ARM64_SIM_LOCAL_BPF_H
#define ARM64_SIM_ENABLE_STACK
#define __bpf__
#define ARM64_SIM_STACK_BYTES CAPACITY
#define KPROG_ARM64_STACK_WORDS(N) (((N)+7U)/8U)
#define KPROG_ARM64_STACK_TAG_SLOTS(N) KPROG_ARM64_STACK_WORDS(N)
#define SEC(X)
#include "verifier_range_shaping.h"
#undef ARM64_SIM_L_TAG_ZERO_MASK
#define ARM64_SIM_L_TAG_ZERO_MASK(V) ((__u64)((V)==0 ? ~0ULL : 0ULL))
struct guarded_tags { uint64_t before; __u8 tags[ARM64_SIM_TAG_STORAGE_BYTES(CAPACITY)]; uint64_t after; };
static struct guarded_tags storage;
#define __a64_stack_tag storage.tags
#ifndef EXPECTED_TAG_INDEX_PRESENT
#define EXPECTED_TAG_INDEX_PRESENT(INDEX) ARM64_SIM_TAG_LIVE_WORD_PRESENT(ARM64_SIM_L_TAG_LOGICAL_WORD(INDEX))
#endif
static __u8 expected[KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)];
static void check(void) {
 assert(storage.before==0x123456789abcdef0ULL);
 assert(storage.after==0xfedcba9876543210ULL);
 for(unsigned i=0;i<KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY);++i) {
  __u8 got; ARM64_SIM_L_TAG_GET_INTO(got,i); assert(got==expected[i]);
 }
}
static void set_constant(unsigned i, unsigned tag) {
 switch(i) {
 case 4: ARM64_SIM_L_TAG_SET(4,tag); break;
 case 5: ARM64_SIM_L_TAG_SET(5,tag); break;
 case 9: ARM64_SIM_L_TAG_SET(9,tag); break;
 case 22: ARM64_SIM_L_TAG_SET(22,tag); break;
 case 24: ARM64_SIM_L_TAG_SET(24,tag); break;
 default: ARM64_SIM_L_TAG_SET(i,tag); break;
 }
}
int main(void) {
 assert(sizeof(*ARM64_SIM_L_TAG_WORD_PTR(0))==EXPECTED_WORD_BYTES);
#ifdef EXPECTED_TAG_STORAGE_BYTES
 assert(sizeof(storage.tags)==EXPECTED_TAG_STORAGE_BYTES);
#else
 assert(sizeof(storage.tags)==(ARM64_SIM_L_TAG_SAVED_LINK_WORD(CAPACITY)+(KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)>22U))*EXPECTED_WORD_BYTES);
#endif
 storage.before=0x123456789abcdef0ULL; storage.after=0xfedcba9876543210ULL;
 for(unsigned tag=0;tag<16;++tag) {
  for(unsigned i=0;i<KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY);++i) {
   volatile unsigned index=i;
   ARM64_SIM_L_TAG_SET(index,tag);expected[i]=EXPECTED_TAG_INDEX_PRESENT(i) ? tag : 0;check();
   set_constant(i,15-tag);expected[i]=EXPECTED_TAG_INDEX_PRESENT(i) ? 15-tag : 0;check();
  }
  ARM64_SIM_L_SCALAR_STACK_INVALIDATE();
  for(unsigned i=0;i<KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY);++i)
   if(expected[i]==ARM64_SIM_STACK_SAVED_SCALAR || expected[i]==ARM64_SIM_STACK_SAVED_SCALAR32)expected[i]=0;
  check();
 }
 return 0;
}
