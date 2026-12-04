#include <stdint.h>
#include <stdio.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint8_t __u8;
#define ARM64_SP 31
#define ARM64_SIM_L_KNOWN_NONSTACK_BASE 5
#define KPROG_ARM64_MEM_SRC_STACK 1
#define KPROG_ARM64_MEM_SRC_ABI_PTR_LOAD 2
#define KPROG_ARM64_MEM_SRC_RELOC_PTR 3
#define KPROG_ARM64_MEM_SRC_NORMAL_LOAD 0
#define KPROG_ARM64_MEM_BASE_SRC_SP_REGISTER 1
#define KPROG_ARM64_MEM_WRITE_ARM_STACK 1
#define KPROG_ABI_KIND_SKB 2
#define ARM64_SIM_TAG_ABI 3
static unsigned tag, __a64_sim_abi_kind; static __s64 __a64_sp; static __u64 raw,trace;
#define mark(N) (trace=trace*131+(N))
#define KPROG_ARM64_MEM_BASE_SRC(S) (S)
#define KPROG_ARM64_MEM_WRITE_ARM(S,T) ((S)||(T)==4)
#define ARM64_SIM_L_REG_TAG_INTO(O,B) ((O)=tag)
#define ARM64_SIM_L_READ_REG_PTR_INTO(O,B) (mark(1),(O)=(void *)(uintptr_t)raw)
#define ARM64_SIM_L_STACK_READ_INTO(O,A,W) (mark(2),(O)=(__u64)(A)^(W))
#define ARM64_SIM_L_LOAD_PTR_AT_INTO(O,P,A) (mark(3),(O)=(void *)((uintptr_t)(P)+(A)))
#define KPROG_ARM64_LOAD_BYTES_OFFSET_INTO(O,P,A,W) (mark(4),(O)=((uintptr_t)(P)+(A))^(W))
#define ARM64_SIM_L_UNSUPPORTED_OPCODE() mark(5)
#define ARM64_SIM_L_SKB_WRITE(B,A,W,V) (mark(6),mark((__u64)(A)^(W)^(V)))
#define ARM64_SIM_L_STACK_WRITE_TAG(A,W,V,T) (mark(7),mark((__u64)(A)^(W)^(V)^(T)))
#define ARM64_SIM_L_STORE_ADDR(A,W,V) (mark(8),mark((uintptr_t)(A)^(W)^(V)))
#define OLD_READ(OUTPUT, BASE, OFF, WIDTH, SOURCE) \
    do { \
        __u64 __a64_mrd_value; \
        switch (SOURCE) { \
        case KPROG_ARM64_MEM_SRC_STACK: { \
            __s64 __a64_mrd_base; \
            if (KPROG_ARM64_MEM_BASE_SRC((BASE) == ARM64_SP) == KPROG_ARM64_MEM_BASE_SRC_SP_REGISTER) \
                __a64_mrd_base = __a64_sp; \
            else { void *__a64_mrd_pointer; ARM64_SIM_L_READ_REG_PTR_INTO(__a64_mrd_pointer, (BASE)); \
                __a64_mrd_base = (__s64)(long)__a64_mrd_pointer; } \
            ARM64_SIM_L_STACK_READ_INTO(__a64_mrd_value, __a64_mrd_base + (OFF), (WIDTH)); \
            break; \
        } \
        case KPROG_ARM64_MEM_SRC_ABI_PTR_LOAD: { \
            void *__a64_mrd_pointer, *__a64_mrd_loaded; \
            ARM64_SIM_L_READ_REG_PTR_INTO(__a64_mrd_pointer, (BASE)); \
            ARM64_SIM_L_LOAD_PTR_AT_INTO(__a64_mrd_loaded, __a64_mrd_pointer, (OFF)); \
            __a64_mrd_value = (__u64)(long)__a64_mrd_loaded; \
            break; \
        } \
        case KPROG_ARM64_MEM_SRC_RELOC_PTR: { \
            if ((OFF) != 0) ARM64_SIM_L_UNSUPPORTED_OPCODE(); \
            void *__a64_mrd_pointer; ARM64_SIM_L_READ_REG_PTR_INTO(__a64_mrd_pointer, (BASE)); \
            __a64_mrd_value = (__u64)(long)__a64_mrd_pointer; \
            break; \
        } \
        default: { \
            void *__a64_mrd_pointer; ARM64_SIM_L_READ_REG_PTR_INTO(__a64_mrd_pointer, (BASE)); \
            KPROG_ARM64_LOAD_BYTES_OFFSET_INTO(__a64_mrd_value, __a64_mrd_pointer, (OFF), (WIDTH)); \
            break; \
        } \
        } \
        (OUTPUT) = __a64_mrd_value; \
    } while (0)
#define NEW_READ(OUTPUT, BASE, OFF, WIDTH, SOURCE) \
    do { \
        __u64 __a64_mrd_value; \
        switch ((BASE) == ARM64_SIM_L_KNOWN_NONSTACK_BASE && (SOURCE) == KPROG_ARM64_MEM_SRC_STACK ? KPROG_ARM64_MEM_SRC_NORMAL_LOAD : (SOURCE)) { \
        case KPROG_ARM64_MEM_SRC_STACK: { \
            __s64 __a64_mrd_base; \
            if (KPROG_ARM64_MEM_BASE_SRC((BASE) == ARM64_SP) == KPROG_ARM64_MEM_BASE_SRC_SP_REGISTER) \
                __a64_mrd_base = __a64_sp; \
            else { void *__a64_mrd_pointer; ARM64_SIM_L_READ_REG_PTR_INTO(__a64_mrd_pointer, (BASE)); \
                __a64_mrd_base = (__s64)(long)__a64_mrd_pointer; } \
            ARM64_SIM_L_STACK_READ_INTO(__a64_mrd_value, __a64_mrd_base + (OFF), (WIDTH)); \
            break; \
        } \
        case KPROG_ARM64_MEM_SRC_ABI_PTR_LOAD: { \
            void *__a64_mrd_pointer, *__a64_mrd_loaded; \
            ARM64_SIM_L_READ_REG_PTR_INTO(__a64_mrd_pointer, (BASE)); \
            ARM64_SIM_L_LOAD_PTR_AT_INTO(__a64_mrd_loaded, __a64_mrd_pointer, (OFF)); \
            __a64_mrd_value = (__u64)(long)__a64_mrd_loaded; \
            break; \
        } \
        case KPROG_ARM64_MEM_SRC_RELOC_PTR: { \
            if ((OFF) != 0) ARM64_SIM_L_UNSUPPORTED_OPCODE(); \
            void *__a64_mrd_pointer; ARM64_SIM_L_READ_REG_PTR_INTO(__a64_mrd_pointer, (BASE)); \
            __a64_mrd_value = (__u64)(long)__a64_mrd_pointer; \
            break; \
        } \
        default: { \
            void *__a64_mrd_pointer; ARM64_SIM_L_READ_REG_PTR_INTO(__a64_mrd_pointer, (BASE)); \
            KPROG_ARM64_LOAD_BYTES_OFFSET_INTO(__a64_mrd_value, __a64_mrd_pointer, (OFF), (WIDTH)); \
            break; \
        } \
        } \
        (OUTPUT) = __a64_mrd_value; \
    } while (0)
#define OLD_WRITE(BASE, OFF, WIDTH, VALUE, TAG) \
	do { \
		__s64 __a64_mwr_off = (OFF); \
		__u8 __a64_mwr_tag; ARM64_SIM_L_REG_TAG_INTO(__a64_mwr_tag, (BASE));          \
		__u8 __a64_mwr_arm = KPROG_ARM64_MEM_WRITE_ARM(          \
			((BASE) == ARM64_SP), __a64_mwr_tag);            \
		if (__a64_sim_abi_kind == KPROG_ABI_KIND_SKB && __a64_mwr_tag == ARM64_SIM_TAG_ABI) { \
            ARM64_SIM_L_SKB_WRITE((BASE), __a64_mwr_off, (WIDTH), (VALUE)); \
        } else if (__a64_mwr_arm == KPROG_ARM64_MEM_WRITE_ARM_STACK) {  \
		__u8 __a64_mwr_bsrc = KPROG_ARM64_MEM_BASE_SRC(       \
			(BASE) == ARM64_SP);                             \
		__s64 __a64_mwr_base = __a64_sp; \
        if (__a64_mwr_bsrc != KPROG_ARM64_MEM_BASE_SRC_SP_REGISTER) { \
            void *__a64_mwr_pointer; ARM64_SIM_L_READ_REG_PTR_INTO(__a64_mwr_pointer, (BASE)); \
            __a64_mwr_base = (__s64)(long)__a64_mwr_pointer; }\
			ARM64_SIM_L_STACK_WRITE_TAG(__a64_mwr_base + __a64_mwr_off,\
						    (WIDTH), (VALUE), (TAG));\
		} else {                                                   \
			void *__a64_mwr_pointer; ARM64_SIM_L_READ_REG_PTR_INTO(__a64_mwr_pointer, (BASE)); \
            void *__a64_mwr_addr = (__u8 *)__a64_mwr_pointer + __a64_mwr_off;\
			ARM64_SIM_L_STORE_ADDR(__a64_mwr_addr, (WIDTH), (VALUE));\
		}                                                         \
	} while (0)
#define NEW_WRITE(BASE, OFF, WIDTH, VALUE, TAG) \
	do { \
		__s64 __a64_mwr_off = (OFF); \
		__u8 __a64_mwr_tag; ARM64_SIM_L_REG_TAG_INTO(__a64_mwr_tag, (BASE));          \
		__u8 __a64_mwr_arm = KPROG_ARM64_MEM_WRITE_ARM(          \
			((BASE) == ARM64_SP), __a64_mwr_tag);            \
		if (__a64_sim_abi_kind == KPROG_ABI_KIND_SKB && __a64_mwr_tag == ARM64_SIM_TAG_ABI) { \
            ARM64_SIM_L_SKB_WRITE((BASE), __a64_mwr_off, (WIDTH), (VALUE)); \
        } else if ((BASE) != ARM64_SIM_L_KNOWN_NONSTACK_BASE && __a64_mwr_arm == KPROG_ARM64_MEM_WRITE_ARM_STACK) {  \
		__u8 __a64_mwr_bsrc = KPROG_ARM64_MEM_BASE_SRC(       \
			(BASE) == ARM64_SP);                             \
		__s64 __a64_mwr_base = __a64_sp; \
        if (__a64_mwr_bsrc != KPROG_ARM64_MEM_BASE_SRC_SP_REGISTER) { \
            void *__a64_mwr_pointer; ARM64_SIM_L_READ_REG_PTR_INTO(__a64_mwr_pointer, (BASE)); \
            __a64_mwr_base = (__s64)(long)__a64_mwr_pointer; }\
			ARM64_SIM_L_STACK_WRITE_TAG(__a64_mwr_base + __a64_mwr_off,\
						    (WIDTH), (VALUE), (TAG));\
		} else {                                                   \
			void *__a64_mwr_pointer; ARM64_SIM_L_READ_REG_PTR_INTO(__a64_mwr_pointer, (BASE)); \
            void *__a64_mwr_addr = (__u8 *)__a64_mwr_pointer + __a64_mwr_off;\
			ARM64_SIM_L_STORE_ADDR(__a64_mwr_addr, (WIDTH), (VALUE));\
		}                                                         \
	} while (0)
int main(void) { unsigned count=0; for(unsigned base=5;base<=6;base++) for(tag=0;tag<16;tag++) for(unsigned src=0;src<16;src++) for(unsigned abi=0;abi<3;abi++) for(unsigned width=0;width<4;width++) for(unsigned a=0;a<6;a++) {
 if(base==5 && (src==1 || tag==4)) continue;
 raw=(__u64[]){0,1,4095,4096,0xffffffffffffffffULL,0x8000000000000000ULL}[a]; __a64_sim_abi_kind=abi; __a64_sp=-64;
 __s64 off=(__s64)(raw^0x1234); __u64 x,y,t;
 trace=0; OLD_READ(x,base,off,width,src); t=trace;
 trace=0; NEW_READ(y,base,off,width,src); if(x!=y || trace!=t) return 1;
 trace=0; OLD_WRITE(base,off,width,raw,tag); t=trace;
 trace=0; NEW_WRITE(base,off,width,raw,tag); if(trace!=t) return 2;
 count+=2;
 } printf("%u dispatch comparisons passed",count); putchar(10); }
