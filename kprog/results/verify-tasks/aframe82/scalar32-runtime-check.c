#include <stdint.h>
#include <assert.h>
typedef uint64_t __u64;
typedef uint32_t __u32;
#define ARM64_WIDTH_32 4
#define ARM64_SIM_STACK_SAVED_SCALAR32 12
#define ARM64_SIM_STACK_SCALAR32_WRITE_PRESENT(I) ((I)==1 || (I)==3)
static uint64_t saved[4]; static unsigned tags[4];
#define ARM64_SIM_L_STACK_POINTER_SAVE(I,V) (saved[I]=(V))
#define ARM64_SIM_L_TAG_SET(I,T) (tags[I]=(T))
#define ARM64_SIM_L_STACK_SCALAR32_WRITE(INDEX, WIDTH, VALUE) \
    do { if ((WIDTH) == ARM64_WIDTH_32 && ((INDEX)&7U) == 0 && ARM64_SIM_STACK_SCALAR32_WRITE_PRESENT((INDEX)>>3)) { \
        ARM64_SIM_L_STACK_POINTER_SAVE((INDEX)>>3, (__u32)(VALUE)); \
        ARM64_SIM_L_TAG_SET((INDEX)>>3, ARM64_SIM_STACK_SAVED_SCALAR32); \
    } } while (0)

__attribute__((noinline)) static void store(unsigned i,unsigned w,uint64_t v) { ARM64_SIM_L_STACK_SCALAR32_WRITE(i,w,v); }
int main(void) { unsigned count=0;
 for(unsigned i=0;i<32;i++) for(unsigned w=1;w<=8;w*=2) {
  for(unsigned j=0;j<4;j++) {saved[j]=0x1234;tags[j]=0;}
  store(i,w,0xabcdef01fedcba98ULL);
  for(unsigned j=0;j<4;j++) {unsigned yes=w==4 && !(i&7) && i/8==j && (j==1 || j==3);
   assert(saved[j]==(yes?0xfedcba98ULL:0x1234)); assert(tags[j]==(yes?12:0)); }
  count++;
 } return count==128?0:1;
}
