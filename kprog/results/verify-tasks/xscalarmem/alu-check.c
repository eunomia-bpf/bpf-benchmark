#define X86_SIM_ENABLE_STACK 1
#define X86_SIM_USE_STATE_STRUCT 1
#include "/var/tmp/kprog-worktrees/kprog-xscalarmem/kprog/x86/x86_sim_local_bpf.h"
#include <assert.h>
unsigned long native_lab_entry_input(unsigned int kind) { return 0; }
unsigned long native_lab_exclusive_failure_choice(unsigned int site) { return 0; }
static void check(unsigned op, unsigned width, unsigned direction, unsigned memory_pointer) {
    struct x86_sim_state s={0};
    X86_SIM_L_BIND_COMMON_STATE(&s);
    unsigned char backing[128]={0};
    void *p=backing+32;
    s.rsp.ptr=(void *)-32L;
    s.rax.ptr=memory_pointer ? (void *)7 : p;
    s.rax_tag=memory_pointer ? X86_SIM_TAG_SCALAR : X86_SIM_TAG_MAP_VALUE;
    __u64 mem=memory_pointer ? (__u64)(long)p : 7;
    X86_SIM_L_STACK_WRITE(-24,width,mem);
    X86_SIM_L_STACK_VALUES_SAVE(X86_SIM_L_STACK_INDEX(-24),width,(void *)(long)mem,memory_pointer ? X86_SIM_TAG_MAP_VALUE : X86_SIM_TAG_SPILLED_SCALAR);
    __u64 lhs=(__u64)(long)s.rax.ptr;
    if (direction) {
        X86_SIM_L_STACK_WRITE(-24,width,(__u64)(long)p);
        X86_SIM_L_STACK_VALUES_SAVE(X86_SIM_L_STACK_INDEX(-24),width,p,X86_SIM_TAG_MAP_VALUE);
        X86_SIM_L_EXEC_ALU_MEM_IMM(X86_RSP,width,X86_MEM_AUX(X86_REG_NONE,0)|X86_MEM_AUX_ALU_OP(op),((__u64)8<<32)|7);
        struct x86_sim_stack_value q=X86_SIM_L_STACK_VALUES_READ(X86_SIM_L_STACK_INDEX(-24),width);
        __u64 expected=x86_apply_width(op==X86_ALU_ADD ? (__u64)(long)p+7 : (__u64)(long)p-7,width);
        assert(X86_SIM_L_STACK_READ(-24,width)==expected);
        assert(q.tag==(width==X86_WIDTH_64 ? X86_SIM_TAG_MAP_VALUE : X86_SIM_TAG_SCALAR));
        if(width==X86_WIDTH_64) assert((__u64)(long)q.pointer==expected);
    } else {
        X86_SIM_L_EXEC_ALU_MEM(X86_RAX,X86_RSP,width,X86_MEM_AUX(X86_REG_NONE,0)|X86_MEM_AUX_ALU_OP(op),8);
        __u64 expected=x86_apply_width(op==X86_ALU_ADD ? lhs+mem : lhs-mem,width);
        assert((__u64)(long)s.rax.ptr==expected);
        assert(s.rax_tag==(width==X86_WIDTH_64 ? X86_SIM_TAG_MAP_VALUE : X86_SIM_TAG_SCALAR));
    }
}
int main(void) {
    unsigned n=0;
    for (unsigned w=4;w<=8;w+=4) for(unsigned d=0;d<2;d++) for(unsigned op=0;op<2;op++) { check(op?X86_ALU_SUB:X86_ALU_ADD,w,d,0); n++; }
    check(X86_ALU_ADD,X86_WIDTH_64,0,1); n++;
    printf("%u arithmetic, width and provenance cases passed\n",n);
}
