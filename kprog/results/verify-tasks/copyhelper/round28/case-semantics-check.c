
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint32_t __u32;typedef uint8_t __u8;
#define ARM64_WIDTH_64 8
#define ARM64_WIDTH_32 4
#define ARM64_WIDTH_16 2
#define ARM64_WIDTH_8 1
#define ARM64_OP_LOAD 31
#define ARM64_SP 31
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_TAG_STACK 1
#define ARM64_SIM_TAG_RETURN 2
#define KPROG_ARM64_GPR_COUNT 31
#define KPROG_ARM64_GPR_CELL(R) (R)
#define KPROG_ARM64_REG_WRITABLE(R) ((R)<31)
#define KPROG_ARM64_WRITE_ARM(N) (N)
#define KPROG_ARM64_WRITE_ARM_NARROW 1
#define KPROG_ARM64_APPLY_WIDTH(V,W) ((V)&((W)==8?UINT64_MAX:((1ULL<<((W)*8))-1)))
struct state { union { __u64 x;void *ptr; } regs[31]; __u8 tags[31];__s64 sp;unsigned events,reads,releases; } state;
#define __a64_sp state.sp
static typeof(state.regs[0]) *__a64_cells[31];static __u8 *__a64_tag_cells[31];
static unsigned fault,tag; static __u64 value,payload;
#define ARM64_SIM_L_STACK_BASE_INTO(O) ((O)=0x100000ULL)
#define ARM64_SIM_L_RETURN_BASE_INTO(O) ((O)=0x200000ULL)
#define ARM64_SIM_L_STACK_RELEASE(O) ((void)(O),state.releases++)
#define ARM64_SIM_L_READ_FAULT_CALL_INTO(O,...) ((O)=fault)
#define ARM64_SIM_L_WRITEBACK_OVERLAP(...) (state.events+=1)
#define ARM64_SIM_L_MEM_PRE(...) (state.events+=2)
#define ARM64_SIM_L_MEM_POST(...) (state.events+=4)
#define ARM64_SIM_L_MEM_READ_INTO(O,...) ((O)=value,state.reads++)
#define ARM64_SIM_L_MEM_READ_TAG_INTO(O,...) ((O)=tag)
#define ARM64_SIM_L_MEM_PAYLOAD_INTO(O,B,I,A,M,E,V,T) ((O)=((T)==ARM64_SIM_TAG_STACK||(T)==ARM64_SIM_TAG_RETURN?payload:(V)))
#define ARM64_SIM_L_UNSUPPORTED_OPCODE() abort()
#define KPROG_ARM64_LOAD_TAG_PRESERVE_INTO(O,OP,T,W,U) ((O)=((W)==8&&(T)!=0))
#define ARM64_SIM_L_MATERIALIZE_INTO(OUTPUT, VALUE, TAG) \
do { \
    __u64 __a64_mat_value = (VALUE); \
    __u8 __a64_mat_tag = (TAG); \
    if (__a64_mat_tag == ARM64_SIM_TAG_STACK) { \
        __u64 __a64_mat_base; \
        ARM64_SIM_L_STACK_BASE_INTO(__a64_mat_base); \
        __a64_mat_value += __a64_mat_base; \
    } else if (__a64_mat_tag == ARM64_SIM_TAG_RETURN) { \
        __u64 __a64_mat_base; \
        ARM64_SIM_L_RETURN_BASE_INTO(__a64_mat_base); \
        __a64_mat_value += __a64_mat_base; \
    } \
    (OUTPUT) = __a64_mat_value; \
} while (0)
#define ARM64_SIM_L_WRITE_REG_WIDTH(REG, VALUE, WIDTH) \
	do { __s64 __a64_write_old_sp=__a64_sp;  const __u64 __a64_l_reg = (REG); \
	     __u64 __a64_l_next = KPROG_ARM64_APPLY_WIDTH((VALUE), (WIDTH)); \
	     if (__a64_l_reg == ARM64_SP) { \
	       __u64 __a64_write_base; \
	       ARM64_SIM_L_STACK_BASE_INTO(__a64_write_base); \
	       __a64_sp = (__s64)(__a64_l_next - __a64_write_base); \
	     } else if (__a64_l_reg < KPROG_ARM64_GPR_COUNT && KPROG_ARM64_REG_WRITABLE(__a64_l_reg)) { \
	       if (KPROG_ARM64_WRITE_ARM((WIDTH) == ARM64_WIDTH_32) == KPROG_ARM64_WRITE_ARM_NARROW) \
	         __a64_cells[KPROG_ARM64_GPR_CELL(__a64_l_reg)]->x = (__u32)__a64_l_next; \
	       else \
	         __a64_cells[KPROG_ARM64_GPR_CELL(__a64_l_reg)]->x = __a64_l_next; \
	       *__a64_tag_cells[KPROG_ARM64_GPR_CELL(__a64_l_reg)] = ARM64_SIM_TAG_SCALAR; \
	     } \
	if ((REG)==ARM64_SP) ARM64_SIM_L_STACK_RELEASE(__a64_write_old_sp); \
	} while (0)
#define ARM64_SIM_L_WRITE_REG_PTR_TAG(REG, VALUE, TAG) \
	do { __s64 __a64_write_old_sp=__a64_sp;  const __u64 __a64_l_reg = (REG); \
	     void *__a64_l_next_ptr = (void *)(VALUE); \
	     __u8 __a64_l_next_tag = (TAG); \
	     if (__a64_l_reg == ARM64_SP) { \
	       if (__a64_l_next_tag == ARM64_SIM_TAG_STACK) \
	           __a64_sp = (__s64)(long)__a64_l_next_ptr; \
	       else { \
	           __u64 __a64_write_value, __a64_write_base; \
	           ARM64_SIM_L_MATERIALIZE_INTO(__a64_write_value, (__u64)(long)__a64_l_next_ptr, __a64_l_next_tag); \
	           ARM64_SIM_L_STACK_BASE_INTO(__a64_write_base); \
	           __a64_sp = (__s64)(__a64_write_value - __a64_write_base); \
	       } \
	     } else if (__a64_l_reg < KPROG_ARM64_GPR_COUNT && KPROG_ARM64_REG_WRITABLE(__a64_l_reg)) { \
	       __a64_cells[KPROG_ARM64_GPR_CELL(__a64_l_reg)]->ptr = __a64_l_next_ptr; \
	       *__a64_tag_cells[KPROG_ARM64_GPR_CELL(__a64_l_reg)] = __a64_l_next_tag; \
	     } \
	if ((REG)==ARM64_SP) ARM64_SIM_L_STACK_RELEASE(__a64_write_old_sp); \
	} while (0)
#define ARM64_SIM_L_CLEAR_READ_DEST(DST) \
    ARM64_SIM_L_WRITE_REG_WIDTH((DST), 0ULL, ARM64_WIDTH_64)
#define before(OP, DST, BASE, INDEX, AUX, IMM, WIDTH) \
    do { \
        int __a64_load_fault; ARM64_SIM_L_READ_FAULT_CALL_INTO(__a64_load_fault, (BASE), (INDEX), (AUX), (IMM)); \
        if (__a64_load_fault) { ARM64_SIM_L_CLEAR_READ_DEST(DST); break; } \
        ARM64_SIM_L_WRITEBACK_OVERLAP((BASE), (DST), (AUX)); \
        ARM64_SIM_L_MEM_PRE((BASE), (AUX), (IMM)); \
        __u64 __a64_load_value; __u8 __a64_load_tag; \
        ARM64_SIM_L_MEM_READ_INTO(__a64_load_value, (BASE), (INDEX), (AUX), (IMM), 0, (WIDTH)); \
        ARM64_SIM_L_MEM_READ_TAG_INTO(__a64_load_tag, (BASE), (INDEX), (AUX), (IMM), 0, (WIDTH)); \
        __u64 __a64_load_preserve; \
        KPROG_ARM64_LOAD_TAG_PRESERVE_INTO(__a64_load_preserve, (OP), __a64_load_tag, (WIDTH), ARM64_SIM_L_UNSUPPORTED_OPCODE()); \
        if (__a64_load_preserve) { \
            __u64 __a64_load_payload; \
            ARM64_SIM_L_MEM_PAYLOAD_INTO(__a64_load_payload, (BASE), (INDEX), (AUX), (IMM), 0, __a64_load_value, __a64_load_tag); \
            ARM64_SIM_L_WRITE_REG_PTR_TAG((DST), (void *)(long)__a64_load_payload, __a64_load_tag); \
        } else ARM64_SIM_L_WRITE_REG_WIDTH((DST), __a64_load_value, (WIDTH)); \
        ARM64_SIM_L_MEM_POST((BASE), (AUX), (IMM)); \
    } while (0)
#define after(OP, DST, BASE, INDEX, AUX, IMM, WIDTH) \
    do { \
        int __a64_load_fault; ARM64_SIM_L_READ_FAULT_CALL_INTO(__a64_load_fault, (BASE), (INDEX), (AUX), (IMM)); \
        __u64 __a64_load_value = 0, __a64_load_preserve = 0; \
        __u8 __a64_load_tag = ARM64_SIM_TAG_SCALAR; \
        if (!__a64_load_fault) { \
            ARM64_SIM_L_WRITEBACK_OVERLAP((BASE), (DST), (AUX)); \
            ARM64_SIM_L_MEM_PRE((BASE), (AUX), (IMM)); \
            ARM64_SIM_L_MEM_READ_INTO(__a64_load_value, (BASE), (INDEX), (AUX), (IMM), 0, (WIDTH)); \
            ARM64_SIM_L_MEM_READ_TAG_INTO(__a64_load_tag, (BASE), (INDEX), (AUX), (IMM), 0, (WIDTH)); \
            KPROG_ARM64_LOAD_TAG_PRESERVE_INTO(__a64_load_preserve, (OP), __a64_load_tag, (WIDTH), ARM64_SIM_L_UNSUPPORTED_OPCODE()); \
            if (__a64_load_preserve || (WIDTH) == ARM64_WIDTH_64) \
                ARM64_SIM_L_MEM_PAYLOAD_INTO(__a64_load_value, (BASE), (INDEX), (AUX), (IMM), 0, __a64_load_value, __a64_load_tag); \
        } \
        if (__a64_load_preserve || (WIDTH) == ARM64_WIDTH_64) \
            ARM64_SIM_L_WRITE_REG_PTR_TAG((DST), (void *)(long)__a64_load_value, __a64_load_tag); \
        else ARM64_SIM_L_WRITE_REG_WIDTH((DST), __a64_load_value, (WIDTH)); \
        if (!__a64_load_fault) ARM64_SIM_L_MEM_POST((BASE), (AUX), (IMM)); \
    } while (0)

int main(void){unsigned cases=0;unsigned widths[]={1,2,4,8};__u64 values[]={0,1,255,256,65535,65536,0xffffffffULL,0x100000000ULL,0x8000000000000000ULL,UINT64_MAX};
for(unsigned i=0;i<31;i++){__a64_cells[i]=&state.regs[i];__a64_tag_cells[i]=&state.tags[i];}
for(unsigned wi=0;wi<4;wi++)for(unsigned dst=0;dst<33;dst++)for(tag=0;tag<16;tag++)for(fault=0;fault<2;fault++)for(unsigned vi=0;vi<10;vi++){
 memset(&state,0x5a,sizeof(state));state.events=state.reads=state.releases=0;value=values[vi];payload=values[9-vi];struct state initial=state;
 before(31,dst,0,0,0,0,widths[wi]);struct state expected=state;state=initial;
 after(31,dst,0,0,0,0,widths[wi]);if(memcmp(&state,&expected,sizeof(state))){fprintf(stderr,"mismatch w=%u dst=%u tag=%u fault=%u vi=%u\n",widths[wi],dst,tag,fault,vi);return 1;}cases++;
}printf("%u full-width load routing cases passed: widths, destinations, tags, faults, payloads, reads, writeback and release effects\n",cases);}
