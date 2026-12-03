from pathlib import Path
f=Path('/workspaces/repository/kprog/formal');d=Path('/workspaces/kprog-raw/formal73')
p=f/'c/X86Memory.c';t=p.read_text();old='\n#undef X86_SIM_L_READ_REG_WIDTH_SHIFT'
new='''
#undef X86_SIM_L_STACK_ALIAS_OFFSET
#define X86_SIM_L_STACK_ALIAS_OFFSET(ADDR) kprog_x86_stack_alias(arena,capacity,(ADDR))
static struct x86_sim_stack_value saved_value(struct x86_sim_register_state *state,
    struct kprog_x86_stack_fact *facts, __u32 capacity, __u64 index, __u64 width)
{
    struct x86_sim_stack_value value;
    kprog_x86_stack_values_read(state,facts,capacity,index,width,&value);
    return value;
}
#undef X86_SIM_L_STACK_VALUES_READ
#define X86_SIM_L_STACK_VALUES_READ(INDEX, WIDTH) \\
    saved_value(state,facts,capacity,(INDEX),(WIDTH))
'''
assert t.count(old)==1;t=t.replace(old,'\n'+new+old)
t=t.replace('struct kprog_x86_arena *arena,__u32 capacity,\n                              __u64 base','struct kprog_x86_arena *arena,struct kprog_x86_stack_fact *facts,\n                              __u32 capacity,__u64 base')
t=t.replace('kprog_x86_read_mem_value(state,arena,capacity,','kprog_x86_read_mem_value(state,arena,facts,capacity,');p.write_text(t)
p=f/'c/X86Memory.h';t=p.read_text();(d/'X86Memory-before.h').write_text(t)
a='__u64 kprog_x86_read_mem_value(struct x86_sim_register_state *,struct kprog_x86_arena *,\n                              __u32';b=a.replace('__u32','struct kprog_x86_stack_fact *,__u32');assert t.count(a)==1;p.write_text(t.replace(a,b))
p=f/'Makefile';t=p.read_text();(d/'Makefile-before').write_text(t)
a='KProgFormal/Clight/X86Inline.lean KProgFormal/Clight/X86TetragonWake.lean';assert t.count(a)==1;p.write_text(t.replace(a,'KProgFormal/Clight/X86Memory.lean '+a))
# The host oracle supplies its existing caller-owned fact interface on the new ABI.
p=f/'oracles/test_x86_memory_read_host.c';t=p.read_text();(d/'test_x86_memory_read_host-before.c').write_text(t)
a='    struct x86_sim_register_state state,initial;\n    for (unsigned c=0;c<4;c++)';b='''    struct x86_sim_register_state state,initial;
    __u8 fact_tags[47]={0};void *fact_pointers[47]={0};
    struct kprog_x86_stack_fact facts[47];
    for (unsigned i=0;i<47;i++) { facts[i].tag=&fact_tags[i];facts[i].pointer=&fact_pointers[i]; }
    for (unsigned c=0;c<4;c++)''';assert t.count(a)==1;t=t.replace(a,b)
t=t.replace('kprog_x86_read_mem_value(&state,tags[t]==4?&arena:NULL,capacity,','kprog_x86_read_mem_value(&state,tags[t]==4?&arena:NULL,facts,capacity,')
t=t.replace('kprog_x86_read_mem_value(&state,&arena,capacity,','kprog_x86_read_mem_value(&state,&arena,facts,capacity,')
t=t.replace('kprog_x86_read_mem_value(&state,NULL,0,','kprog_x86_read_mem_value(&state,NULL,NULL,0,')
t=t.replace('kprog_x86_read_mem_value(&state,&arena,64,','kprog_x86_read_mem_value(&state,&arena,NULL,64,')
p.write_text(t)
