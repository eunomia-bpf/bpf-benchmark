#define ARM64_SIM_L_MEM_READ_DISPATCH_INTO(OUTPUT, BASE, OFF, WIDTH, SOURCE) \
    do { \
        __u64 __a64_mrd_value; \
        __u8 __a64_mrd_tag; ARM64_SIM_L_REG_TAG_INTO(__a64_mrd_tag, (BASE)); \
        if ((BASE) != ARM64_SIM_L_KNOWN_NONSTACK_BASE && ((BASE) == ARM64_SP || __a64_mrd_tag == ARM64_SIM_TAG_STACK)) { \
            __s64 __a64_mrd_base; \
            if (KPROG_ARM64_MEM_BASE_SRC((BASE) == ARM64_SP) == KPROG_ARM64_MEM_BASE_SRC_SP_REGISTER) \
                __a64_mrd_base = __a64_sp; \
            else { void *__a64_mrd_pointer; ARM64_SIM_L_READ_REG_PTR_INTO(__a64_mrd_pointer, (BASE)); \
                __a64_mrd_base = (__s64)(long)__a64_mrd_pointer; } \
            ARM64_SIM_L_STACK_READ_INTO(__a64_mrd_value, __a64_mrd_base + (OFF), (WIDTH)); \
        } else if ((BASE) != ARM64_SP && __a64_mrd_tag == ARM64_SIM_TAG_ABI && (WIDTH) == ARM64_WIDTH_64) { \
            void *__a64_mrd_pointer, *__a64_mrd_loaded; \
            ARM64_SIM_L_READ_REG_PTR_INTO(__a64_mrd_pointer, (BASE)); \
            ARM64_SIM_L_LOAD_PTR_AT_INTO(__a64_mrd_loaded, __a64_mrd_pointer, (OFF)); \
            __a64_mrd_value = (__u64)(long)__a64_mrd_loaded; \
        } else if ((BASE) != ARM64_SP && __a64_mrd_tag == ARM64_SIM_TAG_RELOC_ADDR && (WIDTH) == ARM64_WIDTH_64) { \
            if ((OFF) != 0) ARM64_SIM_L_UNSUPPORTED_OPCODE(); \
            void *__a64_mrd_pointer; ARM64_SIM_L_READ_REG_PTR_INTO(__a64_mrd_pointer, (BASE)); \
            __a64_mrd_value = (__u64)(long)__a64_mrd_pointer; \
        } else { \
            void *__a64_mrd_pointer; ARM64_SIM_L_READ_REG_PTR_INTO(__a64_mrd_pointer, (BASE)); \
            KPROG_ARM64_LOAD_BYTES_OFFSET_INTO(__a64_mrd_value, __a64_mrd_pointer, (OFF), (WIDTH)); \
        } \
        (OUTPUT) = __a64_mrd_value; \
    } while (0)
