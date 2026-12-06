#define X86_SIM_L_EXEC_MOV_LOAD(OP, DST, SRC, FLAGS, AUX, IMM)              \
	do { \
        if (X86_SIM_L_READ_RECOVERY_MEM(SRC, DST, (AUX), x86_simm(IMM))) break; \
        X86_SIM_L_MOV_LOAD_SELECTORS(OP, SRC, FLAGS, AUX); \
		__s64 __x86_l_disp = X86_SIM_L_MEM_OFFSET((AUX), x86_simm(IMM));\
        __s64 __x86_l_meta_disp=__x86_l_disp; \
		void *__x86_l_base_ptr = (void *)0;                      \
		__u64 __x86_l_value = 0;                                 \
		struct x86_sim_stack_value __x86_mv_write = {0};         \
		__u8 __x86_mv_write_pointer = 0;                        \
		if (KPROG_X86_REG_PRESENT(SRC))                          \
			__x86_l_base_ptr = X86_SIM_L_READ_REG_PTR(SRC);   \
		if (X86_SIM_L_REG_TAG(SRC) != X86_SIM_TAG_ABI)           \
			X86_SIM_L_BARRIER_VAR(__x86_l_disp);              \
		void *__x86_l_addr = KPROG_X86_REG_PRESENT(SRC) ?         \
			KPROG_PTR_ADD64_BITS(__x86_l_base_ptr, __x86_l_disp) :         \
			(void *)(unsigned long)__x86_l_disp;              \
		if (__x86_sim_abi_kind == KPROG_ABI_KIND_SKB &&          \
		    X86_SIM_L_REG_TAG(SRC) == X86_SIM_TAG_ABI) {        \
			X86_SIM_L_SKB_READ_INTO(__x86_l_value, (SRC),             \
				__x86_l_disp,__x86_l_mem_width);              \
			if (__x86_l_arm == KPROG_X86_MOV_LOAD_ARM_ABI_PTR) { \
				__u8 __x86_skb_tag; \
            KPROG_ABI_LOAD_TAG_INTO(__x86_skb_tag,         \
				 KPROG_ABI_KIND_SKB,X86_SIM_L_SKB_OFFSET((SRC),__x86_l_disp), \
				 X86_SIM_TAG_SCALAR,X86_SIM_TAG_PACKET,X86_SIM_TAG_PACKET_END); \
				__x86_l_write_width = X86_WIDTH_64;       \
				__x86_mv_write_pointer = (DST) != X86_RSP; \
				__x86_mv_write.pointer = (void *)(long)__x86_l_value; \
				__x86_mv_write.tag = __x86_skb_tag;      \
			} else {                                            \
				if ((OP)==X86_OP_MOVSX_LOAD)                  \
				 __x86_l_value=x86_sign_extend(__x86_l_value,__x86_l_mem_width); \
			}                                                  \
		} else if (X86_SIM_L_LIVE_XDP() &&                               \
		    X86_SIM_L_REG_TAG(SRC) == X86_SIM_TAG_ABI) {          \
			__u64 __x86_xdp_value; \
            X86_SIM_L_XDP_READ_INTO(__x86_xdp_value,        \
				__x86_l_base_ptr, __x86_l_disp,             \
				__x86_l_mem_width);                        \
			__u8 __x86_xdp_tag; \
            KPROG_ABI_LOAD_TAG_INTO(__x86_xdp_tag,           \
				KPROG_ABI_KIND_XDP, X86_SIM_L_XDP_OFFSET(  \
					__x86_l_base_ptr, __x86_l_disp),    \
				X86_SIM_TAG_SCALAR, X86_SIM_TAG_PACKET,     \
				X86_SIM_TAG_PACKET_END);                   \
			__x86_l_value = __x86_xdp_value;                 \
			__x86_l_write_width = X86_WIDTH_64;              \
			__x86_mv_write_pointer = (DST) != X86_RSP;       \
			__x86_mv_write.pointer = (void *)(long)__x86_xdp_value; \
			__x86_mv_write.tag = __x86_xdp_tag;              \
		} else switch (X86_SIM_L_MEM_READ_SRC(SRC, __x86_l_mem_width)) {\
		case KPROG_X86_MEM_SRC_STACK:                            \
			__x86_l_value = X86_SIM_L_STACK_READ(             \
				(__s64)(long)__x86_l_base_ptr + __x86_l_disp,\
				__x86_l_mem_width);                       \
			if ((OP) == X86_OP_MOVSX_LOAD)                    \
				__x86_l_value = x86_sign_extend(           \
					__x86_l_value, __x86_l_mem_width);  \
            if (X86_SIM_L_SOURCE_SCALAR_WORD() && (OP)==X86_OP_MOV_LOAD && \
                __x86_l_mem_width==X86_WIDTH_64 && __x86_l_write_width==X86_WIDTH_64 && (DST)!=X86_RSP) { \
                X86_SIM_L_STACK_SCALAR_RESTORE_INTO(__x86_l_value, \
                    X86_SIM_L_STACK_INDEX((__s64)(long)__x86_l_base_ptr+__x86_l_meta_disp)); \
                break; \
            } \
            struct x86_sim_stack_value __x86_mv_saved=X86_SIM_L_STACK_VALUES_READ( \
                X86_SIM_L_STACK_INDEX((__s64)(long)__x86_l_base_ptr+__x86_l_meta_disp),__x86_l_mem_width); \
            if ((OP)==X86_OP_MOV_LOAD && __x86_l_write_width==X86_WIDTH_64 && \
                __x86_mv_saved.tag!=X86_SIM_TAG_SCALAR && (DST)!=X86_RSP) { \
                __x86_mv_write_pointer = 1; \
                __x86_mv_write = __x86_mv_saved; \
            } \
            X86_SIM_L_SAVED_NARROW_INTO(__x86_l_value, __x86_mv_saved, OP, __x86_l_mem_width); \
            break;                                           \
		case KPROG_X86_MEM_SRC_ABI_PTR_LOAD:                     \
			if (__x86_l_arm != KPROG_X86_MOV_LOAD_ARM_ABI_PTR) {\
				if (X86_MEM_AUX_INDEX(AUX) == X86_REG_NONE) \
					__x86_l_value = X86_SIM_L_FIXED_LOAD_RAW( \
						__x86_l_base_ptr, x86_simm(IMM), __x86_l_mem_width, X86_SIM_TAG_ABI); \
				else                                      \
					X86_SIM_L_NATIVE_DATA_LOAD_TAGGED_INTO(__x86_l_value,  \
					__x86_l_base_ptr, __x86_l_disp, __x86_l_mem_width, X86_SIM_L_REG_TAG(SRC)); \
				break;                                    \
			}                                                 \
			__u8 __x86_l_ptr_tag; \
            KPROG_ABI_LOAD_TAG_INTO(__x86_l_ptr_tag,        \
				__x86_sim_abi_kind, __x86_l_disp,          \
				X86_SIM_TAG_SCALAR, X86_SIM_TAG_PACKET,    \
				X86_SIM_TAG_PACKET_END);                   \
			void *__x86_l_ptr_value;                            \
			if (X86_MEM_AUX_INDEX(AUX) == X86_REG_NONE)          \
				__x86_l_ptr_value = (void *)(long)X86_SIM_L_FIXED_LOAD_RAW( \
					__x86_l_base_ptr, x86_simm(IMM), __x86_l_mem_width, X86_SIM_TAG_ABI); \
			else __x86_l_ptr_value = (void *)(long)X86_SIM_L_FIXED_LOAD_RAW( \
				__x86_l_base_ptr, __x86_l_disp, __x86_l_mem_width, X86_SIM_TAG_ABI); \
			__x86_l_value = (__u64)(long)__x86_l_ptr_value; \
			__x86_l_write_width = X86_WIDTH_64;              \
			__x86_mv_write_pointer = (DST) != X86_RSP;       \
			__x86_mv_write.pointer = __x86_l_ptr_value;      \
			__x86_mv_write.tag = __x86_l_ptr_tag;            \
			break;                                           \
		default:                                                 \
			if (X86_MEM_AUX_INDEX(AUX) == X86_REG_NONE)       \
				X86_SIM_L_FIXED_LOAD_TAGGED_INTO(__x86_l_value, \
					__x86_l_base_ptr,x86_simm(IMM),__x86_l_mem_width,X86_SIM_L_REG_TAG(SRC)); \
			else                                             \
				X86_SIM_L_NATIVE_DATA_LOAD_TAGGED_INTO(__x86_l_value,  \
					__x86_l_base_ptr, __x86_l_disp, __x86_l_mem_width, X86_SIM_L_REG_TAG(SRC)); \
			if ((OP) == X86_OP_MOVSX_LOAD)                    \
				__x86_l_value = x86_sign_extend(           \
					__x86_l_value, __x86_l_mem_width);  \
            struct x86_sim_stack_value __x86_mv_alias={0}; \
            if (X86_SIM_L_REG_TAG(SRC)==X86_SIM_TAG_STACK) \
                __x86_mv_alias=X86_SIM_L_STACK_VALUES_READ( \
                    X86_SIM_L_STACK_INDEX((__s64)(long)X86_SIM_L_REG_VALUE(SRC)+__x86_l_meta_disp),__x86_l_mem_width); \
            if ((OP)==X86_OP_MOV_LOAD && __x86_l_write_width==X86_WIDTH_64 && \
                __x86_mv_alias.tag!=X86_SIM_TAG_SCALAR && (DST)!=X86_RSP) { \
                __x86_mv_write_pointer = 1; \
                __x86_mv_write = __x86_mv_alias; \
            } \
            X86_SIM_L_SAVED_NARROW_INTO(__x86_l_value, __x86_mv_alias, OP, __x86_l_mem_width); \
            break;                                           \
		}                                                         \
		/* Resolve all addresses and saved facts before a possibly \
		 * overlapping destination (or RSP release) is changed. */ \
		if (__x86_mv_write_pointer)                             \
			X86_SIM_L_WRITE_REG_PTR_TAG((DST), __x86_mv_write.pointer, \
				__x86_mv_write.tag==X86_SIM_TAG_SPILLED_SCALAR ? X86_SIM_TAG_SCALAR : __x86_mv_write.tag); \
		else                                                     \
			X86_SIM_L_WRITE_REG_WIDTH((DST), __x86_l_value, __x86_l_write_width); \
	} while (0)
#define X86_SIM_L_SAVED_NARROW_INTO(VALUE, SAVED, OP, WIDTH) \
    do { if ((SAVED).tag>=X86_SIM_TAG_SPILLED_U8) { \
             (VALUE)=(__u64)(long)(SAVED).pointer; \
             if ((OP)==X86_OP_MOVSX_LOAD) (VALUE)=x86_sign_extend((VALUE), (WIDTH)); } } while (0)
