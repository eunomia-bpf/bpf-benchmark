#define X86_SIM_ENABLE_STACK 1
#define X86_SIM_USE_STATE_STRUCT 1
#include "X86Context.h"
#undef __x86_stack_mem
#define __x86_stack_mem (*arena)
#undef X86_SIM_STACK_BYTES
#define X86_SIM_STACK_BYTES capacity

/* Clight accepts statement bodies; keep the production register-pointer
 * expression's same tag test, barrier and private-stack materialization. */
static void *context_reg_pointer(struct x86_sim_register_state *state,
                                 struct kprog_x86_arena *arena, __u32 capacity, __u64 reg)
{
    struct x86_sim_register_state *__x86_state=state;
    void *pointer=X86_SIM_L_REG_VALUE(reg);
    if (reg!=X86_RSP) {
        __u8 tag;
        X86_SIM_L_REG_TAG_INTO(tag,reg);
        if (tag==X86_SIM_TAG_STACK) {
            __s64 offset=(__s64)(long)pointer;
            X86_SIM_L_BARRIER_VAR(offset);
            pointer=X86_SIM_L_STACK_MATERIALIZE(offset);
        }
    }
    return pointer;
}
#undef X86_SIM_L_READ_REG_PTR
#define X86_SIM_L_READ_REG_PTR(REG) context_reg_pointer(state,arena,capacity,(REG))

__u64 kprog_x86_skb_read(struct x86_sim_register_state *state,
                        struct kprog_x86_arena *arena, __u32 capacity, __u64 base, __s64 offset, __u64 width)
{
    struct x86_sim_register_state *__x86_state=state;
    __u64 result;
    X86_SIM_L_SKB_READ_INTO(result,base,offset,width);
    return result;
}
__u64 kprog_x86_xdp_read(struct x86_sim_register_state *state,
                        const void *base, __s64 offset, __u64 width)
{
    struct x86_sim_register_state *__x86_state=state;
    __u64 result;
    X86_SIM_L_XDP_READ_INTO(result,base,offset,width);
    return result;
}
__u64 kprog_x86_cb_read(const void *context, __s64 offset, __u64 width)
{
    __u64 result;
    X86_SIM_L_SKB_CB_READ_BYTES_INTO(result,context,offset,width);
    return result;
}
__u8 kprog_x86_context_tag(__u64 kind, __s64 offset)
{
    __u8 tag;
    KPROG_ABI_LOAD_TAG_INTO(tag,kind,offset,X86_SIM_TAG_SCALAR,X86_SIM_TAG_PACKET,X86_SIM_TAG_PACKET_END);
    return tag;
}
