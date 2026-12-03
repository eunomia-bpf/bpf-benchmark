from pathlib import Path
f=Path('/workspaces/repository/kprog/formal');d=Path('/workspaces/kprog-raw/formal73')
p=f/'oracles/test_x86_helpers_binding_host.c';t=p.read_text();(d/'test_x86_helpers_binding_host-before.c').write_text(t)
a='state.rdi.ptr=storage.b;state.rdi_tag=X86_SIM_TAG_STACK;';b='state.rdi.ptr=(void *)(intptr_t)-376;state.rdi_tag=X86_SIM_TAG_STACK;';assert t.count(a)==1;t=t.replace(a,b)
a='state.rdx.ptr=storage.b+4;state.rdx_tag=X86_SIM_TAG_STACK;';b='state.rdx.ptr=(void *)(intptr_t)(4-376);state.rdx_tag=X86_SIM_TAG_STACK;';assert t.count(a)==1;t=t.replace(a,b);p.write_text(t)
p=f/'oracles/test_x86_memory_read_host.c';t=p.read_text();a='state.gpr_cells[7].value.ptr=memory+256+at-3;state.gpr_cells[7].tag=tags[t];';b='''state.gpr_cells[7].value.ptr=tags[t]==X86_SIM_TAG_STACK ?
            (void *)(intptr_t)(off-3) : (void *)(memory+256+at-3);
        state.gpr_cells[7].tag=tags[t];''';assert t.count(a)==1;t=t.replace(a,b);p.write_text(t)
p=f/'c/X86Memory.c';t=p.read_text().replace('(REG))\n\n\n#undef','(REG))\n\n#undef');p.write_text(t)
