/* Verifier-shaping memory lowering in the x86 inline binding scope. */
/* Called only for a decoded load carrying the linker's GPR recovery entry.
 * Preserve typed reads; a scalar read has the same zero-on-fault helper result.
 * A fault clears the entire destination, including for partial-register MOVs. */
static __always_inline __attribute__((nodebug)) int
x86_sim_inline_scalar_fault_load(const struct x86_sim_inline_bindings *__x86_bind,
    __u8 dst, __u8 base, __u8 memory_width, __u8 write_width, __u8 shift,
    __u8 sign_extend, __u32 aux, __s64 displacement)
{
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
    return x86_sim_inline_scalar_fault_load(__x86_bind, dst, base,
        memory_width, write_width, shift, sign_extend, aux, displacement);
}

#if defined(__bpf__) || defined(__BPF__)
/* Pass 4: fuse the scalar-to-map byte loop without changing its count,
 * per-byte recovered read, write order, or zero-byte exit. */
static __always_inline __u64
x86_sim_bpf_copy_scalar8(void *destination, __u64 source, __u64 bound)
{
    /* Numeric positions retain the native unsigned range in chunks within the numeric iterator range.
     * Each chunk ends at its requested length; the final byte returns before
     * iterator exhaustion, including the first recovered zero byte. */
    __u64 base = 0;
    while (base < bound) {
        __u64 remaining = bound - base;
        int length = remaining > (1U << 23) ? (1U << 23) : (int)remaining;
        int index;
        bpf_for(index, 0, length) {
            __u64 offset = base + (__u32)index;
            __u8 value = 0;
            bpf_probe_read_kernel(&value, sizeof(value), (const void *)(source + offset));
            *(volatile __u8 *)((__u8 *)destination + offset) = value;
            __u64 count = offset + 1;
            if (!value || count == bound)
                return (count << 8) | value;
        }
        base += (__u32)length;
    }
    return 0;
}
/* Native mask and nonzero control flow establish the iterator's signed count.
 * Each step preserves the recovered read, store, and early zero-byte exit. */
static __always_inline __u64
x86_sim_bpf_copy_scalar8_iter(void *destination, __u64 source, __u32 bound)
{
    struct bpf_iter_num iterator;
    __u8 value = 0;
    __u32 count = bound;
    bpf_iter_num_new(&iterator, 0, bound);
    for (;;) {
        int *next = bpf_iter_num_next(&iterator);
        if (!next)
            break;
        __u32 index = *next;
        /* Preserve the macro's unsigned range without its boolean merge. */
        if (index >= bound)
            break;
        bpf_probe_read_kernel(&value, sizeof(value), (const void *)(source + index));
        *(volatile __u8 *)((__u8 *)destination + index) = value;
        if (!value) {
            count = index + 1U;
            break;
        }
    }
    bpf_iter_num_destroy(&iterator);
    return ((__u64)count << 8) | value;
}
#endif
