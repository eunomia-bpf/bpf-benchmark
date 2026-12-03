from pathlib import Path
f=Path('/workspaces/repository/kprog/formal')
p=f/'oracles/test_x86_inline_binding_host.c';t=p.read_text()
a='''int selected=!released && code==8 && !(index&7);
		if (selected) {
			binding.values[index/8].tag=&tag;
			binding.values[index/8].pointer=tag==4 ? &pointer : NULL;
		}
		struct x86_sim_stack_value value=x86_sim_inline_stack_values_read(&binding,index,width);
		check(value.tag==(selected?tag:0) && value.pointer==(selected && tag==4?pointer:NULL),"inline lazy ghost references");'''
b='''int selected=!released && (code==1 || code==2 || code==4 || code==8) && !(index&7);
		int saved=selected && code==8 && tag!=X86_SIM_TAG_SCALAR && tag<X86_SIM_TAG_SPILLED_U8;
		if (selected) {
			binding.values[index/8].tag=&tag;
			binding.values[index/8].pointer=saved ? &pointer : NULL;
		}
		struct x86_sim_stack_value value=x86_sim_inline_stack_values_read(&binding,index,width);
		check(value.tag==(saved?tag:0) && value.pointer==(saved?pointer:NULL),"inline lazy ghost references");'''
assert t.count(a)==1;p.write_text(t.replace(a,b))
p=f/'oracles/test_x86_memory_read_host.c';t=p.read_text();a='p->state.abi_kind=X86_SIM_ABI_KIND_RAW;p->state.gpr_cells[6].value.ptr=mem+page-8;';b='p->state.abi_kind=X86_SIM_ABI_KIND_RAW;p->state.gpr_cells[6].value.ptr=(void *)(intptr_t)-16;';assert t.count(a)==1;p.write_text(t.replace(a,b))
