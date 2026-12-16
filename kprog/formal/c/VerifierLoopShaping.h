/* Pass 4 runtime representations for the shared verifier-shaping stage.
 * ISA bindings retain native copy counts, access tags, exits and fault outcomes. */

#if defined(ARM64_SIM_LOCAL_BPF_H) && !defined(KPROG_ARM64_LOOP_SHAPING_H)
#define KPROG_ARM64_LOOP_SHAPING_H
#ifndef ARM64_SIM_L_READ_FAULT
#if defined(__bpf__) || defined(__BPF__)
struct arm64_sim_bpf_byte_span { __u8 byte[4095]; };
static __always_inline __u64 arm64_sim_bpf_probe_load_into(
    __u64 *value __attribute__((btf_decl_tag("arg:nonnull"))), __u64 base,
    __s64 displacement, __u8 width, struct arm64_sim_bpf_byte_span *dest);
/* The caller proves the length contract and the checker checks the complete
 * destination extent. Each byte retains its independent native fault choice. */
/* Immutable relocated bytes cannot alias a mutable map destination. Read the
 * native prefix once, after retaining each native recovered-read outcome. */
#ifndef ARM64_SIM_L_READONLY_COPY_LENGTH_INTO
#define ARM64_SIM_L_READONLY_COPY_LENGTH_INTO(OUTPUT, PTR) do { (OUTPUT) = 0; } while (0)
#endif
#define ARM64_SIM_L_COPY_READONLY8_INTO(HANDLED, RESULT, LIMIT, SOURCE, DEST) \
    do { \
        const __u8 *__a64_ro_src = ARM64_SIM_L_READ_REG_PTR(SOURCE); \
        __u32 __a64_ro_size; \
        ARM64_SIM_L_READONLY_COPY_LENGTH_INTO(__a64_ro_size, __a64_ro_src); \
        if (ARM64_SIM_L_REG_TAG(SOURCE) == ARM64_SIM_TAG_RODATA_ADDR && \
            ARM64_SIM_L_REG_TAG(DEST) == ARM64_SIM_TAG_MAP_VALUE && \
            __a64_ro_size) { \
            __u64 __a64_ro_limit = (LIMIT); \
            __u32 __a64_ro_count = 0; __u8 __a64_ro_byte = 0; \
            _Pragma("unroll") \
            for (__u32 __a64_ro_i = 0; __a64_ro_i < __a64_ro_size; ++__a64_ro_i) { \
                if (__a64_ro_i >= __a64_ro_limit) break; \
                __a64_ro_byte = ARM64_SIM_L_UNSPECIFIED() ? 0 : __a64_ro_src[__a64_ro_i]; \
                ++__a64_ro_count; \
                if (!__a64_ro_byte) break; \
            } \
            __u8 *__a64_ro_dst = ARM64_SIM_L_READ_REG_PTR(DEST); \
            __u32 __a64_ro_prefix = __a64_ro_count - (__a64_ro_count && !__a64_ro_byte); \
            if (__a64_ro_prefix) \
                bpf_probe_read_kernel(__a64_ro_dst, __a64_ro_prefix, __a64_ro_src); \
            if (__a64_ro_count && !__a64_ro_byte) __a64_ro_dst[__a64_ro_prefix] = 0; \
            (RESULT) = ((__u64)__a64_ro_count << 8) | __a64_ro_byte; \
            (HANDLED) = 1; \
        } \
    } while (0)
/* The numeric iterator is the sole loop-carried position. Publish the
 * native count and byte only at an exit, retaining each recovered read. */
static __always_inline __u64 arm64_sim_bpf_copy_scalar8(
    struct arm64_sim_bpf_byte_span *dest __attribute__((btf_decl_tag("arg:nonnull"))),
    __u64 source, __u64 bound, int scalar_address, int full_count)
{
    __u32 limit = (__u32)bound & 4095U;
    int next;
    /* A continuing byte and its derived count are dead at the backedge. */
    bpf_for(next, 0, limit) {
        /* The iterator covers exactly the native positions below limit. */
        __u32 cursor = (__u32)next;
        __u8 value = 0;
        if ((scalar_address && source + cursor < 4096ULL) || ARM64_SIM_L_UNSPECIFIED())
            value = 0;
        else
            bpf_probe_read_kernel(&value, sizeof(value), (const void *)(long)(source + cursor));
        dest->byte[cursor] = value;
        if (!value || cursor + 1U == limit) {
            __u32 count = (!value || full_count) ? cursor + 1U : 0;
            return ((__u64)count << 8) | value;
        }
    }
    return 0;
}
#define ARM64_SIM_L_COPY_SCALAR8_INTO(HANDLED, RESULT, BOUND, SOURCE, DEST) \
    do { \
        __u8 __a64_copy_stag, __a64_copy_dtag; \
        ARM64_SIM_L_REG_TAG_INTO(__a64_copy_stag, (SOURCE)); \
        ARM64_SIM_L_REG_TAG_INTO(__a64_copy_dtag, (DEST)); \
        __u64 __a64_copy_limit = ARM64_SIM_L_READ_REG(BOUND); \
        int __a64_copy_contract = __a64_copy_limit <= 4095ULL && \
            (__a64_copy_stag == ARM64_SIM_TAG_SCALAR || \
             (__a64_copy_stag == ARM64_SIM_TAG_ABI && __a64_sim_abi_kind == ARM64_SIM_ABI_KIND_RAW)) && \
            __a64_copy_dtag == ARM64_SIM_TAG_MAP_VALUE; \
        (HANDLED) = 0; \
        ARM64_SIM_L_COPY_READONLY8_INTO(HANDLED, RESULT, __a64_copy_limit, SOURCE, DEST); \
        if (!(HANDLED) && __a64_copy_contract) { \
            void *__a64_copy_dest; __u64 __a64_copy_source; \
            ARM64_SIM_L_READ_REG_PTR_INTO(__a64_copy_dest, (DEST)); \
            ARM64_SIM_L_READ_REG_RAW_INTO(__a64_copy_source, (SOURCE)); \
            (RESULT) = arm64_sim_bpf_copy_scalar8(__a64_copy_dest, __a64_copy_source, __a64_copy_limit, __a64_copy_stag == ARM64_SIM_TAG_SCALAR, 0); \
            (HANDLED) = 1; \
        } \
    } while (0)
#else
#define ARM64_SIM_L_COPY_SCALAR8_INTO(HANDLED, RESULT, BOUND, SOURCE, DEST) \
    do { (HANDLED) = 0; } while (0)
#endif
#else
#define ARM64_SIM_L_COPY_SCALAR8_INTO(HANDLED, RESULT, BOUND, SOURCE, DEST) \
    do { (HANDLED) = 0; } while (0)
#endif
#endif

#if defined(X86_SIM_LOCAL_BPF_H) && !defined(KPROG_X86_LOOP_SHAPING_H)
#define KPROG_X86_LOOP_SHAPING_H
#if defined(__bpf__) || defined(__BPF__)
struct x86_sim_bpf_byte_span { __u8 byte[4096]; };
/* Pass 2 proves the native count; each byte uses the same recovered load.
 * The helper clears the byte on error. Keep the native first-zero exit and
 * the stock numeric iterator with the same native induction values. */
static __attribute__((always_inline)) inline __u64 x86_sim_bpf_copy_bytes(
    struct x86_sim_bpf_byte_span *dest, __u64 source, __u64 bound)
{
    __u32 limit = (__u32)bound & 8191U;
    if (limit > 4096U)
        limit = 4096U;
    struct bpf_iter_num iterator __attribute__((aligned(8),
        cleanup(bpf_iter_num_destroy)));
    bpf_iter_num_new(&iterator, 0, limit);
    (void)bpf_iter_num_destroy;
    for (;;) {
        int *next = bpf_iter_num_next(&iterator);
        if (!next)
            break;
        /* limit <= 4095: one unsigned interval is exactly the macro's
         * signed nonnegative test followed by its unsigned upper test.
         * A negative position converts above limit. */
        __u32 position = (__u32)*next;
        if (position >= limit)
            break;
        /* Pass 2 proves limit <= 4095; the mask preserves every position.
         * Count and byte are published only on an exit, so the iterator
         * is the sole loop-carried position. */
        __u32 cursor = (__u32)position & 4095U;
        __u8 value = 0;
        (void)bpf_probe_read_kernel(&value, sizeof(value),
            (const void *)(long)(source + cursor));
        ((volatile __u8 *)dest->byte)[cursor] = value;
        if (!value || cursor + 1U == limit)
            return ((__u64)(cursor + 1U) << 8) | value;
    }
    return 0;
}
/* Materialize unresolved private metadata across fused copies without
 * changing the tag values available to specialization. */
#if defined(X86_SIM_STACK_VALUE_WORDS) && defined(KPROG_X86_COPY_TAG_STORAGE)
#define X86_SIM_L_COPY_TAG_STORAGE() \
    do { \
        _Pragma("unroll") \
        for (__u32 __x86_tag_word = 0; __x86_tag_word < X86_SIM_L_SV_TAGWORDS; ++__x86_tag_word) \
            if (!__builtin_constant_p(X86_SIM_L_SV_TAGWORD(__x86_tag_word))) \
                asm volatile("" : "+m"(X86_SIM_L_SV_TAGWORD(__x86_tag_word))); \
    } while (0)
#else
#define X86_SIM_L_COPY_TAG_STORAGE() do { } while (0)
#endif
#define X86_SIM_L_COPY_SCALAR8_INTO(HANDLED, RESULT, BOUND, SOURCE, DEST) \
    do { \
        __u64 __x86_copy_limit = (BOUND) & 8191ULL; \
        int __x86_copy_contract = \
            (X86_SIM_L_REG_TAG(SOURCE) == X86_SIM_TAG_SCALAR || \
             X86_SIM_L_REG_TAG(SOURCE) == X86_SIM_TAG_MAP_VALUE || \
             X86_SIM_L_REG_TAG(SOURCE) == X86_SIM_TAG_RODATA) && \
            X86_SIM_L_REG_TAG(DEST) == X86_SIM_TAG_MAP_VALUE; \
        (HANDLED) = 0; \
        if (__x86_copy_contract) { \
            X86_SIM_L_COPY_TAG_STORAGE(); \
            (RESULT) = x86_sim_bpf_copy_bytes(X86_SIM_L_READ_REG_PTR(DEST), \
                X86_SIM_L_READ_REG(SOURCE), __x86_copy_limit); \
            X86_SIM_L_COPY_TAG_STORAGE(); \
            (HANDLED) = 1; \
        } \
    } while (0)
#else
#define X86_SIM_L_COPY_SCALAR8_INTO(HANDLED, RESULT, BOUND, SOURCE, DEST) \
    do { (HANDLED) = 0; } while (0)
#endif

/* REP advances raw register cells: stack tags retain entry-relative offsets. */
/* REP STOS in the native ABI's clear-DF profile uses the full RCX count. */
#define X86_SIM_L_EXEC_REP_STOS(WIDTH)                                    \
    do {                                                                 \
        __u8 __x86_stos_width = X86_SIM_L_EFFECTIVE_WIDTH(WIDTH);           \
        __u64 __x86_stos_count = X86_SIM_L_READ_REG(X86_RCX);              \
        __u64 __x86_stos_value = X86_SIM_L_READ_REG(X86_RAX);              \
        void *__x86_stos_cell = X86_SIM_L_REG_VALUE(X86_RDI);              \
        void *__x86_stos_dst = X86_SIM_L_READ_REG_PTR(X86_RDI);            \
        __u8 __x86_stos_tag = X86_SIM_L_REG_TAG(X86_RDI);                  \
        for (__u64 __x86_stos_i = 0; __x86_stos_i < __x86_stos_count;       \
             ++__x86_stos_i)                                             \
            X86_SIM_L_STORE_ADDR_TAGGED_OFFSET(                          \
                KPROG_PTR_ADD64_BITS(__x86_stos_dst,                       \
                    __x86_stos_i * __x86_stos_width),                     \
                __x86_stos_width, __x86_stos_value, __x86_stos_tag,         \
                (__s64)(long)__x86_stos_cell +                            \
                    __x86_stos_i * __x86_stos_width);                     \
        X86_SIM_L_WRITE_REG_PTR_TAG(X86_RDI,                              \
            KPROG_PTR_ADD64_BITS(__x86_stos_cell,                          \
                __x86_stos_count * __x86_stos_width), __x86_stos_tag);      \
        X86_SIM_L_WRITE_REG_WIDTH(X86_RCX, 0, X86_WIDTH_64);               \
    } while (0)

#define X86_SIM_L_REP_MOVS_ONE(WIDTH, INDEX)                                \
	do {                                                               \
		if (__x86_l_i == (INDEX) && __x86_l_i < __x86_l_count) {  \
			void *__x86_l_src_addr = KPROG_PTR_ADD64_BITS(__x86_l_src_ptr,\
				(__x86_l_i * (WIDTH)));                    \
			void *__x86_l_dst_addr = KPROG_PTR_ADD64_BITS(__x86_l_dst_ptr,\
				(__x86_l_i * (WIDTH)));                    \
			__u64 __x86_l_value; \
            X86_SIM_L_LOAD_ADDR_TAGGED_INTO(__x86_l_value,        \
				__x86_l_src_addr, (WIDTH), __x86_l_src_tag);              \
			X86_SIM_L_STORE_ADDR_TAGGED_OFFSET(__x86_l_dst_addr, (WIDTH), \
				__x86_l_value, __x86_l_dst_tag,                       \
				(__s64)(long)__x86_l_dst_cell + __x86_l_i * (WIDTH)); \
		}                                                         \
	} while (0)

#define X86_SIM_L_EXEC_REP_MOVS(FLAGS, IMM)                                  \
	do {                                                               \
		const __u8 __x86_l_width = KPROG_X86_REP_MOVS_WIDTH(FLAGS);    \
		__u64 __x86_l_count = X86_SIM_L_READ_REG(X86_RCX);                             \
		void *__x86_l_src_cell = X86_SIM_L_REG_VALUE(X86_RSI); \
		void *__x86_l_dst_cell = X86_SIM_L_REG_VALUE(X86_RDI); \
		void *__x86_l_src_ptr = X86_SIM_L_READ_REG_PTR(X86_RSI); \
		void *__x86_l_dst_ptr = X86_SIM_L_READ_REG_PTR(X86_RDI); \
		__u8 __x86_l_src_tag = X86_SIM_L_REG_TAG(X86_RSI);       \
		__u8 __x86_l_dst_tag = X86_SIM_L_REG_TAG(X86_RDI);       \
		__u64 __x86_l_i;                                         \
		for (__x86_l_i = 0; __x86_l_i < __x86_l_count; \
			__x86_l_i++) {                                           \
            int __x86_l_recovered; \
            X86_SIM_L_READ_RECOVERY_AT_INTO(__x86_l_recovered, X86_RSI, X86_RCX, \
                (__u64)(unsigned long)__x86_l_src_ptr + __x86_l_i * __x86_l_width); \
            if (__x86_l_recovered) { \
                __x86_l_count = __x86_l_i; break; \
            } \
			X86_SIM_L_REP_MOVS_ONE(__x86_l_width, __x86_l_i); \
        } \
		X86_SIM_L_WRITE_REG_PTR_TAG(X86_RSI,                     \
			KPROG_PTR_ADD64_BITS(__x86_l_src_cell, __x86_l_count * __x86_l_width),\
			__x86_l_src_tag);                                \
		X86_SIM_L_WRITE_REG_PTR_TAG(X86_RDI,                     \
			KPROG_PTR_ADD64_BITS(__x86_l_dst_cell, __x86_l_count * __x86_l_width),\
			__x86_l_dst_tag);                                \
		X86_SIM_L_WRITE_REG_WIDTH(X86_RCX, 0,                     \
			KPROG_X86_REP_MOVS_COUNT_WIDTH);                         \
	} while (0)

/* Copy/fill uses the exact native 64-bit count, without a simulator cap. */
#define X86_SIM_L_EXEC_CALL_MEM_STEP(IMM, OP_IS_COPY, OP_IS_REG)             \
	do {                                                               \
		void *__x86_l_dst_cell = X86_SIM_L_REG_VALUE(X86_RDI);      \
		void *__x86_l_dst_ptr = X86_SIM_L_READ_REG_PTR(X86_RDI);    \
		void *__x86_l_src_ptr = X86_SIM_L_READ_REG_PTR(X86_RSI);    \
		__u8 __x86_l_dst_tag = X86_SIM_L_REG_TAG(X86_RDI);          \
		__u8 __x86_l_src_tag = X86_SIM_L_REG_TAG(X86_RSI);          \
		__u64 __x86_l_value = X86_SIM_L_READ_REG(X86_RSI);          \
		__u64 __x86_l_count;                                      \
		__u64 __x86_l_i;                                          \
		if (KPROG_X86_CALLMEM_COUNT_SOURCE(OP_IS_REG) ==          \
		    KPROG_X86_CALLMEM_COUNT_REG)                          \
			__x86_l_count = X86_SIM_L_READ_REG(X86_RDX);       \
		else                                                     \
			__x86_l_count = (IMM);                            \
        if (KPROG_X86_CALLMEM_KIND(OP_IS_COPY) == KPROG_X86_CALLMEM_COPY && \
            __x86_l_count && __x86_l_src_tag == X86_SIM_TAG_SCALAR) \
            X86_SIM_L_ARCHITECTURAL_FAULT(); \
		for (__x86_l_i = 0; __x86_l_i < __x86_l_count;            \
		     __x86_l_i++) {                                      \
			__u64 __x86_l_byte;                               \
			if (KPROG_X86_CALLMEM_KIND(OP_IS_COPY) ==          \
			    KPROG_X86_CALLMEM_COPY)                      \
				X86_SIM_L_LOAD_ADDR_TAGGED_INTO(__x86_l_byte,        \
					KPROG_PTR_ADD64_BITS(             \
						__x86_l_src_ptr, __x86_l_i), \
					X86_WIDTH_8, __x86_l_src_tag);                    \
			else                                             \
				__x86_l_byte = __x86_l_value & 0xff;     \
			X86_SIM_L_STORE_ADDR_TAGGED_OFFSET(                      \
				KPROG_PTR_ADD64_BITS(__x86_l_dst_ptr,     \
						    __x86_l_i),          \
				X86_WIDTH_8, __x86_l_byte, __x86_l_dst_tag, \
				(__s64)(long)__x86_l_dst_cell + (__s64)__x86_l_i); \
		}                                                        \
		X86_SIM_L_WRITE_REG_PTR_TAG(X86_RAX, __x86_l_dst_cell,    \
					    __x86_l_dst_tag); \
		X86_SIM_L_STACK_VALUES_CALL_FRAME();                    \
		X86_SIM_L_HELPER_REGISTER_CLOBBERS();                    \
	} while (0)

#define X86_SIM_L_EXEC_CALL_MEMSET(IMM)                                     \
	X86_SIM_L_EXEC_CALL_MEM_STEP((IMM), 0U, 0U)

#define X86_SIM_L_EXEC_CALL_MEMSET_REG(IMM)                                 \
	X86_SIM_L_EXEC_CALL_MEM_STEP((IMM), 0U, 1U)

#define X86_SIM_L_EXEC_CALL_MEMCPY(IMM)                                     \
	X86_SIM_L_EXEC_CALL_MEM_STEP((IMM), 1U, 0U)

#define X86_SIM_L_EXEC_CALL_MEMCPY_REG(IMM)                                 \
	X86_SIM_L_EXEC_CALL_MEM_STEP((IMM), 1U, 1U)

#endif
