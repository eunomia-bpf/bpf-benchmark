/* Range and scalar-stack representation for the shared verifier-shaping stage.
 * ISA bindings retain the existing native values, flags and lifetime rules. */

#if defined(X86_SIM_LOCAL_BPF_H) && !defined(KPROG_X86_RANGE_SHAPING_H)
#define KPROG_X86_RANGE_SHAPING_H

/* A saved cell whose register held a scalar: its verifier range outlives the store. */
#define X86_SIM_TAG_SPILLED_SCALAR 9U
/* A saved cell whose first 1, 2 or 4 bytes were written by an immediate store:
 * the constant outlives the store for the load of the same width at the same address. */
#define X86_SIM_TAG_SPILLED_U8 10U
#define X86_SIM_TAG_SPILLED_U16 11U
#define X86_SIM_TAG_SPILLED_U32 12U
#ifndef X86_SIM_TAG_RODATA
#define X86_SIM_TAG_RODATA 13U
#endif
#define X86_SIM_L_SPILLED_NARROW_TAG(WIDTH) \
    ((WIDTH)==X86_WIDTH_8 ? X86_SIM_TAG_SPILLED_U8 : (WIDTH)==X86_WIDTH_16 ? X86_SIM_TAG_SPILLED_U16 : \
     (WIDTH)==X86_WIDTH_32 ? X86_SIM_TAG_SPILLED_U32 : X86_SIM_TAG_SCALAR)


/* Native bytes and pointer representatives keep distinct storage. A named
 * layout lets the compiler scalarize each ghost cell before lowering loops. */
struct x86_sim_stack_value { void *pointer; __u8 tag; };
#ifdef X86_SIM_STACK_VALUE_WORDS
#define X86_SIM_L_SV_PTR_NAME_(I) __x86_stack_value_ptr_##I
#define X86_SIM_L_SV_PTR(I) X86_SIM_L_SV_PTR_NAME_(I)
/* The B frame is 512 bytes. A cell keeps its pointer in one frame slot (a
 * volatile local is one spill/fill pair, which keeps the verifier type) and
 * its tag as one byte of a shared tag word, not two compiler-managed values
 * with copies at every join. Tag words are written whole. */
/* Eight four-bit saved tags occupy the low half of a 64-bit spill slot.
 * Full-width spills retain scalar facts across reloads; sibling tags in the
 * other eight-cell group remain independent. */
#ifdef KPROG_X86_SCALAR_CELL_STORAGE
#define X86_SIM_L_NIBBLE_GET(WORD, I) ((__u8)(((WORD) >> (((I) & 15U) * 4U)) & 15U))
#define X86_SIM_L_NIBBLE_SET(WORD, I, T) \
    do { __u64 __x86_nb_w = (WORD); \
         __x86_nb_w &= ~(15ULL << (((I) & 15U) * 4U)); \
         __x86_nb_w |= (__u64)((T) & 15U) << (((I) & 15U) * 4U); \
         (WORD) = __x86_nb_w; } while (0)
#ifdef X86_SIM_L_SV_DENSE_SLOTS
#define X86_SIM_L_SV_SLOT_(I) X86_SIM_L_SV_SLOT_##I
#define X86_SIM_L_SV_SLOT(I) X86_SIM_L_SV_SLOT_(I)
#else
#define X86_SIM_L_SV_SLOT(I) (I)
#define X86_SIM_L_SV_TAGWORDS ((KPROG_X86_STACK_WORDS(X86_SIM_STACK_BYTES) + 15U) / 16U)
#endif
#define X86_SIM_L_SV_TAGS_PER_WORD 16U
#define X86_SIM_L_SV_TAGWORD(K) (__x86_stack_value_tagw[(K)])
#define X86_SIM_L_SV_TAG_GET(I) X86_SIM_L_NIBBLE_GET(X86_SIM_L_SV_TAGWORD(X86_SIM_L_SV_SLOT(I) >> 4), X86_SIM_L_SV_SLOT(I))
#define X86_SIM_L_SV_TAG_SET(I, T) X86_SIM_L_NIBBLE_SET(X86_SIM_L_SV_TAGWORD(X86_SIM_L_SV_SLOT(I) >> 4), X86_SIM_L_SV_SLOT(I), (T))
#else
#define X86_SIM_L_NIBBLE_GET(WORD, I) ((__u8)(((WORD) >> (((I) & 7U) * 4U)) & 15U))
#define X86_SIM_L_NIBBLE_SET(WORD, I, T) \
    do { __u64 __x86_nb_w = (WORD); \
         __x86_nb_w &= ~(15ULL << (((I) & 7U) * 4U)); \
         __x86_nb_w |= (__u64)((T) & 15U) << (((I) & 7U) * 4U); \
         (WORD) = __x86_nb_w; } while (0)
#define X86_SIM_L_SV_TAGWORDS ((KPROG_X86_STACK_WORDS(X86_SIM_STACK_BYTES) + 7U) / 8U)
#define X86_SIM_L_SV_TAGS_PER_WORD 8U
#define X86_SIM_L_SV_TAGWORD(K) (__x86_stack_value_tagw[(K)])
#define X86_SIM_L_SV_TAG_GET(I) X86_SIM_L_NIBBLE_GET(X86_SIM_L_SV_TAGWORD((I) >> 3), (I))
#define X86_SIM_L_SV_TAG_SET(I, T) X86_SIM_L_NIBBLE_SET(X86_SIM_L_SV_TAGWORD((I) >> 3), (I), (T))
#endif
typedef __u64 x86_sim_saved_tag_word;
#define X86_SIM_L_SV_DECLARE(I) void *volatile X86_SIM_L_SV_PTR(I)=0;
#define X86_SIM_L_DECLARE_STACK_VALUES() \
    x86_sim_saved_tag_word __x86_stack_value_tagw[X86_SIM_L_SV_TAGWORDS]={0}; \
    X86_SIM_STACK_VALUE_WORDS(X86_SIM_L_SV_DECLARE)
#define X86_SIM_L_SV_EACH(OP) X86_SIM_STACK_VALUE_WORDS(OP)
#else
#define X86_SIM_L_SV_TAG(I) __x86_stack_value_tags[(I)]
#define X86_SIM_L_SV_TAG_GET(I) X86_SIM_L_SV_TAG(I)
#define X86_SIM_L_SV_TAG_SET(I, T) do { X86_SIM_L_SV_TAG(I)=(T); } while (0)
#define X86_SIM_L_SV_PTR(I) __x86_stack_value_ptrs[(I)]
#define X86_SIM_L_DECLARE_STACK_VALUES() \
    __u8 __x86_stack_value_tags[KPROG_X86_STACK_WORDS(X86_SIM_STACK_BYTES)]={0}; \
    void *__x86_stack_value_ptrs[KPROG_X86_STACK_WORDS(X86_SIM_STACK_BYTES)]={0}
#define X86_SIM_L_SV_EACH(OP) \
    _Pragma("unroll") \
    for (__u32 __x86_sv_i=0; __x86_sv_i<KPROG_X86_STACK_WORDS(X86_SIM_STACK_BYTES); ++__x86_sv_i) { OP(__x86_sv_i) }
#endif
/* Pass 2: invalidation assigns the same empty cell for every incoming tag.
 * Scalar-tagged cells already have a zero representative. Assigning that
 * value again keeps their invariant without a separate tag-dispatch path. */
#define X86_SIM_L_SV_CLEAR_ONE(I) \
    do { X86_SIM_L_SV_TAG_SET(I, X86_SIM_TAG_SCALAR); \
         X86_SIM_L_SV_PTR(I)=0; } while(0);
#define X86_SIM_L_STACK_VALUES_CLEAR() do { X86_SIM_L_SV_EACH(X86_SIM_L_SV_CLEAR_ONE) } while(0)
/* The touched cells come from two scalars per site: the cell holding the
 * first byte (index >> 3) and the end of the range. Each cell then compares
 * its constant number with those two values, so no per-cell difference is
 * kept alive. Indexes and widths are stack offsets and byte counts, far from
 * the signed 64-bit limits; a wider count is clamped to the limit. */
#define X86_SIM_L_SV_ERASE_ONE(I) \
    do { if ((__s64)(I)==__x86_sv_first || ((__s64)(I)>__x86_sv_first && (__s64)(I)*8<__x86_sv_end)) \
             X86_SIM_L_SV_CLEAR_ONE(I) } while(0);
#define X86_SIM_L_SV_RANGE(INDEX, WIDTH) \
    __s64 __x86_sv_index=(__s64)(INDEX); __u64 __x86_sv_width=(WIDTH); \
    __s64 __x86_sv_first=__x86_sv_index>>3; \
    __s64 __x86_sv_end=__x86_sv_width>(1ULL<<40) ? 0x7fffffffffffffffLL : __x86_sv_index+(__s64)__x86_sv_width;
#define X86_SIM_L_STACK_VALUES_ERASE(INDEX, WIDTH) \
    do { X86_SIM_L_SV_RANGE(INDEX, X86_SIM_L_EFFECTIVE_WIDTH(WIDTH)) \
         X86_SIM_L_SV_EACH(X86_SIM_L_SV_ERASE_ONE) } while(0)
/* Helper lengths are byte counts, including zero, not u8 operand widths. */
#define X86_SIM_L_STACK_VALUES_ERASE_BYTES(INDEX, BYTES) \
    do { X86_SIM_L_SV_RANGE(INDEX, BYTES) \
         if (__x86_sv_width) { X86_SIM_L_SV_EACH(X86_SIM_L_SV_ERASE_ONE) } } while(0)
#ifndef X86_SIM_STACK_SAVED_SCALAR_PRESENT
#define X86_SIM_STACK_SAVED_SCALAR_PRESENT(INDEX) 1
#endif
#define X86_SIM_L_SV_SAVE_ONE(I) \
    do { if (__x86_sv_at==(__u64)(I)*8U) { \
        if (X86_SIM_STACK_SAVED_SCALAR_PRESENT(I) || __x86_sv_tag!=X86_SIM_TAG_SPILLED_SCALAR) { \
            X86_SIM_L_SV_PTR(I)=__x86_sv_pointer; \
            X86_SIM_L_SV_TAG_SET(I, __x86_sv_tag); } \
        else { \
            X86_SIM_L_SV_PTR(I)=(void *)0; \
            X86_SIM_L_SV_TAG_SET(I, X86_SIM_TAG_SCALAR); } } } while(0);
#define X86_SIM_L_SV_SAVE_U32_ONE(I) \
    do { if (__x86_sv_at==(__u64)(I)*8U && X86_SIM_STACK_SAVED_SCALAR_PRESENT(I)) { \
             X86_SIM_L_SV_PTR(I)=__x86_sv_pointer; \
             X86_SIM_L_SV_TAG_SET(I, X86_SIM_TAG_SPILLED_U32); } } while(0);
#define X86_SIM_L_STACK_VALUES_SAVE(INDEX, WIDTH, POINTER, TAG) \
    do { __u64 __x86_sv_at=(INDEX); __u8 __x86_sv_tag=(TAG); \
         if (__x86_sv_tag==X86_SIM_TAG_SCALAR) __x86_sv_tag=X86_SIM_TAG_SPILLED_SCALAR; \
         if ((__s64)__x86_sv_at-(__s64)X86_SIM_STACK_BYTES>=X86_SIM_L_STACK_SP()) { \
             if (X86_SIM_L_EFFECTIVE_WIDTH(WIDTH)==X86_WIDTH_64) { \
                 void *__x86_sv_pointer=(POINTER); X86_SIM_L_SV_EACH(X86_SIM_L_SV_SAVE_ONE) \
             } else if (X86_SIM_L_EFFECTIVE_WIDTH(WIDTH)==X86_WIDTH_32 && __x86_sv_tag==X86_SIM_TAG_SPILLED_SCALAR) { \
                 void *__x86_sv_pointer=(void *)(long)(__u64)(__u32)(__u64)(long)(POINTER); \
                 X86_SIM_L_SV_EACH(X86_SIM_L_SV_SAVE_U32_ONE) } } } while(0)
/* An immediate store of 1, 2 or 4 bytes keeps its constant in the cell. */
#define X86_SIM_L_STACK_VALUES_SAVE_IMM(INDEX, WIDTH, VALUE) \
    do { __u64 __x86_sv_at=(INDEX); __u8 __x86_sv_tag=X86_SIM_L_SPILLED_NARROW_TAG(X86_SIM_L_EFFECTIVE_WIDTH(WIDTH)); \
         if ((__s64)__x86_sv_at-(__s64)X86_SIM_STACK_BYTES>=X86_SIM_L_STACK_SP() && __x86_sv_tag!=X86_SIM_TAG_SCALAR) { \
             void *__x86_sv_pointer=(void *)(long)((__u64)(VALUE) & (~0ULL >> (64U - 8U * (__u32)X86_SIM_L_EFFECTIVE_WIDTH(WIDTH)))); X86_SIM_L_SV_EACH(X86_SIM_L_SV_SAVE_ONE) } } while(0)
/* A cell answers a read of the width it was written with: a narrow cell its own width, any other cell a 64-bit read. */
/* Full-width tags are the byte interval [1, SPILLED_U8). Unsigned
 * subtraction includes its lower bound in the same interval comparison. */
#define X86_SIM_L_SV_READ_ONE(I) \
    do { if (__x86_sv_at==(__u64)(I)*8U) { \
         __u8 __x86_sv_rd_tag=X86_SIM_L_SV_TAG_GET(I); \
         if (__x86_sv_narrow==X86_SIM_TAG_SCALAR ? \
             ((unsigned)__x86_sv_rd_tag-1U<X86_SIM_TAG_SPILLED_U8-1U || \
              __x86_sv_rd_tag==X86_SIM_TAG_RODATA) : \
             (__x86_sv_rd_tag==__x86_sv_narrow || __x86_sv_rd_tag==X86_SIM_TAG_SPILLED_U8-1U)) { \
             __x86_sv_result.tag=__x86_sv_rd_tag; \
             __x86_sv_result.pointer=X86_SIM_L_SV_PTR(I); } } } while(0);
#define X86_SIM_L_STACK_VALUES_READ_DECL(INDEX, WIDTH) \
    struct x86_sim_stack_value __x86_sv_result={0}; __u64 __x86_sv_at=(INDEX); \
       __u8 __x86_sv_narrow=X86_SIM_L_SPILLED_NARROW_TAG(X86_SIM_L_EFFECTIVE_WIDTH(WIDTH)); \
       if ((__s64)__x86_sv_at-(__s64)X86_SIM_STACK_BYTES>=X86_SIM_L_STACK_SP() && (X86_SIM_L_EFFECTIVE_WIDTH(WIDTH)==X86_WIDTH_64 || __x86_sv_narrow!=X86_SIM_TAG_SCALAR)) { X86_SIM_L_SV_EACH(X86_SIM_L_SV_READ_ONE) }
#define X86_SIM_L_STACK_VALUES_READ_INTO(OUTPUT, INDEX, WIDTH) \
    do { X86_SIM_L_STACK_VALUES_READ_DECL(INDEX, WIDTH) \
         (OUTPUT)=__x86_sv_result; } while (0)
/* A narrow cell holds the constant the store wrote: the load returns it, extended as the load extends. */
#define X86_SIM_L_SAVED_NARROW_INTO(VALUE, SAVED, OP, WIDTH) \
    do { if ((SAVED).tag==X86_SIM_TAG_SPILLED_SCALAR && (WIDTH)!=X86_WIDTH_64) { \
             (VALUE)=(__u64)(long)(SAVED).pointer & ((WIDTH)==X86_WIDTH_32 ? 0xffffffffULL : (WIDTH)==X86_WIDTH_16 ? 0xffffULL : 0xffULL); \
             if ((OP)==X86_OP_MOVSX_LOAD) (VALUE)=x86_sign_extend((VALUE), (WIDTH)); \
         } else if ((SAVED).tag>=X86_SIM_TAG_SPILLED_U8 && (SAVED).tag<=X86_SIM_TAG_SPILLED_U32) { \
             (VALUE)=(__u64)(long)(SAVED).pointer; \
             if ((OP)==X86_OP_MOVSX_LOAD) (VALUE)=x86_sign_extend((VALUE), (WIDTH)); } } while (0)
/* Full-width value reads share MOV's saved representative, including its
 * native stack-address bits. Narrow reads retain the written-width rule. */
#define X86_SIM_L_SAVED_READ_INTO(VALUE, SAVED, WIDTH) \
    do { if ((WIDTH)==X86_WIDTH_64 && (SAVED).tag!=X86_SIM_TAG_SCALAR) { \
             (VALUE)=(__u64)(long)(SAVED).pointer; \
             if ((SAVED).tag==X86_SIM_TAG_STACK) X86_SIM_L_STACK_ADD_NATIVE_BASE(VALUE); \
         } else X86_SIM_L_SAVED_NARROW_INTO(VALUE, SAVED, X86_OP_MOV_LOAD, WIDTH); } while (0)
#define X86_SIM_L_STACK_VALUES_READ(INDEX, WIDTH) \
    ({ X86_SIM_L_STACK_VALUES_READ_DECL(INDEX, WIDTH) \
       __x86_sv_result; })
/* Ordinary callees keep the caller's allocated frame. Ghost facts for older
 * deallocated slots disappear while their architectural bytes stay raw. */
#define X86_SIM_L_SV_BELOW_SP_ONE(I) \
    do { if ((__s64)((__u64)(I)*8U)-(__s64)X86_SIM_STACK_BYTES<__x86_sv_sp) \
             X86_SIM_L_SV_CLEAR_ONE(I) } while(0);
#if defined(X86_SIM_STACK_VALUE_WORDS) && !defined(X86_SIM_L_SV_DENSE_SLOTS)
/* Retired cells form one prefix of the native frame. Clear each packed tag
 * word once, while preserving the existing per-cell pointer invalidation. */
#define X86_SIM_L_SV_BELOW_SP_POINTER_ONE(I) \
    do { if ((__s64)((__u64)(I)*8U)-(__s64)X86_SIM_STACK_BYTES<__x86_sv_sp) \
             X86_SIM_L_SV_PTR(I)=0; } while(0);
#define X86_SIM_L_STACK_VALUES_CALL_FRAME() \
    do { __s64 __x86_sv_sp=(__s64)(long)__x86_rsp.ptr; \
         __u64 __x86_sv_cells=__x86_sv_sp<=-(__s64)X86_SIM_STACK_BYTES ? 0U : \
             __x86_sv_sp>=0 ? KPROG_X86_STACK_WORDS(X86_SIM_STACK_BYTES) : \
             (__u64)(__x86_sv_sp+(__s64)X86_SIM_STACK_BYTES+7)/8U; \
         _Pragma("unroll") \
         for (__u32 __x86_sv_word=0; __x86_sv_word<X86_SIM_L_SV_TAGWORDS; ++__x86_sv_word) { \
             if (__x86_sv_cells>=(__u64)(__x86_sv_word+1U)*X86_SIM_L_SV_TAGS_PER_WORD) \
                 X86_SIM_L_SV_TAGWORD(__x86_sv_word)=0; \
             else if (__x86_sv_cells>(__u64)__x86_sv_word*X86_SIM_L_SV_TAGS_PER_WORD) \
                 X86_SIM_L_SV_TAGWORD(__x86_sv_word)&= \
                     ~0ULL << ((__x86_sv_cells-(__u64)__x86_sv_word*X86_SIM_L_SV_TAGS_PER_WORD)*4U); \
         } \
         X86_SIM_L_SV_EACH(X86_SIM_L_SV_BELOW_SP_POINTER_ONE) } while(0)
#else
#define X86_SIM_L_STACK_VALUES_CALL_FRAME() \
    do { __s64 __x86_sv_sp=(__s64)(long)__x86_rsp.ptr; \
         X86_SIM_L_SV_EACH(X86_SIM_L_SV_BELOW_SP_ONE) } while(0)
#endif

/* POP selects the final destination cell while reading the saved cell.
 * Read raw bytes only when no valid representative supplies the value. */
#define X86_SIM_L_SV_POP_ONE(I) \
    do { if (__x86_sv_at==(__u64)(I)*8U) { \
         __u8 __x86_sv_pop_tag=X86_SIM_L_SV_TAG_GET(I); \
         /* Valid saved tags occupy 1..9. Unsigned subtraction makes \
          * an all-ones low byte for pointer tags 1..8 and zero for 9. */ \
         if ((__u32)__x86_sv_pop_tag-1U<X86_SIM_TAG_SPILLED_SCALAR) { \
             __x86_sv_result.pointer=X86_SIM_L_SV_PTR(I); \
             __x86_sv_result.tag=__x86_sv_pop_tag & \
                 (((__u32)__x86_sv_pop_tag-X86_SIM_TAG_SPILLED_SCALAR)>>8); \
             goto __x86_sv_pop_done; } \
         if (__x86_sv_pop_tag==X86_SIM_TAG_RODATA) { \
             __x86_sv_result.pointer=X86_SIM_L_SV_PTR(I); \
             __x86_sv_result.tag=X86_SIM_TAG_RODATA; \
             goto __x86_sv_pop_done; } \
         goto __x86_sv_pop_raw; } } while(0);
#define X86_SIM_L_STACK_VALUES_POP_READ(INDEX, RAW) \
    ({ __label__ __x86_sv_pop_raw, __x86_sv_pop_done; \
       struct x86_sim_stack_value __x86_sv_result={.pointer=0,.tag=X86_SIM_TAG_SCALAR}; \
       __u64 __x86_sv_at=(INDEX); \
       if ((__s64)__x86_sv_at-(__s64)X86_SIM_STACK_BYTES>=X86_SIM_L_STACK_SP()) { \
           X86_SIM_L_SV_EACH(X86_SIM_L_SV_POP_ONE) } \
       __x86_sv_pop_raw: __x86_sv_result.pointer=(void *)(long)(RAW); \
       __x86_sv_pop_done: \
       __x86_sv_result; })


#endif

#if defined(ARM64_SIM_LOCAL_BPF_H) && !defined(KPROG_ARM64_RANGE_SHAPING_H)
#define KPROG_ARM64_RANGE_SHAPING_H

#if defined(__bpf__) || defined(__BPF__)
/* Complete packed words keep every sibling tag in one tracked scalar store. */
#ifdef ARM64_SIM_TAG_PACKED_BINDINGS
typedef __u64 kprog_arm64_tag_word __attribute__((may_alias));
#define KPROG_ARM64_TAG_WORD_BYTES 8U
#else
/* Eight four-bit tags occupy the low 32 bits; each update preserves sibling tags. */
typedef __u32 kprog_arm64_tag_word __attribute__((may_alias));
#define KPROG_ARM64_TAG_WORD_BYTES 4U
#endif
/* Keep the saved return and word-9 tags independent; group the other tags in eight-slot words.
 * The map-value spill in word 9 updates independently of copy-buffer tags.
 * The saved frame-address and context tags in slots 4 and 5 each have their own word.
 * Slot 22 keeps its saved link-register tag independent of other copy-buffer tags.
 * The remaining slots 16..19 and 20..23 use independent four-slot words. */
#undef ARM64_SIM_TAG_STORAGE_BYTES
#undef ARM64_SIM_L_TAG_WORD_PTR
#undef ARM64_SIM_L_TAG_GET_INTO
#undef ARM64_SIM_L_TAG_SET
#define ARM64_SIM_L_TAG_EXTRA_WORD(CAPACITY) (2U+(KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)+7U)/8U)
#define ARM64_SIM_L_TAG_SAVED_ADDRESS_WORD(CAPACITY) (ARM64_SIM_L_TAG_EXTRA_WORD(CAPACITY)+(KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)>20U))
#define ARM64_SIM_L_TAG_SAVED_CONTEXT_WORD(CAPACITY) (ARM64_SIM_L_TAG_SAVED_ADDRESS_WORD(CAPACITY)+(KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)>4U))
#define ARM64_SIM_L_TAG_SAVED_LINK_WORD(CAPACITY) (ARM64_SIM_L_TAG_SAVED_CONTEXT_WORD(CAPACITY)+(KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)>5U))
#ifndef ARM64_SIM_TAG_LIVE_WORD_COUNT
#define ARM64_SIM_TAG_LIVE_WORD_COUNT(CAPACITY) (ARM64_SIM_L_TAG_SAVED_LINK_WORD(CAPACITY)+(KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)>22U))
#define ARM64_SIM_TAG_LIVE_WORD_PRESENT(WORD) 1
#define ARM64_SIM_TAG_LIVE_WORD_RANK(WORD) (WORD)
#endif
#define ARM64_SIM_TAG_STORAGE_BYTES(CAPACITY) (ARM64_SIM_TAG_LIVE_WORD_COUNT(CAPACITY)*KPROG_ARM64_TAG_WORD_BYTES)
#define ARM64_SIM_L_TAG_LOGICAL_WORD(INDEX) ((__u64)(INDEX)==24ULL ? 0ULL : (__u64)(INDEX)==9ULL ? 1ULL : (__u64)(INDEX)==4ULL ? ARM64_SIM_L_TAG_SAVED_ADDRESS_WORD(ARM64_SIM_STACK_BYTES) : (__u64)(INDEX)==5ULL ? ARM64_SIM_L_TAG_SAVED_CONTEXT_WORD(ARM64_SIM_STACK_BYTES) : (__u64)(INDEX)==22ULL ? ARM64_SIM_L_TAG_SAVED_LINK_WORD(ARM64_SIM_STACK_BYTES) : ((__u64)(INDEX)>>2)==5ULL ? ARM64_SIM_L_TAG_EXTRA_WORD(ARM64_SIM_STACK_BYTES) : 2ULL+((__u64)(INDEX)>>3))
#define ARM64_SIM_L_TAG_WORD_NUMBER(INDEX) ARM64_SIM_TAG_LIVE_WORD_RANK(ARM64_SIM_L_TAG_LOGICAL_WORD(INDEX))
#define ARM64_SIM_L_TAG_WORD_PTR(INDEX) ((kprog_arm64_tag_word *)(void *)&__a64_stack_tag[ARM64_SIM_L_TAG_WORD_NUMBER(INDEX)*KPROG_ARM64_TAG_WORD_BYTES])
#define ARM64_SIM_L_TAG_GET_INTO(OUTPUT, INDEX) do { __u64 __ti=(INDEX); __u32 __ts=(__ti==24ULL || __ti==9ULL || __ti==4ULL || __ti==5ULL || __ti==22ULL) ? 0U : (__ti & ((__ti>>3)==2ULL ? 3U : 7U))*4U; (OUTPUT)=0; if (ARM64_SIM_TAG_LIVE_WORD_PRESENT(ARM64_SIM_L_TAG_LOGICAL_WORD(__ti))) (OUTPUT)=(__u8)((*ARM64_SIM_L_TAG_WORD_PTR(__ti)>>__ts)&15U); } while (0)
/* Constant tag-word indexes use one fixed access. Dynamic indexes select
 * one fixed-offset word before reading it; unrelated words are untouched.
 * Each update preserves every sibling nibble, including the return tag. */
/* Emit the completed zero mask as unsigned arithmetic. Keeping both final
 * operations together retains their value through backend selection. */
#define ARM64_SIM_L_TAG_ZERO_MASK(VALUE) \
    (__builtin_constant_p((__u64)(VALUE) == 0ULL) ? \
     ((__u64)(VALUE) == 0ULL ? ~0ULL : 0ULL) : \
     ({ __u64 __tz=(VALUE); __u64 __to=__tz | (0ULL-__tz); \
        asm volatile("%0 >>= 63\n\t%0 += -1" : "+r"(__to)); __to; }))
/* Form the selected nibble with fixed-position arithmetic. Partial scalar
 * stores therefore keep their byte-copy index out of a variable shift. */
#define ARM64_SIM_L_TAG_LANE_FACTOR(BIT, SCALE) \
    ({ __u64 __lf=1ULL+(SCALE)*(BIT); \
       asm volatile("" : "+r"(__lf)); __lf; })
#define ARM64_SIM_L_TAG_LANE_MASK(INDEX) \
    (15ULL * ARM64_SIM_L_TAG_LANE_FACTOR((((__u64)(INDEX))&1ULL), 15ULL) * \
     ARM64_SIM_L_TAG_LANE_FACTOR(((((__u64)(INDEX))>>1)&1ULL), 255ULL) * \
     ARM64_SIM_L_TAG_LANE_FACTOR(((((__u64)(INDEX))>>2)&1ULL), 65535ULL))
/* Dispatch the dedicated saved-address, context and link cells from their native slot indexes.
 * Other dynamic tag writes leave that independent cell untouched. */
#define ARM64_SIM_L_TAG_SET(INDEX, TAG) \
    do { __u64 __ti=(INDEX); __u8 __tt=(TAG); \
         if (!ARM64_SIM_TAG_LIVE_WORD_PRESENT(ARM64_SIM_L_TAG_LOGICAL_WORD(__ti))) break; \
         if (__ti == 4ULL) { \
             volatile kprog_arm64_tag_word *__tp=ARM64_SIM_L_TAG_WORD_PTR(4ULL); \
             *__tp=(*__tp & ~15ULL) | (__u64)__tt; \
         } else if (__ti == 5ULL) { \
             volatile kprog_arm64_tag_word *__tp=ARM64_SIM_L_TAG_WORD_PTR(5ULL); \
             *__tp=(*__tp & ~15ULL) | (__u64)__tt; \
         } else if (__ti == 22ULL) { \
             volatile kprog_arm64_tag_word *__tp=ARM64_SIM_L_TAG_WORD_PTR(22ULL); \
             *__tp=(*__tp & ~15ULL) | (__u64)__tt; \
         } else { \
         __u64 __t9=ARM64_SIM_L_TAG_ZERO_MASK(__ti ^ 9ULL); \
         __u64 __tr=ARM64_SIM_L_TAG_ZERO_MASK(__ti ^ 24ULL) | __t9; \
         __u64 __tg=ARM64_SIM_L_TAG_ZERO_MASK((__ti>>3) ^ 2ULL); \
         __u64 __ta=ARM64_SIM_L_TAG_ZERO_MASK(__ti ^ 4ULL); \
         __u64 __tl=(__ti & 7ULL) & ~(__tg & 4ULL) & ~__tr & ~__ta; \
         __u32 __ts=__tl*4U; \
         __u64 __tf=ARM64_SIM_L_TAG_ZERO_MASK((__ti>>2) ^ 5ULL); \
         __u64 __tn=(((2ULL+(__ti>>3)) & ~__tf) | \
             (ARM64_SIM_L_TAG_EXTRA_WORD(ARM64_SIM_STACK_BYTES) & __tf)) & ~__tr; \
         __tn |= __t9 & 1ULL; \
         __tn=(__tn & ~__ta) | (ARM64_SIM_L_TAG_SAVED_ADDRESS_WORD(ARM64_SIM_STACK_BYTES) & __ta); \
         __tn=ARM64_SIM_TAG_LIVE_WORD_RANK(__tn); \
         __u64 __tb=(__u64)__tt<<__ts; \
         __u64 __tc=ARM64_SIM_L_TAG_LANE_MASK(__tl); \
         if (__builtin_constant_p(__tn) && \
             __tn < ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES)/KPROG_ARM64_TAG_WORD_BYTES) { \
             volatile kprog_arm64_tag_word *__tp=(kprog_arm64_tag_word *)(void *)&__a64_stack_tag[__tn*KPROG_ARM64_TAG_WORD_BYTES]; \
             __u64 __tv=*__tp; \
             *__tp=(__tv & ~__tc) | __tb; \
         } else { \
         _Pragma("unroll") \
         for (__u32 __tw=0; __tw<ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES)/KPROG_ARM64_TAG_WORD_BYTES; ++__tw) { \
             if ((!ARM64_SIM_TAG_LIVE_WORD_PRESENT(ARM64_SIM_L_TAG_SAVED_ADDRESS_WORD(ARM64_SIM_STACK_BYTES)) || __tw != ARM64_SIM_TAG_LIVE_WORD_RANK(ARM64_SIM_L_TAG_SAVED_ADDRESS_WORD(ARM64_SIM_STACK_BYTES))) && (!ARM64_SIM_TAG_LIVE_WORD_PRESENT(ARM64_SIM_L_TAG_SAVED_CONTEXT_WORD(ARM64_SIM_STACK_BYTES)) || __tw != ARM64_SIM_TAG_LIVE_WORD_RANK(ARM64_SIM_L_TAG_SAVED_CONTEXT_WORD(ARM64_SIM_STACK_BYTES))) && (!ARM64_SIM_TAG_LIVE_WORD_PRESENT(ARM64_SIM_L_TAG_SAVED_LINK_WORD(ARM64_SIM_STACK_BYTES)) || __tw != ARM64_SIM_TAG_LIVE_WORD_RANK(ARM64_SIM_L_TAG_SAVED_LINK_WORD(ARM64_SIM_STACK_BYTES))) && __tn == __tw) { \
                 volatile kprog_arm64_tag_word *__tp=(kprog_arm64_tag_word *)(void *)&__a64_stack_tag[__tw*KPROG_ARM64_TAG_WORD_BYTES]; \
                 __u64 __tv=*__tp; \
                 *__tp=(__tv & ~__tc) | __tb; \
             } \
         } \
         } \
         } \
    } while (0)
#ifdef ARM64_SIM_TAG_PACKED_BINDINGS
#undef ARM64_SIM_TAG_STORAGE_BYTES
#define ARM64_SIM_TAG_STORAGE_BYTES(CAPACITY) (ARM64_SIM_TAG_PACKED_WORDS*8U)
#define KPROG_ARM64_PACKED_TAG_READ_AT(N, W, S) \
    if (index == (N)) return (__u8)((*(kprog_arm64_tag_word *)(void *)&tags[(W)*8U] >> (S)) & 15ULL);
static inline __attribute__((always_inline)) __u8
kprog_arm64_packed_tag_read(__u8 *tags, __u64 index)
{
    ARM64_SIM_TAG_PACKED_BINDINGS(KPROG_ARM64_PACKED_TAG_READ_AT)
    return 0;
}
#define KPROG_ARM64_PACKED_TAG_WRITE_AT(N, W, S) \
    if (index == (N)) { \
        volatile kprog_arm64_tag_word *word=(kprog_arm64_tag_word *)(void *)&tags[(W)*8U]; \
        *word=(*word & ~(15ULL << (S))) | ((__u64)(tag & 15U) << (S)); \
        return; \
    }
static inline __attribute__((always_inline)) void
kprog_arm64_packed_tag_write(__u8 *tags, __u64 index, __u8 tag)
{
    ARM64_SIM_TAG_PACKED_BINDINGS(KPROG_ARM64_PACKED_TAG_WRITE_AT)
}
#define KPROG_ARM64_PACKED_TAG_WORD_AT(N, W, S) if (__pt_i == (N)) __pt_w=(W);
#undef ARM64_SIM_L_TAG_WORD_PTR
#define ARM64_SIM_L_TAG_WORD_PTR(INDEX) \
    ({ __u64 __pt_i=(INDEX), __pt_w=0; \
       ARM64_SIM_TAG_PACKED_BINDINGS(KPROG_ARM64_PACKED_TAG_WORD_AT) \
       (kprog_arm64_tag_word *)(void *)&__a64_stack_tag[__pt_w*8U]; })
#undef ARM64_SIM_L_TAG_GET_INTO
#define ARM64_SIM_L_TAG_GET_INTO(OUTPUT, INDEX) \
    do { (OUTPUT)=kprog_arm64_packed_tag_read(__a64_stack_tag, (INDEX)); } while (0)
#undef ARM64_SIM_L_TAG_SET
#define ARM64_SIM_L_TAG_SET(INDEX, TAG) \
    do { __u64 __pt_index=(INDEX); __u8 __pt_tag=(TAG); \
         kprog_arm64_packed_tag_write(__a64_stack_tag, __pt_index, __pt_tag); } while (0)
#endif
/* Architectural bytes live in a private verification map. Typed pointer
 * representatives remain local so the stock verifier retains their types.
 * Code addresses (saved link registers) keep a local representative too, so
 * a return through a restored LR dispatches on the known return sites; any
 * narrower or unaligned overwrite of that word retags it SCALAR as before. */
static volatile union {
    __u8 b[ARM64_SIM_STACK_BYTES];
    __u64 q[KPROG_ARM64_STACK_WORDS(ARM64_SIM_STACK_BYTES)];
} __a64_stack SEC(".bss.kprog_stack");
#define ARM64_SIM_L_DECLARE_STACK_BYTES()
/* This stack-only tag records a full scalar store in a local cell.
 * Register provenance remains SCALAR; partial/helper writes clear the tag. */
#define ARM64_SIM_STACK_SAVED_SCALAR 11U
#define ARM64_SIM_STACK_SAVED_SCALAR32 12U
#define ARM64_SIM_L_STACK_POINTER_TAG(TAG) \
    ((TAG) == ARM64_SIM_STACK_SAVED_SCALAR || (TAG) == ARM64_SIM_TAG_ABI || (TAG) == ARM64_SIM_TAG_PACKET || \
     (TAG) == ARM64_SIM_TAG_PACKET_END || (TAG) == ARM64_SIM_TAG_MAP_PTR || \
     (TAG) == ARM64_SIM_TAG_MAP_VALUE || (TAG) == ARM64_SIM_TAG_CODE)
#ifdef ARM64_SIM_STACK_POINTER_WORDS
#define ARM64_SIM_L_STACK_POINTER_NAME_(I) __a64_stack_pointer_##I
#define ARM64_SIM_L_STACK_POINTER_NAME(I) ARM64_SIM_L_STACK_POINTER_NAME_(I)
/* Cells observed only as low-word scalars need only their complete 32 bits. */
#ifndef ARM64_SIM_STACK_POINTER_TYPE
#define ARM64_SIM_STACK_POINTER_TYPE(I) __u64
#endif
/* Untagged cells are unobservable. Define their initial representative so
 * merged live ranges can be spilled before the matching tag is tested. */
#define ARM64_SIM_L_STACK_POINTER_DECLARE(I) ARM64_SIM_STACK_POINTER_TYPE(I) ARM64_SIM_L_STACK_POINTER_NAME(I) = 0;
#define ARM64_SIM_L_DECLARE_STACK_POINTERS() ARM64_SIM_STACK_POINTER_WORDS(ARM64_SIM_L_STACK_POINTER_DECLARE)
#define ARM64_SIM_L_STACK_POINTER_SAVE_AT(I, CELL) \
    case (I): *(volatile __typeof__(ARM64_SIM_L_STACK_POINTER_NAME(CELL)) *)&ARM64_SIM_L_STACK_POINTER_NAME(CELL) = __a64_sv_value; break;
#define ARM64_SIM_L_STACK_POINTER_READ_AT(I, CELL) \
    case (I): __a64_sv_value = *(volatile __typeof__(ARM64_SIM_L_STACK_POINTER_NAME(CELL)) *)&ARM64_SIM_L_STACK_POINTER_NAME(CELL); __a64_sv_bound = 1; break;
#ifdef ARM64_SIM_STACK_POINTER_BINDINGS
#ifndef ARM64_SIM_STACK_POINTER_WRITE_BINDINGS
#define ARM64_SIM_STACK_POINTER_WRITE_BINDINGS(M) ARM64_SIM_STACK_POINTER_BINDINGS(M)
#endif
#define ARM64_SIM_L_STACK_POINTER_SAVES() ARM64_SIM_STACK_POINTER_WRITE_BINDINGS(ARM64_SIM_L_STACK_POINTER_SAVE_AT)
#ifndef ARM64_SIM_STACK_POINTER_READ_BINDINGS
#define ARM64_SIM_STACK_POINTER_READ_BINDINGS(M) ARM64_SIM_STACK_POINTER_BINDINGS(M)
#endif
#define ARM64_SIM_L_STACK_POINTER_READS() ARM64_SIM_STACK_POINTER_READ_BINDINGS(ARM64_SIM_L_STACK_POINTER_READ_AT)
#else
#define ARM64_SIM_L_STACK_POINTER_SAVE_ONE(I) ARM64_SIM_L_STACK_POINTER_SAVE_AT(I, I)
#define ARM64_SIM_L_STACK_POINTER_READ_ONE(I) ARM64_SIM_L_STACK_POINTER_READ_AT(I, I)
#define ARM64_SIM_L_STACK_POINTER_SAVES() ARM64_SIM_STACK_POINTER_WORDS(ARM64_SIM_L_STACK_POINTER_SAVE_ONE)
#define ARM64_SIM_L_STACK_POINTER_READS() ARM64_SIM_STACK_POINTER_WORDS(ARM64_SIM_L_STACK_POINTER_READ_ONE)
#endif
#define ARM64_SIM_L_STACK_POINTER_SAVE(INDEX, VALUE) \
    do { __u64 __a64_sv_at = (INDEX), __a64_sv_value = (VALUE); \
         switch (__a64_sv_at) { ARM64_SIM_L_STACK_POINTER_SAVES() default: break; } } while (0)
/* Resolve a typed representative before reading the scalar fallback. */
#define ARM64_SIM_L_STACK_POINTER_READ_INTO(OUTPUT, INDEX) \
    do { __u64 __a64_sv_at = (INDEX), __a64_sv_value = 0; int __a64_sv_bound = 0; \
         switch (__a64_sv_at) { ARM64_SIM_L_STACK_POINTER_READS() default: break; } \
         if (!__a64_sv_bound) __a64_sv_value = __a64_stack.q[__a64_sv_at]; \
         (OUTPUT) = __a64_sv_value; } while (0)
#else
#define ARM64_SIM_L_DECLARE_STACK_POINTERS() \
    __u64 __a64_stack_pointers[KPROG_ARM64_STACK_WORDS(ARM64_SIM_STACK_BYTES)] = {0}
#define ARM64_SIM_L_STACK_POINTER_SAVE(INDEX, VALUE) \
    do { __a64_stack_pointers[(INDEX)] = (VALUE); } while (0)
#define ARM64_SIM_L_STACK_POINTER_READ_INTO(OUTPUT, INDEX) \
    do { (OUTPUT) = __a64_stack_pointers[(INDEX)]; } while (0)
#endif
#ifndef ARM64_SIM_STACK_SCALAR32_READ_ACTIVE
#define ARM64_SIM_STACK_SCALAR32_READ_ACTIVE 1
#endif
#ifndef ARM64_SIM_STACK_SCALAR32_WRITE_PRESENT
#define ARM64_SIM_STACK_SCALAR32_WRITE_PRESENT(INDEX) 1
#endif
#ifndef ARM64_SIM_STACK_SAVED_SCALAR_PRESENT
#define ARM64_SIM_STACK_SAVED_SCALAR_PRESENT(INDEX) 1
#endif
/* A low-word scalar representative retains its range. Its tag never
 * applies to a wider read, which continues to use architectural bytes. */
#define ARM64_SIM_L_STACK_SCALAR32_READ(VALUE, INDEX, WIDTH) \
    do { if (ARM64_SIM_STACK_SCALAR32_READ_ACTIVE && (WIDTH) == ARM64_WIDTH_32 && ((INDEX)&7U) == 0) { \
        __u8 __a64_s32_tag; ARM64_SIM_L_TAG_GET_INTO(__a64_s32_tag, (INDEX)>>3); \
        if (__a64_s32_tag == ARM64_SIM_STACK_SAVED_SCALAR32) { \
            ARM64_SIM_L_STACK_POINTER_READ_INTO((VALUE), (INDEX)>>3); \
            (VALUE) = (__u32)(VALUE); \
        } } } while (0)
#define ARM64_SIM_L_STACK_SCALAR32_WRITE(INDEX, WIDTH, VALUE) \
    do { if (__builtin_constant_p(INDEX) && (WIDTH) == ARM64_WIDTH_32 && ((INDEX)&7U) == 0 && ARM64_SIM_STACK_SCALAR32_WRITE_PRESENT((INDEX)>>3)) { \
        ARM64_SIM_L_STACK_POINTER_SAVE((INDEX)>>3, (__u32)(VALUE)); \
        ARM64_SIM_L_TAG_SET((INDEX)>>3, ARM64_SIM_STACK_SAVED_SCALAR32); \
    } } while (0)
#else
#define ARM64_SIM_L_DECLARE_STACK_BYTES() \
    volatile union { __u8 b[ARM64_SIM_STACK_BYTES]; \
        __u64 q[KPROG_ARM64_STACK_WORDS(ARM64_SIM_STACK_BYTES)]; } __a64_stack
#define ARM64_SIM_L_DECLARE_STACK_POINTERS()
#define ARM64_SIM_STACK_SAVED_SCALAR ARM64_SIM_TAG_SCALAR
#define ARM64_SIM_STACK_SAVED_SCALAR32 ARM64_SIM_TAG_SCALAR
#ifndef ARM64_SIM_STACK_SAVED_SCALAR_PRESENT
#define ARM64_SIM_STACK_SAVED_SCALAR_PRESENT(INDEX) 1
#endif
#define ARM64_SIM_L_STACK_SCALAR32_READ(VALUE, INDEX, WIDTH) ((void)0)
#define ARM64_SIM_L_STACK_SCALAR32_WRITE(INDEX, WIDTH, VALUE) ((void)0)
#define ARM64_SIM_L_STACK_POINTER_TAG(TAG) 0
#define ARM64_SIM_L_STACK_POINTER_SAVE(INDEX, VALUE) ((void)0)
#define ARM64_SIM_L_STACK_POINTER_READ_INTO(OUTPUT, INDEX) ((void)0)
#endif

/* Materialize a W value with ALU32 so scalar bounds survive widening. */
#if defined(__bpf__) && !defined(__COMPCERT__)
#define ARM64_SIM_L_TRUNC32(VALUE) \
    ({ __u32 __a64_word=(VALUE); asm volatile("%0 = %0" : "+w"(__a64_word)); (__u64)__a64_word; })
#else
#define ARM64_SIM_L_TRUNC32(VALUE) ((__u64)(__u32)(VALUE))
#endif


#if (defined(__bpf__) || defined(__BPF__)) && defined(ARM64_SIM_ENABLE_STACK)
/* Each nibble high bit identifies exactly SAVED_SCALAR. Masked addition
 * cannot carry into adjacent nibbles; expanding that bit clears only the
 * matching tag. Pass 4 expands independent low bits to nibbles with a
 * constant multiply, avoiding subtraction borrows across byte ranges.
 * Architectural bytes and representatives remain intact. */
#define ARM64_SIM_L_SCALAR_STACK_INVALIDATE() \
    do { _Pragma("unroll") \
         for (__u32 __a64_sc_i = 0; __a64_sc_i < ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES); __a64_sc_i += KPROG_ARM64_TAG_WORD_BYTES) { \
             volatile kprog_arm64_tag_word *__a64_sc_p = ((kprog_arm64_tag_word *)(void *)&__a64_stack_tag[__a64_sc_i]); \
             __u64 __a64_sc_v = *__a64_sc_p; \
             __u64 __a64_sc_x = __a64_sc_v ^ (0x1111111111111111ULL * ARM64_SIM_STACK_SAVED_SCALAR); \
             __u64 __a64_sc_z = ~(((__a64_sc_x & 0x7777777777777777ULL) + 0x7777777777777777ULL) | __a64_sc_x | 0x7777777777777777ULL); \
             __a64_sc_x = __a64_sc_v ^ (0x1111111111111111ULL * ARM64_SIM_STACK_SAVED_SCALAR32); \
             __a64_sc_z |= ~(((__a64_sc_x & 0x7777777777777777ULL) + 0x7777777777777777ULL) | __a64_sc_x | 0x7777777777777777ULL); \
             __a64_sc_z = (__a64_sc_z >> 3) * 15ULL; \
             *__a64_sc_p = __a64_sc_v & ~__a64_sc_z; \
         } } while (0)
#ifdef ARM64_SIM_TAG_PACKED_BINDINGS
/* Fixed masks retain the known bits of unrelated native tags. */
#define KPROG_ARM64_PACKED_TAG_INVALIDATE_AT(N, W, S) \
    do { volatile kprog_arm64_tag_word *word=(kprog_arm64_tag_word *)(void *)&tags[(W)*8U]; \
         __u64 value=*word; __u8 tag=(__u8)((value >> (S)) & 15ULL); \
         if (tag == ARM64_SIM_STACK_SAVED_SCALAR || tag == ARM64_SIM_STACK_SAVED_SCALAR32) \
             *word=value & ~(15ULL << (S)); } while (0);
static inline __attribute__((always_inline)) void
kprog_arm64_packed_tag_invalidate(__u8 *tags)
{
    ARM64_SIM_TAG_PACKED_BINDINGS(KPROG_ARM64_PACKED_TAG_INVALIDATE_AT)
}
#undef ARM64_SIM_L_SCALAR_STACK_INVALIDATE
#define ARM64_SIM_L_SCALAR_STACK_INVALIDATE() \
    kprog_arm64_packed_tag_invalidate(__a64_stack_tag)
#endif
#else
#define ARM64_SIM_L_SCALAR_STACK_INVALIDATE() ((void)0)
#endif

/* The specializer proves this only when every reachable external call has
 * a modeled result that cannot return an alias into the private stack arena.
 * Stack-tagged destinations retain their precise invalidation above. */
#ifdef ARM64_SIM_STACK_NO_OPAQUE_ALIASES
#define ARM64_SIM_L_SCALAR_STACK_ALIAS_WRITE() ((void)0)
#else
#define ARM64_SIM_L_SCALAR_STACK_ALIAS_WRITE() ARM64_SIM_L_SCALAR_STACK_INVALIDATE()
#endif


/* Adjacent CMP and conditional branch, with no intervening incoming edge.
 * Preserve NZCV and compare the original operands so their ranges survive. */
#define ARM64_SIM_A64_CMP_BRANCH(OP, LHS, RHS, WIDTH, AUX, IMM, COND, LABEL) \
    ARM64_SIM_A64_CMP_BRANCH_AFTER(OP, LHS, RHS, WIDTH, AUX, IMM, COND, LABEL, (void)0)

/* Capture CMP before an intervening flag-preserving register assignment. */
#define ARM64_SIM_A64_CMP_BRANCH_AFTER(OP, LHS, RHS, WIDTH, AUX, IMM, COND, LABEL, EFFECT) \
    do { \
        const __u8 __a64_cmp_width = (WIDTH); \
        __u64 __a64_cmp_lhs = ARM64_SIM_L_READ_REG(LHS); \
        __u64 __a64_cmp_rhs = KPROG_ARM64_FLAG_RHS((OP), (IMM), \
            ARM64_SIM_L_MOD_VALUE((RHS), ARM64_SIM_L_MOD(AUX), \
                ARM64_SIM_L_SHIFT(AUX), __a64_cmp_width)); \
        ARM64_SIM_L_SET_SUB_FLAGS(__a64_cmp_lhs, __a64_cmp_rhs, __a64_cmp_width); \
        if (__a64_cmp_width == ARM64_WIDTH_32) { \
            if ((COND) == ARM64_COND_EQ) { \
                if ((__u32)__a64_cmp_lhs == (__u32)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else if ((COND) == ARM64_COND_NE) { \
                if ((__u32)__a64_cmp_lhs != (__u32)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else if ((COND) == ARM64_COND_CC) { \
                if ((__u32)__a64_cmp_lhs < (__u32)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else if ((COND) == ARM64_COND_GE) { \
                if ((__s32)__a64_cmp_lhs >= (__s32)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else if ((COND) == ARM64_COND_LT) { \
                if ((__s32)__a64_cmp_lhs < (__s32)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else if ((COND) == ARM64_COND_LE) { \
                if ((__s32)__a64_cmp_lhs <= (__s32)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else if ((COND) == ARM64_COND_HI) { \
                if ((__u32)__a64_cmp_lhs > (__u32)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else if ((COND) == ARM64_COND_CS) { \
                if ((__u32)__a64_cmp_lhs >= (__u32)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else if ((COND) == ARM64_COND_LS) { \
                if ((__u32)__a64_cmp_lhs <= (__u32)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else { \
                if ((__s32)__a64_cmp_lhs > (__s32)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } \
        } else if (__a64_cmp_width == ARM64_WIDTH_64) { \
            if ((COND) == ARM64_COND_EQ) { \
                if ((__u64)__a64_cmp_lhs == (__u64)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else if ((COND) == ARM64_COND_NE) { \
                if ((__u64)__a64_cmp_lhs != (__u64)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else if ((COND) == ARM64_COND_CC) { \
                if ((__u64)__a64_cmp_lhs < (__u64)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else if ((COND) == ARM64_COND_GE) { \
                if ((__s64)__a64_cmp_lhs >= (__s64)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else if ((COND) == ARM64_COND_LT) { \
                if ((__s64)__a64_cmp_lhs < (__s64)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else if ((COND) == ARM64_COND_LE) { \
                if ((__s64)__a64_cmp_lhs <= (__s64)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else if ((COND) == ARM64_COND_HI) { \
                if ((__u64)__a64_cmp_lhs > (__u64)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else if ((COND) == ARM64_COND_CS) { \
                if ((__u64)__a64_cmp_lhs >= (__u64)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else if ((COND) == ARM64_COND_LS) { \
                if ((__u64)__a64_cmp_lhs <= (__u64)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } else { \
                if ((__s64)__a64_cmp_lhs > (__s64)__a64_cmp_rhs) { EFFECT; goto LABEL; } \
            } \
        } else { ARM64_SIM_L_UNSUPPORTED_OPCODE(); } \
        EFFECT; \
    } while (0)

/* The existing CMP tests a high-bit slice of a distinct source W register.
 * Keep its flags and expose the identical bound on the original value. */
#define ARM64_SIM_A64_CMP_LSR32(LHS, IMM, SOURCE, LIMIT, COND, LABEL) \
    do { \
        ARM64_SIM_L_SET_SUB_FLAGS(ARM64_SIM_L_READ_REG(LHS), (IMM), ARM64_WIDTH_32); \
        __u32 __a64_cmp_original = (__u32)ARM64_SIM_L_READ_REG(SOURCE); \
        if ((COND) == ARM64_COND_HI || (COND) == ARM64_COND_CS) { \
            if (__a64_cmp_original > (LIMIT)) goto LABEL; \
        } else { \
            if (__a64_cmp_original <= (LIMIT)) goto LABEL; \
        } \
    } while (0)

/* Existing generated programs use the signed-GT spelling. */
#define ARM64_SIM_A64_CMP_GT(OP, LHS, RHS, WIDTH, AUX, IMM, LABEL) \
    ARM64_SIM_A64_CMP_BRANCH(OP, LHS, RHS, WIDTH, AUX, IMM, ARM64_COND_GT, LABEL)

/* Pass 2: native non-stack provenance selects the existing direct store arm. */
#define ARM64_SIM_L_NONSTACK_GROUPED_MEMSET() \
    do { \
        __u8 __a64_fill_byte = (__u8)ARM64_SIM_L_READ_REG(ARM64_X1); \
        __u64 __a64_fill_word = (__u64)__a64_fill_byte * 0x0101010101010101ULL; \
        __u64 __a64_fill_len = ARM64_SIM_L_READ_REG(ARM64_X2); \
        __u8 *__a64_fill_dst = ARM64_SIM_L_READ_REG_PTR(ARM64_X0); \
        __u64 __a64_fill_i = 0, __a64_fill_bulk = __a64_fill_len & ~7ULL; \
        for (; __a64_fill_i < (__a64_fill_len & ~63ULL); __a64_fill_i += 64) { \
            _Pragma("unroll") \
            for (__u64 __a64_fill_j = 0; __a64_fill_j < 64; __a64_fill_j += 8) \
                ARM64_SIM_L_STORE_ADDR(__a64_fill_dst + __a64_fill_i + __a64_fill_j, ARM64_WIDTH_64, __a64_fill_word); \
        } \
        _Pragma("unroll") \
        for (__u64 __a64_fill_j = 0; __a64_fill_j < 56; __a64_fill_j += 8) \
            if (__a64_fill_j < (__a64_fill_len & 56ULL)) \
                ARM64_SIM_L_STORE_ADDR(__a64_fill_dst + (__a64_fill_len & ~63ULL) + __a64_fill_j, ARM64_WIDTH_64, __a64_fill_word); \
        _Pragma("unroll") \
        for (__a64_fill_i = 0; __a64_fill_i < 7; ++__a64_fill_i) \
            if (__a64_fill_i < (__a64_fill_len & 7ULL)) \
                ARM64_SIM_L_STORE_ADDR(__a64_fill_dst + __a64_fill_bulk + __a64_fill_i, ARM64_WIDTH_8, __a64_fill_byte); \
        ARM64_SIM_L_HELPER_CLOBBERS(); \
    } while (0)


/* The native layout maximum contains every word position of this fill. */
#if defined(__bpf__) || defined(__BPF__)
#define ARM64_SIM_L_NONSTACK_BOUNDED_MEMSET(MAXIMUM) \
    do { \
        __u8 __a64_fill_byte = (__u8)ARM64_SIM_L_READ_REG(ARM64_X1); \
        __u64 __a64_fill_len = ARM64_SIM_L_READ_REG(ARM64_X2); \
        __u8 *__a64_fill_dst = ARM64_SIM_L_READ_REG_PTR(ARM64_X0); \
        if ((MAXIMUM) <= 4095) { \
            __u64 __a64_fill_result; \
            arm64_sim_bpf_probe_load_into(&__a64_fill_result, __a64_fill_byte, __a64_fill_len, 4, (void *)__a64_fill_dst); \
        } else { \
        int __a64_fill_position; \
        bpf_for(__a64_fill_position, 0, __a64_fill_len) { \
            __u64 __a64_fill_offset = (__u32)__a64_fill_position & ((1U << (32 - __builtin_clz((unsigned)(MAXIMUM)))) - 1); \
            ARM64_SIM_L_STORE_ADDR(__a64_fill_dst + __a64_fill_offset, ARM64_WIDTH_8, __a64_fill_byte); \
        } \
        } \
        ARM64_SIM_L_HELPER_CLOBBERS(); \
    } while (0)
#else
#define ARM64_SIM_L_NONSTACK_BOUNDED_MEMSET(MAXIMUM) ARM64_SIM_L_NONSTACK_GROUPED_MEMSET()
#endif





#endif
