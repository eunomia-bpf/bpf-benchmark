from pathlib import Path
import json,hashlib
r=Path('/workspaces/repository'); f=r/'kprog/formal'; d=Path('/workspaces/kprog-raw/formal73')
ps=list((f/'KProgFormal').rglob('*.lean'))
(d/'formal-before.json').write_text(json.dumps({str(p.relative_to(r)):hashlib.sha256(p.read_bytes()).hexdigest() for p in ps},indent=2)+'\n')
p=f/'c/X86Helpers.c'; text=p.read_text(); (d/'X86Helpers-before.c').write_text(text)
old='#define X86_SIM_L_REG_TAG(REG) tag_of(state, (REG))\n'
new=old+'''/* Share the production pointer materialization statement body. The stack
 * address remains evaluated only in the STACK-tag arm of that body. */
static void *read_reg_ptr(struct x86_sim_register_state *state,
                          struct kprog_x86_arena *arena, __u32 capacity,
                          __u64 reg)
{
    struct x86_sim_register_state *__x86_state = state;
    void *pointer;
    X86_SIM_L_READ_REG_PTR_INTO(pointer, reg);
    return pointer;
}
#undef X86_SIM_L_READ_REG_PTR
#define X86_SIM_L_READ_REG_PTR(REG) read_reg_ptr(state, arena, capacity, (REG))
'''
assert text.count(old)==1
p.write_text(text.replace(old,new))
