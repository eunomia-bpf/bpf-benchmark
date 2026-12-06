#define X86_SIM_L_EXEC_CMOV_STEP(RHS_IS_MEM, DST, SRC, FLAGS, AUX, IMM)     \
	do { \
        if ((RHS_IS_MEM) && X86_SIM_L_READ_RECOVERY_MEM(SRC, DST, (AUX), KPROG_X86_CMOV_MEM_DISP(IMM))) break; \
		__u32 __x86_l_cc = (RHS_IS_MEM) ?                         \
			(__u32)KPROG_X86_CMOV_MEM_CONDITION(AUX) :        \
			(__u32)KPROG_X86_CMOV_CONDITION(AUX);             \
		const __u8 __x86_l_width = KPROG_X86_CMOV_WIDTH(FLAGS);         \
		__u8 __x86_l_cmw = (RHS_IS_MEM) ?                         \
			KPROG_X86_CMOV_MEM_WIDTH(AUX, FLAGS) : __x86_l_width; \
		__u64 __x86_l_value;                                      \
		if (RHS_IS_MEM) {                                        \
			__u64 __x86_l_mem_value =                         \
				X86_SIM_L_READ_MEM_VALUE((SRC), (AUX),    \
					KPROG_X86_CMOV_MEM_DISP(IMM), __x86_l_cmw, 0); \
			__x86_l_value = __x86_l_mem_value;                 \
		} else {                                                \
			__x86_l_value = X86_SIM_L_READ_REG(SRC);           \
		}                                                       \
		if (X86_SIM_L_EVAL_CC(__x86_l_cc)) {                      \
			__u8 __x86_l_wb = KPROG_X86_CMOV_WRITEBACK(       \
				__x86_l_width == X86_WIDTH_64);           \
			if (__x86_l_wb ==                                 \
			    KPROG_X86_CMOV_WRITEBACK_POINTER_TAG) {       \
				if (RHS_IS_MEM)                           \
					X86_SIM_L_WRITE_REG_WIDTH((DST), __x86_l_value, __x86_l_width); \
				else                                      \
					X86_SIM_L_WRITE_MOV_REG_PTR((DST), (SRC), \
						X86_SIM_L_REG_VALUE(SRC), \
						(SRC) == X86_RSP ? X86_SIM_TAG_STACK : X86_SIM_L_REG_TAG(SRC)); \
			}                                                \
			else                                              \
				X86_SIM_L_WRITE_REG_WIDTH((DST),          \
					__x86_l_value, __x86_l_width);    \
		} else if (__x86_l_width == X86_WIDTH_32) {                  \
			X86_SIM_L_WRITE_REG_WIDTH((DST),                         \
				X86_SIM_L_READ_REG(DST), X86_WIDTH_32);              \
		}                                                         \
	} while (0)

#define X86_SIM_L_EXEC_CMOV(DST, SRC, FLAGS, AUX)                           \
	X86_SIM_L_EXEC_CMOV_STEP(0U, (DST), (SRC), (FLAGS), (AUX), 0ULL)

#define X86_SIM_L_EXEC_CMOV_MEM(DST, SRC, FLAGS, AUX, IMM)                  \
	X86_SIM_L_EXEC_CMOV_STEP(1U, (DST), (SRC), (FLAGS), (AUX), (IMM))

