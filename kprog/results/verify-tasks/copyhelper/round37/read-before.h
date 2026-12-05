#define ARM64_SIM_L_MEM_READ_DISPATCH_INTO(OUTPUT, BASE, OFF, WIDTH, SOURCE) \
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
