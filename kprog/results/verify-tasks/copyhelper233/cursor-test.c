
#include <stdint.h>
#include <stdio.h>
typedef uint32_t __u32;typedef uint64_t __u64;typedef unsigned char __u8;
#define __BPF__ 1
#define X86_WIDTH_32 32
#define X86_WIDTH_64 64
#define X86_SIM_TAG_SCALAR 0
#define X86_SIM_L_STACK_READ(a,b) rem
#define X86_SIM_L_STACK_INDEX(a) (a)
#define X86_SIM_L_STACK_VALUES_READ(a,b) cell
#define X86_SIM_L_REG_TAG(a) tag_in
#define X86_SIM_L_REG_VALUE(a) cursor
#define KPROG_PTR_ADD64_BITS(p,n) ((void*)((uintptr_t)(p)+(n)))
#define X86_SIM_L_STORE_REG_CELL(a,p,t) (stored=(p))
struct x86_sim_stack_value {void *pointer;__u8 tag;};
static int one(unsigned rem,unsigned saved_tag,unsigned tag_in){
 char storage[8200];void *base=storage+16,*cursor=storage+16+rem,*stored=cursor;
 struct x86_sim_stack_value cell={saved_tag?base:0,saved_tag};
 __u32 __x86_pair_remaining_10b0=0;__u32 __x86_pair_copy_remaining_10b0=0;void *__x86_pair_copy_cursor_10b0=0;
#if defined(__bpf__) || defined(__BPF__)
	__x86_pair_remaining_10b0 = (__u32)X86_SIM_L_STACK_READ(-192, X86_WIDTH_32) % 4097U;
	do {
		__x86_pair_copy_remaining_10b0 = 0;
		struct x86_sim_stack_value saved = X86_SIM_L_STACK_VALUES_READ(X86_SIM_L_STACK_INDEX(-232), X86_WIDTH_64);
		__u8 tag = X86_SIM_L_REG_TAG(DST);
		void *pointer = X86_SIM_L_REG_VALUE(DST);
		if (saved.tag != X86_SIM_TAG_SCALAR && saved.tag == tag) {
			pointer = saved.pointer;
			__u64 remaining = (__u64)__x86_pair_remaining_10b0;
			pointer=(char*)pointer+remaining;
			X86_SIM_L_STORE_REG_CELL(DST, pointer, tag);
			__x86_pair_copy_remaining_10b0 = __x86_pair_remaining_10b0;
			pointer = saved.pointer;
		}
		__x86_pair_copy_cursor_10b0 = pointer;
	} while (0);
#endif
 if ((uintptr_t)__x86_pair_copy_cursor_10b0+__x86_pair_copy_remaining_10b0!=(uintptr_t)cursor || stored!=cursor) return 1;
 for (unsigned off=0;off+rem+8<=4096;off+=8)
   if ((uintptr_t)__x86_pair_copy_cursor_10b0+((__x86_pair_copy_remaining_10b0+off)%4089U) != (uintptr_t)base+rem+off) return 1;
 return 0;
}
int main(void){unsigned cases=0;for(unsigned rem=0;rem<=4096;rem++)for(unsigned saved=0;saved<3;saved++)for(unsigned tag=1;tag<3;tag++){
 if(one(rem,saved,tag)){printf("capture mismatch rem=%u saved=%u tag=%u\n",rem,saved,tag);return 1;}cases++;}
 printf("cursor capture cases=%u; matching and differing domains preserve live cursor bits and every combined copy address\n",cases);}
