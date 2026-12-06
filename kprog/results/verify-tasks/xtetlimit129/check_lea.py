import importlib.util,json,sys
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit129'); R=Path('/workspaces/kprog-raw/xtetlimit129');d=Path('/workspaces/kprog-raw/xtetlimit127/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
spec=importlib.util.spec_from_file_location('adapter',W/'kprog/x86/trusted_specializer.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
ins,funcs,end,ro=a.gen.parse_native_linked_program('trusted_x86',d);art=json.loads((d/'artifacts.json').read_text());states={}
old=a.gen.boolean_result_fold
def capture(ii,ss,*args,**kw):
 states.update(ss);fact=old(ii,ss,*args,**kw)
 if fact:(R/('fold-'+str(kw.get('unrolled',False))+'.json')).write_text(json.dumps(fact,indent=2)+'\n')
 return fact
a.gen.boolean_result_fold=capture
text=a.gen.render_program('trusted_x86',ins,funcs,kind='raw',exit_addr=end,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in art['maps']],kernel_functions={})



from dataclasses import replace
from x86_abi import TAG_SCALAR, TAG_MAP_VALUE, TAG_STACK
sites=a.gen.scalar_address_values(ins,states,isa=a.gen)
assert sites[0x169e][-1] == 32 and sites[0x2175][-1] == 32
regs=(*dict.fromkeys(r[0] for r in a.gen.REGS.values()),'X86_XMM0')
site=next(i for i in ins if i.addr==0x169e)
state=next(s for (_,pc),s in states.items() if pc==site.addr)
assert not a.gen.scalar_address_values([site],{},isa=a.gen)
for reg in ['X86_RAX','X86_RBX']:
 for tag in [0,TAG_MAP_VALUE,TAG_STACK,TAG_SCALAR|TAG_MAP_VALUE]:
  tags=list(state.tags);tags[regs.index(reg)]=tag
  altered=replace(state,tags=tuple(tags))
  assert not a.gen.scalar_address_values([site],{(0,site.addr):state,(1,site.addr):altered},isa=a.gen)
for dst in ['si','sil','rsp']:
 assert not a.gen.scalar_address_values([replace(site,operands=(dst,site.operands[1]))],{(0,site.addr):state},isa=a.gen)
assert not a.gen.scalar_address_values([replace(site,reloc_symbol='map')],{(0,site.addr):state},isa=a.gen)
assert 'scalar LEA' in text
(R/'lea-recognition.json').write_text(json.dumps(dict(selected={hex(k):v for k,v in sites.items()},missing_context_rejected=True,mixed_pointer_contexts_rejected=True,partial_writes_rejected=True,relocations_rejected=True),indent=2)+'\n')
print('LEA recognition and exclusions passed; selected',len(sites),'word destinations',sum(v[-1]==32 for v in sites.values()))


assert 0x16d5 in sites and sites[0x16d5][-1] == 64
for address in ['[rax*4+0x4]', '[rax*4-0x4]', '[rax*4+0XFF]', '[rax*4+12]']:
 assert a.gen.scalar_address_values([replace(site,operands=('rsi',address))],{(0,site.addr):state},isa=a.gen)
for address in ['[eax*4+0x4]', '[unknown*4+0x4]']:
 assert not a.gen.scalar_address_values([replace(site,operands=('rsi',address))],{(0,site.addr):state},isa=a.gen)
print('hexadecimal displacement recognition and partial-address exclusions passed; P0x16d5 selected')
