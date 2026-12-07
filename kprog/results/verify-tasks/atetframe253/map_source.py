import sys,json,importlib.util
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-atetframe253')
spec=importlib.util.spec_from_file_location('ts',root/'kprog/arm64/trusted_specializer.py');ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
records={str(i):v for i,v in enumerate(json.loads(Path('/workspaces/kprog-raw/atetframe250/load-results.json').read_text()))}
for r in records.values():
 if 'post-JJoagQ' not in r['key']:continue
 directory=Path(r['B']).parent
 a=json.loads((directory/'artifacts.json').read_text());g=json.loads((directory/'gen.json').read_text())
 functions,rodata=ts.gen.parse_native_linked_program(ts.gen.Bench('trusted_arm64',g['entry'],'raw'),directory)
 functions=ts.arm64_section_map_relocations(functions,directory/'trusted_arm64.proof.o',a['maps'],isa=ts.gen)
 text=ts.gen.render_program('trusted_arm64',g['entry'],functions,a['context_kind'],rodata16=rodata,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in a['maps']])
 text=ts.arm64_masked_ranges(text,functions,isa=ts.gen)
 p=Path('/var/tmp/kprog-tmp/atetframe253');p.mkdir(parents=True,exist_ok=True);(p/'post-JJoagQ.c').write_text(text)
