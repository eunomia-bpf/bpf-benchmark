import sys,json,importlib.util
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-arange134')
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
  altered_origin=[replace(i,operands=('x24','x11','#0x8')) if i.addr==0xba8 else i for i in insns]
  assert original_plan(plan,altered_origin,*args,**kwargs)==plan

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
 native=[dict(line=i+1,P=l.strip()) for i,l in enumerate(text.splitlines()) if '/* 0x' in l]
 Path('/workspaces/kprog-raw/arange134/native-line-map.json').write_text(json.dumps(native,indent=2)+'\n')
 p=Path('/var/tmp/kprog-tmp/arange134');p.mkdir(parents=True,exist_ok=True);(p/(r['post']+'.c')).write_text(text)


assert len(contracts)==1, len(contracts)
assert any("__a64_store_tag == ARM64_SIM_TAG_STACK" in x["text"] for x in custom)
assert any("__a64_store_tag == ARM64_SIM_TAG_RETURN" in x["text"] for x in custom)
Path("/workspaces/kprog-raw/arange134/matcher-test.json").write_text(json.dumps(dict(status="passed",matched_regions=len(contracts),negative_cases=["changed saved-base initializer", "loop writes source X2", "loop writes origin X24"],custom_pcs=[x["pc"] for x in custom]),indent=2)+"\n")
print("matcher: one region; three altered inputs retain the original plan")

entry=next(x['text'] for x in custom if x['pc']=='0xb94')
store=next(x['text'] for x in custom if x['pc']=='0xba0')
assert entry.count('ARM64_SIM_L_ADDRESS_OPACITY(__a64_copy_store_origin)') == 1
assert '__a64_store_offset = __a64_copy_store_origin' in store
assert 'ARM64_SIM_L_ADDRESS_OPACITY(__a64_store_offset)' not in store
Path('/workspaces/kprog-raw/arange134/origin-test.json').write_text(json.dumps(dict(status='passed',origin_snapshot='outside backedge',store_bound='unchanged',negative_cases=['changed saved-base initializer','loop writes source X2','loop writes origin X24']))+'\n')
print('origin snapshot: rendered loop lifetime and existing negative match cases passed')
