#define ARM64_SIM_L_MEMORY_TAG_TRANSFER(DST, DTAG, SRC, STAG, LEN, COPY) \
    do { \
        if ((DTAG) == ARM64_SIM_TAG_STACK) { \
            __u64 __a64_mt_dst = ARM64_SIM_L_STACK_INDEX(DST); \
            __u64 __a64_mt_len = (LEN); \
            for (__u64 __a64_mt_i = 0; __a64_mt_i < __a64_mt_len;) { \
                __u64 __a64_mt_at = __a64_mt_dst + __a64_mt_i; \
                if (!__a64_mt_i || !(__a64_mt_at & 7U)) { \
                    __u8 __a64_mt_tag = ARM64_SIM_TAG_SCALAR; \
                    if ((COPY) && (STAG) == ARM64_SIM_TAG_STACK && \
                        (__s64)(SRC)+(__s64)__a64_mt_i>=ARM64_SIM_L_STACK_SP() && \
                        (__s64)(DST)+(__s64)__a64_mt_i>=ARM64_SIM_L_STACK_SP() && \
                        !(__a64_mt_at & 7U) && __a64_mt_len - __a64_mt_i >= 8U) { \
                        __u64 __a64_mt_src = ARM64_SIM_L_STACK_INDEX(SRC) + __a64_mt_i; \
                        if (!(__a64_mt_src & 7U)) { \
                            ARM64_SIM_L_TAG_GET_INTO(__a64_mt_tag, __a64_mt_src >> 3); \
                            if (__a64_mt_tag == ARM64_SIM_TAG_STACK || __a64_mt_tag == ARM64_SIM_TAG_RETURN) \
                                ARM64_SIM_L_STACK_PAYLOAD_STORE(__a64_mt_at >> 3, ARM64_SIM_L_STACK_PAYLOAD_LOAD(__a64_mt_src >> 3)); \
                            if (ARM64_SIM_L_STACK_POINTER_TAG(__a64_mt_tag) || __a64_mt_tag == ARM64_SIM_STACK_SAVED_SCALAR32) { \
                                __u64 __a64_mt_pointer; \
                                ARM64_SIM_L_STACK_POINTER_READ_INTO(__a64_mt_pointer, __a64_mt_src >> 3); \
                                ARM64_SIM_L_STACK_POINTER_SAVE(__a64_mt_at >> 3, __a64_mt_pointer); \
                            } \
                        } \
                    } \
                    ARM64_SIM_L_TAG_SET(__a64_mt_at >> 3, (__a64_mt_tag)); \
                } \
                __u64 __a64_mt_step = 8U - (__a64_mt_at & 7U); \
                if (__a64_mt_len - __a64_mt_i <= __a64_mt_step) \
                    break; \
                __a64_mt_i += __a64_mt_step; \
            } \
        } else { ARM64_SIM_L_SCALAR_STACK_ALIAS_WRITE(); } \
    } while (0)
