#define ARM64_SIM_L_MEM_WRITE_AT(BASE, OFF, WIDTH, VALUE, TAG) \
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
