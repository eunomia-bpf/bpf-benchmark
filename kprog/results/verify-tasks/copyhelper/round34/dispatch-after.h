#define ARM64_SIM_L_MEM_READ_INTO(OUTPUT, BASE, INDEX, AUX, IMM, EXTRA, WIDTH) \
    do { \
        __s64 __a64_memory_off; \
        ARM64_SIM_L_MEM_BASE_OFF_INTO(__a64_memory_off, (AUX), (INDEX), (IMM)); \
        __a64_memory_off += (EXTRA); \
        __u8 __a64_memory_tag; \
        ARM64_SIM_L_REG_TAG_INTO(__a64_memory_tag, (BASE)); \
        __u64 __a64_memory_value; \
        if (__a64_sim_is_xdp && __a64_memory_tag == ARM64_SIM_TAG_ABI) { \
            ARM64_SIM_L_XDP_READ_INTO(__a64_memory_value, (BASE), __a64_memory_off, (WIDTH)); \
        } else if (__a64_sim_abi_kind == KPROG_ABI_KIND_SKB && __a64_memory_tag == ARM64_SIM_TAG_ABI) { \
            ARM64_SIM_L_SKB_READ_INTO(__a64_memory_value, (BASE), __a64_memory_off, (WIDTH)); \
        } else { \
            __u8 __a64_memory_source; \
            KPROG_ARM64_MEM_READ_SRC_INTO(__a64_memory_source, (BASE) == ARM64_SP, __a64_memory_tag, (WIDTH)); \
            ARM64_SIM_L_MEM_READ_ADDRESS_INTO(__a64_memory_value, (BASE), __a64_memory_off, (WIDTH), __a64_memory_tag, __a64_memory_source); \
        } \
        (OUTPUT) = __a64_memory_value; \
    } while (0)
