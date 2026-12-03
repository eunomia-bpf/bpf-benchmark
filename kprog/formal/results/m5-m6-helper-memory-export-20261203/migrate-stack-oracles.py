from pathlib import Path
f=Path('/workspaces/repository/kprog/formal');d=Path('/workspaces/kprog-raw/formal73')
p=f/'oracles/test_x86_inline_binding_host.c';t=p.read_text();(d/'test_x86_inline_binding_host-before.c').write_text(t)
a='if (t==4) state.gpr_cells[i].value.ptr = (void *)&state.stack_mem.b[(i*7U)%X86_SIM_STACK_BYTES];';b='if (t==4) state.gpr_cells[i].value.ptr = (void *)(intptr_t)((__s64)((i*7U)%X86_SIM_STACK_BYTES)-X86_SIM_STACK_BYTES);';assert t.count(a)==1;p.write_text(t.replace(a,b))
p=f/'oracles/test_x86_memory_read_host.c';t=p.read_text()
replacements={
'state.gpr_cells[7].value.ptr=memory+256+at-3;state.gpr_cells[7].tag=tags[t];':'state.gpr_cells[7].value.ptr=tags[t]==X86_SIM_TAG_STACK ?\n            (void *)(intptr_t)(off-3) : (void *)(memory+256+at-3);\n        state.gpr_cells[7].tag=tags[t];',
'int replaced=indexed && tags[t]==4 && released;':'int replaced=tags[t]==X86_SIM_TAG_STACK && released;',
'initial.gpr_cells[src].value.ptr=bytes+8;initial.gpr_cells[src].tag=tags[ti];':'initial.gpr_cells[src].value.ptr=tags[ti]==X86_SIM_TAG_STACK ?\n            (void *)(intptr_t)(8-64) : (void *)(bytes+8);\n        initial.gpr_cells[src].tag=tags[ti];',
'state.gpr_cells[7].tag=4;state.gpr_cells[7].value.ptr=(void *)fault_address;':'state.gpr_cells[7].tag=4;state.gpr_cells[7].value.ptr=(void *)(intptr_t)-64;',
'state.gpr_cells[6].value.ptr=bytes+64+at-3;state.gpr_cells[6].tag=tags[ti];imm=3-index;':'state.gpr_cells[6].value.ptr=tags[ti]==X86_SIM_TAG_STACK ?\n                (void *)(intptr_t)(off-3) : (void *)(bytes+64+at-3);\n            state.gpr_cells[6].tag=tags[ti];imm=3-index;',
'state.gpr_cells[6].value.ptr=bytes+64+at-disp-indexed;state.gpr_cells[6].tag=tag;':'state.gpr_cells[6].value.ptr=tag==X86_SIM_TAG_STACK ?\n            (void *)(intptr_t)(off-disp-indexed) : (void *)(bytes+64+at-disp-indexed);\n        state.gpr_cells[6].tag=tag;',
'for (unsigned i=0;i<47;i++) { ft[i]=4;fp[i]=bytes+i; }':'for (unsigned i=0;i<47;i++) { ft[i]=4;fp[i]=(void *)(intptr_t)((__s64)i*8-capacity); }',
'if ((route==0 || (route==1 && tag==4 && indexed)) && off<sp) {':'if ((route==0 || (route==1 && tag==4)) && off<sp) {',
'                value=choice & (n==8?~0ULL:(1ULL<<(8*n))-1);draws++;\n            }':'                value=choice & (n==8?~0ULL:(1ULL<<(8*n))-1);draws++;\n            } else if ((route==0 || (route==1 && tag==4)) && n==8 && !(at%8))\n                value=state.native_stack_base+(__u64)off;',
's->gpr_cells[6].tag=4;s->gpr_cells[6].value.ptr=(void *)((uintptr_t)mem-indexed);':'s->gpr_cells[6].tag=4;s->gpr_cells[6].value.ptr=(void *)(intptr_t)-(__s64)indexed;',
'            kprog_x86_cmov_mem(s,NULL,NULL,0,0,6,4,':'            struct kprog_x86_arena arena={.b=mem};\n            kprog_x86_cmov_mem(s,&arena,NULL,0,0,6,4,'
}
for a,b in replacements.items():
 assert t.count(a)==1,(a,t.count(a));t=t.replace(a,b)
p.write_text(t)
