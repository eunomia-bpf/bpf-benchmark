import sys,json,importlib.util
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-arange130')
spec=importlib.util.spec_from_file_location('ts',root/'kprog/arm64/trusted_specializer.py');ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
custom=[]
contracts=[]
original_plan=ts.gen.arm64_copy_region_plan
def capture_plan(plan,insns,*args,**kwargs):
 result=original_plan(plan,insns,*args,**kwargs)
 contract=original_plan.__globals__['copy_source_contract'](insns,kwargs['isa'],kwargs['source_states'])
 if contract:
  contract=dict(contract);contract['entries']=sorted(contract['entries']);contract['region']=sorted(contract['region'])
  contracts.append(contract)
  # Removing the saved-base initializer must leave the original plan intact.
  from dataclasses import replace
  altered=[replace(i,operands=('x24','xzr','[sp, #128]')) if i.addr==0x84c else i for i in insns]
  assert original_plan(plan,altered,*args,**kwargs)==plan
  altered_source=[replace(i,operands=('x2','x11','#0x8')) if i.addr==0xba8 else i for i in insns]
  assert original_plan(plan,altered_source,*args,**kwargs)==plan

 for item in result:
  if isinstance(item,tuple) and item[0]=='copy' and insns[item[1]].addr in {0xb94,0xba0}:
   custom.append(dict(pc=hex(insns[item[1]].addr),text=item[2]))
 return result
ts.gen.arm64_copy_region_plan=capture_plan
records={'representative':{'post':'post-3JT6pR','B':'/workspaces/kprog-raw/arange126/gen/arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR/trusted_arm64.bpf.o'}}
for r in records.values():
 if r['post']!='post-3JT6pR':continue
 directory=Path(r['B']).parent
 a=json.loads((directory/'artifacts.json').read_text());g=json.loads((directory/'gen.json').read_text())
 functions,rodata=ts.gen.parse_native_linked_program(ts.gen.Bench('trusted_arm64',g['entry'],'raw'),directory)
 functions=ts.arm64_section_map_relocations(functions,directory/'trusted_arm64.proof.o',a['maps'],isa=ts.gen)
 text=ts.gen.render_program('trusted_arm64',g['entry'],functions,a['context_kind'],rodata16=rodata,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in a['maps']])
 text=ts.arm64_masked_ranges(text,functions,isa=ts.gen)
 p=Path('/var/tmp/kprog-tmp/arange130');p.mkdir(parents=True,exist_ok=True);(p/(r['post']+'.c')).write_text(text)

assert text.count('ARM64_SIM_L_REG_TAG_INTO(__a64_copy_source_tag, ARM64_X2);') == 1
assert text.count('(OUTPUT) = __a64_copy_source;') == 1
assert text.count('__u8 __a64_copy_source_tag, __a64_copy_source;') == 1
assert len(custom)==2, custom
assert '__a64_copy_dest_base =' in custom[0]['text']
assert 'STACK_READ' not in custom[1]['text']
assert '__a64_copy_dest_base' in custom[1]['text']
assert text.count('__a64_copy_dest_base =')==1
Path('/workspaces/kprog-raw/arange130/rendering-check.json').write_text(json.dumps(dict(result='passed',regions=custom),indent=2)+'\n')
print('Rendering checked: one snapshot, eight-byte store reuses it; native MOV retained.')
assert contracts
Path('/workspaces/kprog-raw/arange130/contract-evidence.json').write_text(json.dumps(dict(contracts=contracts,changed_initializer='original plan retained',dominating_snapshot='P0xb94',back_edge='P0xbb0 to P0xb9c',native_saved_slot=-192),indent=2)+'\n')
# Compare complete actual frontend rendering with the retained candidate in memory.
import ast,subprocess,difflib
old_source=subprocess.check_output(['git','-C',str(root),'show','1b0b33e70d:kprog/verifier_shaping.py'],text=True)
node=next(n for n in ast.parse(old_source).body if isinstance(n,ast.FunctionDef) and n.name=='arm64_copy_region_plan')
namespace=dict(original_plan.__globals__)
exec(compile(ast.Module(body=[node],type_ignores=[]),'<retained-region-plan>','exec'),namespace)
ts.gen.arm64_copy_region_plan=namespace['arm64_copy_region_plan']
before=ts.gen.render_program('trusted_arm64',g['entry'],functions,a['context_kind'],rodata16=rodata,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in a['maps']])
before=ts.arm64_masked_ranges(before,functions,isa=ts.gen)
delta=''.join(difflib.unified_diff(before.splitlines(True),text.splitlines(True),fromfile='1b0b33e70d',tofile='source-selector-candidate'))
Path('/workspaces/kprog-raw/arange130/rendering-delta.patch').write_text(delta)
print('Actual frontend comparison:',len(delta.splitlines()),'diff lines')
