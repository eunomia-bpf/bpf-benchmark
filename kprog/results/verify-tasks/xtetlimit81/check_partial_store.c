#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64; typedef int64_t __s64;
#define X86_SIM_LOCAL_BPF_H 1
#define X86_WIDTH_8 1
#define X86_WIDTH_16 2
#define X86_WIDTH_32 4
#define X86_WIDTH_64 8
#define X86_SIM_TAG_SCALAR 0
#define X86_SIM_TAG_STACK 1
#define X86_SIM_TAG_ABI 2
#define X86_SIM_STACK_BYTES 16
#define KPROG_X86_STACK_WORDS(N) ((N)/8)
#define X86_SIM_L_EFFECTIVE_WIDTH(W) (W)
#define X86_SIM_L_STACK_SP() (-16)
#include "/var/tmp/kprog-worktrees/kprog-xtetlimit80/kprog/verifier_range_shaping.h"
static unsigned char bytes[16];
static uint64_t input;
static unsigned source_tag, source_word, source_reg;
static int64_t displacement;
static uint64_t read_bytes(int64_t off,unsigned width) {uint64_t v=0;memcpy(&v,bytes+off+16,width);return v;}
#define X86_SIM_L_SOURCE_SCALAR_WORD() source_word
#define X86_SIM_L_STACK_READ_OWNED(O,W) read_bytes(O,W)
#define X86_SIM_L_STORE_SELECTORS(OP,SRC,FLAGS,AUX,IMM) __s64 __x86_l_disp=displacement; __u64 __x86_l_value=input; __u8 __x86_l_width=(FLAGS); void *__x86_l_base_ptr=0
#define X86_SIM_L_MEM_OFFSET(A,D) (D)
#define X86_SIM_L_REG_TAG(R) ((R)==10 ? X86_SIM_TAG_STACK : source_tag)
#define X86_SIM_L_BARRIER_VAR(V) ((void)0)
#define KPROG_X86_REG_PRESENT(R) 1
#define X86_SIM_L_READ_REG_PTR(R) ((void *)0)
#define X86_SIM_L_SKB_WRITE(...) ((void)0)
#define X86_SIM_L_MEM_STORE_SRC(R) 1
#define KPROG_X86_STORE_ARM_STACK 1
#define KPROG_ABI_KIND_SKB 9
static int __x86_sim_abi_kind;
#define X86_SIM_L_STACK_INDEX(O) ((O)+16)
#define X86_OP_MOV_STORE_IMM 1
#define X86_OP_MOV_STORE_REG 2
#define X86_RSP 10
#define KPROG_X86_STORE_SRC_SHIFT(...) 0
#define X86_SIM_L_STACK_WRITE_RAW(O,W,V) do {__u64 n=(V);memcpy(bytes+(O)+16,&n,(W));} while(0)
#define X86_SIM_L_REG_VALUE(R) ((void *)(uintptr_t)input)
#define KPROG_PTR_ADD64_BITS(P,D) ((void *)0)
#define X86_SIM_L_STORE_ADDR_TAGGED_OFFSET(...) ((void)0)
#define X86_SIM_L_STORE_ADDRESS_TAG(D,A) 0
#define X86_SIM_L_STACK_SCALAR_CANONICALIZE(INDEX, WIDTH, SCALAR) \
    do { __u64 __x86_canon_at=(INDEX), __x86_canon_width=X86_SIM_L_EFFECTIVE_WIDTH(WIDTH); \
         __u64 __x86_canon_base=__x86_canon_at & ~7ULL; \
         if (X86_SIM_L_SOURCE_SCALAR_WORD() && (SCALAR) && \
             __x86_canon_width>=1U && __x86_canon_width<=4U && \
             (__x86_canon_at & 7U)+__x86_canon_width<=8U && \
             (__s64)__x86_canon_base-(__s64)X86_SIM_STACK_BYTES>=X86_SIM_L_STACK_SP()) { \
             struct x86_sim_stack_value __x86_canon_saved = \
                 X86_SIM_L_STACK_VALUES_READ(__x86_canon_base, X86_WIDTH_64); \
             __u64 __x86_canon_bits; \
             if (__x86_canon_saved.tag == X86_SIM_TAG_SPILLED_SCALAR) \
                 __x86_canon_bits = (__u64)(long)__x86_canon_saved.pointer; \
             else __x86_canon_bits=X86_SIM_L_STACK_READ_OWNED( \
                 (__s64)__x86_canon_base-(__s64)X86_SIM_STACK_BYTES, X86_WIDTH_64); \
             X86_SIM_L_STACK_VALUES_SAVE(__x86_canon_base, X86_WIDTH_64, \
                 (void *)(long)__x86_canon_bits, X86_SIM_TAG_SCALAR); \
         } } while (0)

#define X86_SIM_L_EXEC_STORE(OP, DST, SRC, FLAGS, AUX, IMM) \
	do { \
        X86_SIM_L_STORE_SELECTORS(OP, SRC, FLAGS, AUX, IMM); \
		__x86_l_disp = X86_SIM_L_MEM_OFFSET((AUX), __x86_l_disp); \
        __s64 __x86_l_meta_disp=__x86_l_disp; \
		if (X86_SIM_L_REG_TAG(DST) != X86_SIM_TAG_ABI)       \
			X86_SIM_L_BARRIER_VAR(__x86_l_disp);                    \
		if (KPROG_X86_REG_PRESENT(DST))                          \
			__x86_l_base_ptr = X86_SIM_L_READ_REG_PTR(DST);   \
		if (__x86_sim_abi_kind == KPROG_ABI_KIND_SKB &&         \
		    X86_SIM_L_REG_TAG(DST) == X86_SIM_TAG_ABI)          \
			X86_SIM_L_SKB_WRITE((DST),__x86_l_disp,__x86_l_width,__x86_l_value); \
		else switch (X86_SIM_L_MEM_STORE_SRC(DST)) {                   \
		case KPROG_X86_STORE_ARM_STACK: {                         \
            /* A contained scalar store may discard the full-word cache. \
             * Aligned stores retain a narrow entry; other reads use native bytes. */ \
            const __u8 __x86_store_partial_scalar = \
                X86_SIM_L_SOURCE_SCALAR_WORD() && \
                (X86_SIM_L_STACK_INDEX((__s64)(long)__x86_l_base_ptr+__x86_l_meta_disp) & 7U)+X86_SIM_L_EFFECTIVE_WIDTH(__x86_l_width)<=8U && \
                (__x86_l_width==X86_WIDTH_8 || __x86_l_width==X86_WIDTH_16 || __x86_l_width==X86_WIDTH_32) && \
                ((OP)==X86_OP_MOV_STORE_IMM || ((OP)==X86_OP_MOV_STORE_REG && \
                    (SRC)!=X86_RSP && X86_SIM_L_REG_TAG(SRC)==X86_SIM_TAG_SCALAR)); \
            if (!__x86_store_partial_scalar) \
            X86_SIM_L_STACK_SCALAR_CANONICALIZE( \
                X86_SIM_L_STACK_INDEX((__s64)(long)__x86_l_base_ptr+__x86_l_meta_disp), \
                __x86_l_width, \
                (OP)==X86_OP_MOV_STORE_IMM || ((OP)==X86_OP_MOV_STORE_REG && \
                    (SRC)!=X86_RSP && X86_SIM_L_REG_TAG(SRC)==X86_SIM_TAG_SCALAR)); \
            X86_SIM_L_STACK_SCALAR_PATCH_DECL( \
                X86_SIM_L_STACK_INDEX((__s64)(long)__x86_l_base_ptr+__x86_l_meta_disp), \
                __x86_l_width,__x86_l_value, \
                !__x86_store_partial_scalar && ((OP)==X86_OP_MOV_STORE_IMM || ((OP)==X86_OP_MOV_STORE_REG && \
                    (SRC)!=X86_RSP && X86_SIM_L_REG_TAG(SRC)==X86_SIM_TAG_SCALAR))); \
            X86_SIM_L_STACK_VALUES_ERASE(X86_SIM_L_STACK_INDEX((__s64)(long)__x86_l_base_ptr+__x86_l_meta_disp),__x86_l_width); \
			X86_SIM_L_STACK_WRITE_RAW(                            \
				(__s64)(long)__x86_l_base_ptr + __x86_l_disp,\
				X86_SIM_L_EFFECTIVE_WIDTH(FLAGS),          \
                __x86_l_value); \
            if ((OP)==X86_OP_MOV_STORE_REG && __x86_l_width==X86_WIDTH_64 && \
                KPROG_X86_STORE_SRC_SHIFT(0U,(AUX))==0U) \
                X86_SIM_L_STACK_VALUES_SAVE( \
                    X86_SIM_L_STACK_INDEX((__s64)(long)__x86_l_base_ptr+__x86_l_meta_disp), \
                    __x86_l_width,X86_SIM_L_REG_VALUE(SRC), \
                    (SRC)==X86_RSP ? X86_SIM_TAG_STACK : X86_SIM_L_REG_TAG(SRC)); \
            if ((OP)==X86_OP_MOV_STORE_IMM) \
                X86_SIM_L_STACK_VALUES_SAVE_IMM( \
                    X86_SIM_L_STACK_INDEX((__s64)(long)__x86_l_base_ptr+__x86_l_meta_disp), \
                    __x86_l_width,__x86_l_value); \
            if ((OP)==X86_OP_MOV_STORE_IMM && __x86_l_width==X86_WIDTH_64) \
                X86_SIM_L_STACK_VALUES_SAVE( \
                    X86_SIM_L_STACK_INDEX((__s64)(long)__x86_l_base_ptr+__x86_l_meta_disp), \
                    __x86_l_width,(void *)(long)__x86_l_value,X86_SIM_TAG_SCALAR); \
            if (__x86_store_partial_scalar) \
                X86_SIM_L_STACK_VALUES_SAVE_IMM( \
                    X86_SIM_L_STACK_INDEX((__s64)(long)__x86_l_base_ptr+__x86_l_meta_disp), \
                    __x86_l_width,__x86_l_value); \
            X86_SIM_L_STACK_SCALAR_PATCH_SAVE(); \
            } break;                                           \
		default: ;                                               \
			void *__x86_l_addr = KPROG_PTR_ADD64_BITS(__x86_l_base_ptr, __x86_l_disp);               \
            /* Tagged store invalidates this range before writing it; \
             * the source value has already been captured above. */ \
            X86_SIM_L_STORE_ADDR_TAGGED_OFFSET(__x86_l_addr, \
                    __x86_l_width,__x86_l_value,X86_SIM_L_STORE_ADDRESS_TAG(DST,AUX), (__s64)(long)X86_SIM_L_REG_VALUE(DST)+__x86_l_meta_disp);     \
            if (X86_SIM_L_STORE_ADDRESS_TAG(DST,AUX)==X86_SIM_TAG_STACK && (OP)==X86_OP_MOV_STORE_REG && \
                __x86_l_width==X86_WIDTH_64 && KPROG_X86_STORE_SRC_SHIFT(0U,(AUX))==0U) \
                X86_SIM_L_STACK_VALUES_SAVE( \
                    X86_SIM_L_STACK_INDEX((__s64)(long)X86_SIM_L_REG_VALUE(DST)+__x86_l_meta_disp),__x86_l_width, \
                    X86_SIM_L_REG_VALUE(SRC), \
                    (SRC)==X86_RSP ? X86_SIM_TAG_STACK : X86_SIM_L_REG_TAG(SRC)); \
            break; \
        } \
        } while (0)


static unsigned long cases;
static void check(unsigned off,unsigned width,uint64_t old,uint64_t value,unsigned op,unsigned proven,unsigned tag,unsigned reg) {
 X86_SIM_L_DECLARE_STACK_VALUES(); unsigned char expect[16];
 uint64_t old2=~old;memcpy(bytes,&old,8);memcpy(bytes+8,&old2,8);memcpy(expect,bytes,16);memcpy(expect+off,&value,width);
 X86_SIM_L_STACK_VALUES_SAVE(0,8,(void *)(uintptr_t)old,X86_SIM_TAG_SCALAR);
 X86_SIM_L_STACK_VALUES_SAVE(8,8,(void *)(uintptr_t)old2,X86_SIM_TAG_SCALAR);
 displacement=(int64_t)off-16;input=value;source_tag=tag;source_word=proven;source_reg=reg;
 X86_SIM_L_EXEC_STORE(op,10,source_reg,width,0,0);
 if(memcmp(bytes,expect,16)) {fprintf(stderr,"byte mismatch\n");exit(1);}
 for(unsigned ro=0;ro<16;ro++)for(unsigned rw=1;rw<=8;rw*=2)if(ro+rw<=16){
  struct x86_sim_stack_value saved; X86_SIM_L_STACK_VALUES_READ_INTO(saved,ro,rw);
  if(saved.tag==X86_SIM_TAG_SPILLED_SCALAR || saved.tag>=X86_SIM_TAG_SPILLED_U8) {
   uint64_t actual=(uint64_t)(uintptr_t)saved.pointer,expected=0;memcpy(&expected,expect+ro,rw);
   if(actual!=expected){fprintf(stderr,"cache mismatch off=%u width=%u read=%u/%u tag=%u\n",off,width,ro,rw,saved.tag);exit(1);}
  }
  cases++;
 }
}
int main(void){uint64_t seed=0x12345678ULL;for(unsigned k=0;k<512;k++){
 seed^=seed<<13;seed^=seed>>7;seed^=seed<<17;
 for(unsigned off=0;off<8;off++)for(unsigned width=1;width<=4;width*=2)
  for(unsigned op=1;op<=2;op++)for(unsigned proven=0;proven<=1;proven++)
   check(off,width,seed,k<4?k:~seed,op,proven,X86_SIM_TAG_SCALAR,3);
 }
 printf("passed %lu native-byte and cached-read cases\n",cases);return 0;}
