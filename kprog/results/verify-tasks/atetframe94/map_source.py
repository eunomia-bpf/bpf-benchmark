import sys,json,importlib.util
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-atetframe94')
spec=importlib.util.spec_from_file_location('ts',root/'kprog/arm64/trusted_specializer.py');ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
records={'named':{'post':'post-JJoagQ','B':'/workspaces/kprog-raw/atetframe86/recovery88/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o'}}
for r in records.values():
 if r['post']!='post-JJoagQ':continue
 directory=Path(r['B']).parent
 a=json.loads((directory/'artifacts.json').read_text());g=json.loads((directory/'gen.json').read_text())
 functions,rodata=ts.gen.parse_native_linked_program(ts.gen.Bench('trusted_arm64',g['entry'],'raw'),directory)
 functions=ts.arm64_section_map_relocations(functions,directory/'trusted_arm64.proof.o',a['maps'],isa=ts.gen)
 text=ts.gen.render_program('trusted_arm64',g['entry'],functions,a['context_kind'],rodata16=rodata,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in a['maps']])
 text=ts.arm64_masked_ranges(text,functions,isa=ts.gen)
 p=Path('/var/tmp/kprog-tmp/atetframe94');p.mkdir(parents=True,exist_ok=True);(p/(r['post']+'.c')).write_text(text)
