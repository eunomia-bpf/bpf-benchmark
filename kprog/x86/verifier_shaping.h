/* Verifier-shaping memory lowering in the x86 inline binding scope. */
/* Called only for a decoded load carrying the linker's GPR recovery entry.
 * Preserve typed reads; a scalar read has the same zero-on-fault helper result.
 * A fault clears the entire destination, including for partial-register MOVs. */
static __always_inline __attribute__((nodebug)) int
x86_sim_inline_fault_load(const struct x86_sim_inline_bindings *__x86_bind,
    __u8 dst, __u8 base, __u8 memory_width, __u8 write_width, __u8 shift,
    __u8 sign_extend, __u32 aux, __s64 displacement)
{
    /* Pass 2: a STACK register already carries its native arena offset.
     * Keep that scalar through the existing read and lifetime observation. */
    if (base != X86_RSP && KPROG_X86_REG_PRESENT(base) &&
        X86_SIM_L_REG_TAG(base) == X86_SIM_TAG_STACK &&
        memory_width == X86_WIDTH_8 && write_width == X86_WIDTH_32 &&
        !shift && !sign_extend) {
        __s64 offset = (__s64)((__u64)(long)X86_SIM_L_REG_VALUE(base) +
            (__u64)X86_SIM_L_MEM_OFFSET(aux, displacement));
        __u64 value = X86_SIM_L_STACK_READ(offset, X86_WIDTH_8);
        X86_SIM_L_WRITE_REG_WIDTH(dst, value, X86_WIDTH_32);
        return 1;
    }
    if (base == X86_RSP || !KPROG_X86_REG_PRESENT(base) ||
        X86_SIM_L_REG_TAG(base) != X86_SIM_TAG_SCALAR)
        return 0;
    __u64 address = KPROG_X86_REG_PRESENT(base) ? X86_SIM_L_READ_REG(base) : 0;
    address += (__u64)X86_SIM_L_MEM_OFFSET(aux, displacement);
    __u64 value = 0;
    long error = bpf_probe_read_kernel(&value, memory_width, (const void *)address);
    if (!shift && (write_width == X86_WIDTH_32 || write_width == X86_WIDTH_64)) {
        /* The helper zeros its output on error. Both writes replace the
         * complete register, so the output already has the recovered value. */
        if (sign_extend) value = x86_sign_extend(value, memory_width);
        X86_SIM_L_WRITE_REG_WIDTH(dst, value, write_width);
    } else if (error) {
        X86_SIM_L_WRITE_REG_WIDTH(dst, 0, X86_WIDTH_64);
    } else {
        if (sign_extend) value = x86_sign_extend(value, memory_width);
        X86_SIM_L_WRITE_REG_WIDTH_SHIFT(dst, value, write_width, shift);
    }
    return 1;
}

#if defined(__bpf__) || defined(__BPF__)
/* Pass 2: dispatch once on the captured address tag. Each arm retains its
 * invalidation, physical store and released-byte observations in that order. */
#undef X86_SIM_L_STORE_ADDR_TAGGED_OFFSET
#define X86_SIM_L_STORE_ADDR_TAGGED_OFFSET(ADDR, WIDTH, VALUE, TAG, OFFSET) \
    do { \
        void *__x86_st_addr=(ADDR); const __u8 __x86_st_width=(WIDTH),__x86_st_tag=(TAG); \
        __u64 __x86_st_value=(VALUE); \
        if (__x86_st_tag==X86_SIM_TAG_STACK) { \
            X86_SIM_L_STACK_VALUES_ERASE(X86_SIM_L_STACK_INDEX(OFFSET),__x86_st_width); \
            KPROG_X86_MEM_STORE(__x86_st_addr,__x86_st_width,__x86_st_value); \
            __s64 __x86_st_off=(OFFSET); \
            if (__x86_st_off<X86_SIM_L_STACK_SP()) { _Pragma("unroll") \
                for (__u32 __x86_st_i=0; __x86_st_i<8U; ++__x86_st_i) \
                    if (__x86_st_i<X86_SIM_L_EFFECTIVE_WIDTH(__x86_st_width) && \
                        __x86_st_off+__x86_st_i<X86_SIM_L_STACK_SP()) \
                        ((__u8 *)__x86_st_addr)[__x86_st_i]=(__u8)X86_SIM_L_UNSPECIFIED(); \
            } \
        } else { \
            if (__x86_st_tag==X86_SIM_TAG_SCALAR) X86_SIM_L_STACK_VALUES_CLEAR(); \
            KPROG_X86_MEM_STORE(__x86_st_addr,__x86_st_width,__x86_st_value); \
        } \
    } while (0)

/* Pass 4: fuse the scalar-to-map byte loop without changing its count,
 * per-byte recovered read, write order, or zero-byte exit. */
static __always_inline __u64
x86_sim_bpf_copy_scalar8(void *destination, __u64 source, __u64 bound)
{
    __u64 index = 0;
    __u8 value = 0;
    while (index < bound) {
        bpf_probe_read_kernel(&value, sizeof(value), (const void *)(source + index));
        *(volatile __u8 *)((__u8 *)destination + index) = value;
        ++index;
        if (!value) break;
    }
    return (index << 8) | value;
}
/* Native mask and nonzero control flow establish the iterator's signed count.
 * Each step preserves the recovered read, store, and early zero-byte exit. */
static __always_inline __u64
x86_sim_bpf_copy_scalar8_iter(void *destination, __u64 source, __u32 bound)
{
    __u64 count = 0;
    __u8 value = 0;
    int index;
    bpf_for(index, 0, bound) {
        bpf_probe_read_kernel(&value, sizeof(value), (const void *)(source + (__u32)index));
        *(volatile __u8 *)((__u8 *)destination + (__u32)index) = value;
        count = (__u32)index + 1U;
        if (!value) break;
    }
    return (count << 8) | value;
}
#endif
