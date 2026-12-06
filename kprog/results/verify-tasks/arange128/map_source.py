import sys,json,importlib.util
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-arange128')
spec=importlib.util.spec_from_file_location('ts',root/'kprog/arm64/trusted_specializer.py');ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
custom=[]
original_plan=ts.gen.arm64_copy_region_plan
def capture_plan(plan,insns,*args,**kwargs):
 result=original_plan(plan,insns,*args,**kwargs)
 for item in result:
  while isinstance(item,tuple) and item[0]=='rename':item=item[3]
  if isinstance(item,tuple) and item[0]=='copy' and isinstance(item[2],str):
   custom.append({'P':hex(insns[item[1]].addr),'code':item[2],'absorbed':[hex(x) for x in sorted(item[3])]})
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
 p=Path('/var/tmp/kprog-tmp/arange128');p.mkdir(parents=True,exist_ok=True);(p/(r['post']+'.c')).write_text(text)

source=[x.strip() for x in text.splitlines()];ranges=[]
for entry in custom:
 needle=[x.strip() for x in entry['code'].splitlines()]
 matches=[i for i in range(len(source)-len(needle)+1) if source[i:i+len(needle)]==needle]
 for i in matches:ranges.append({'P':entry['P'],'line_start':i+1,'line_end':i+len(needle),'absorbed':entry['absorbed']})
Path('/workspaces/kprog-raw/arange128/custom-source-ranges.json').write_text(json.dumps(ranges,indent=2)+'\n')
print('custom plan regions',len(custom),'mapped',len(ranges))
