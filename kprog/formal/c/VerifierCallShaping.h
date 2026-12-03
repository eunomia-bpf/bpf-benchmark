/* Pass 5: native call continuations and whole-word tag representations. */

#if defined(ARM64_SIM_LOCAL_BPF_H) && !defined(KPROG_ARM64_CALL_SHAPING_H)
#define KPROG_ARM64_CALL_SHAPING_H
/* Packed tag words retain verifier-known bits across field updates. */
typedef __u64 arm64_sim_tag_word __attribute__((may_alias));
#define ARM64_SIM_TAG_STORAGE_BYTES(CAPACITY) ((KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)+7U)&~7U)
#define ARM64_SIM_L_TAG_WORD_PTR(INDEX) ((arm64_sim_tag_word *)(void *)&__a64_stack_tag[(__u64)(INDEX)&~7ULL])
#define ARM64_SIM_L_TAG_GET_INTO(OUTPUT, INDEX) \
    do { __u64 __ti=(INDEX); (OUTPUT)=(__u8)(*ARM64_SIM_L_TAG_WORD_PTR(__ti) >> ((__ti&7U)*8U)); } while (0)
#define ARM64_SIM_L_TAG_GET(INDEX) \
    ({ __u8 __a64_tag_result; ARM64_SIM_L_TAG_GET_INTO(__a64_tag_result, (INDEX)); __a64_tag_result; })
#define ARM64_SIM_L_TAG_SET(INDEX, TAG) do { __u64 __ti=(INDEX); __u32 __ts=(__ti&7U)*8U; volatile arm64_sim_tag_word *__tp=ARM64_SIM_L_TAG_WORD_PTR(__ti); __u64 __tv=*__tp; *__tp=(__tv&~(255ULL<<__ts))|((__u64)(__u8)(TAG)<<__ts); } while (0)
#define ARM64_SIM_A64_LINK(RETURN_ADDR)                                     \
	do {                                                               \
		__a64_lr = (RETURN_ADDR);                                  \
		ARM64_SIM_A64_ADR(ARM64_X30, __a64_lr);                  \
	} while (0)

#define ARM64_SIM_A64_CALL(LABEL, RETURN_ADDR)                              \
	do {                                                               \
		ARM64_SIM_A64_LINK(RETURN_ADDR);                           \
		goto LABEL;                                                \
	} while (0)

#define ARM64_SIM_A64_RET_TO(REG, CASES)                                    \
	do {                                                               \
		__a64_lr = ARM64_SIM_L_READ_REG_RAW(REG);                      \
		if (__a64_lr || ARM64_SIM_L_REG_TAG(REG) != ARM64_SIM_TAG_RETURN) {\
			if (ARM64_SIM_L_REG_TAG(REG) != ARM64_SIM_TAG_CODE) { \
				ARM64_SIM_L_REJECT_PC();                         \
			} else switch (__a64_lr) {                               \
			CASES                                                   \
			default: ARM64_SIM_L_REJECT_PC(); break;          \
			}                                                 \
		}                                                          \
		ARM64_SIM_RET();                                          \
	} while (0)

#define ARM64_SIM_A64_RET_REG(REG) ARM64_SIM_A64_RET_TO((REG), ARM64_SIM_RETURN_CASES)
#define ARM64_SIM_A64_RET() ARM64_SIM_A64_RET_REG(ARM64_X30)

#endif

#if defined(X86_SIM_LOCAL_BPF_H) && !defined(KPROG_X86_CALL_SHAPING_H)
#define KPROG_X86_CALL_SHAPING_H
#define X86_SIM_X86_RET()                                                  \
	do {                                                               \
        if (__x86_rsp.ptr != (void *)0) X86_SIM_L_ARCHITECTURAL_FAULT(); \
		return (__u32)X86_SIM_L_READ_REG(X86_RAX);                 \
	} while (0)

/* The pushed return address keeps a local CODE-tagged representative next to
 * its bytes in the private stack arena. The stock verifier gives every read of
 * the arena an unknown scalar, so a return dispatch that reads only the bytes
 * keeps its invalid-target arm reachable. Any overwrite or partial write of the
 * word erases the representative through X86_SIM_L_STACK_WRITE and the other
 * stack-value erasers, and the return then reads the bytes as before. */
#define X86_SIM_L_CALL_PUSH(RETURN_ADDR)                                   	do {                                                               		__u64 __x86_call_return = (__u64)(RETURN_ADDR);            		__x86_rsp.ptr = KPROG_PTR_ADD64_BITS(__x86_rsp.ptr, -8);   		X86_SIM_L_STACK_WRITE((__s64)(long)__x86_rsp.ptr, X86_WIDTH_64,				      __x86_call_return);                 		X86_SIM_L_STACK_VALUES_SAVE(                               			X86_SIM_L_STACK_INDEX((__s64)(long)__x86_rsp.ptr), 			X86_WIDTH_64, (void *)(long)__x86_call_return,     			X86_SIM_TAG_CODE);                                 	} while (0)

#define X86_SIM_L_RET_POP()                                                	do {                                                               		__x86_sim_ret_addr = X86_SIM_L_STACK_READ(                 			(__s64)(long)__x86_rsp.ptr, X86_WIDTH_64);         		struct x86_sim_stack_value __x86_ret_value =               			X86_SIM_L_STACK_VALUES_READ(                       				X86_SIM_L_STACK_INDEX((__s64)(long)__x86_rsp.ptr),				X86_WIDTH_64);                             		if (__x86_ret_value.tag == X86_SIM_TAG_CODE)               			__x86_sim_ret_addr = (__u64)(long)__x86_ret_value.pointer;		__x86_rsp.ptr = KPROG_PTR_ADD64_BITS(__x86_rsp.ptr, +8);   		X86_SIM_L_STACK_RELEASE((__s64)(long)__x86_rsp.ptr - 8);   	} while (0)

#define X86_SIM_X86_CALL(LABEL, RETURN_ADDR)                               	do {                                                               		X86_SIM_L_CALL_PUSH(RETURN_ADDR);                          		goto LABEL;                                               	} while (0)

/* Code addresses use linked-code offsets, in a namespace distinct from helper
 * numbers. MOV/CMOV preserve this representation through ordinary 64-bit copies. */
#define X86_SIM_X86_CODE_ADDRESS(DST, ADDRESS)                              \
	X86_SIM_L_WRITE_REG_PTR_TAG((DST), (void *)(long)(ADDRESS), X86_SIM_TAG_CODE)

#define X86_SIM_X86_SUB_RET(DISPATCH_LABEL)                                	do {                                                               		X86_SIM_L_RET_POP();                                       		goto DISPATCH_LABEL;                                      	} while (0)

#endif
