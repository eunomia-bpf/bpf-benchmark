from pathlib import Path
import sys,importlib.util,shutil,json
W=Path('/var/tmp/kprog-worktrees/kprog-achain10');R=Path('/workspaces/kprog-raw/achain10');D=Path('/var/tmp/kprog-tmp/achain10');D.mkdir(parents=True,exist_ok=True)
p=W/'kprog/arm64/trusted_specializer.py';s=importlib.util.spec_from_file_location('local_specializer',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
rec=json.loads(Path('/workspaces/kprog-raw/achain9/candidate-record.json').read_text());A=Path(rec['B']).parent
shutil.copyfile(A/'trusted_arm64.proof.o',D/'trusted_arm64.proof.o')
req=Path('/workspaces/kprog-raw/achain9/request.tsv').read_text().splitlines()[0].split('	');native=Path(req[4]);metadata=json.loads(Path(req[5]).read_text())
functions,rodata=m.gen.parse_native_linked_program(m.gen.Bench('trusted_arm64',req[3],'raw'),D)
functions=m.arm64_section_map_relocations(functions,native,metadata['maps'],isa=m.gen)
text=m.gen.render_program('trusted_arm64',req[3],functions,m.context_kind(metadata['prog_type']),rodata16=rodata,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=x['name'],value_offset=x.get('value_offset'),map_type=x['map_type'],value_size=x['value_size']) for x in metadata['maps']])
text=m.arm64_masked_ranges(text,functions,isa=m.gen)
(D/'post-pG39bL.c').write_text(text)
print('reconstructed source lines',len(text.splitlines()))
