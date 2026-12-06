from pathlib import Path
import json,importlib.util,re
root=Path('/var/tmp/kprog-worktrees/kprog-arange123');R=Path('/workspaces/kprog-raw/arange124')
spec=importlib.util.spec_from_file_location('ts',root/'kprog/arm64/trusted_specializer.py');ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
d=Path('/workspaces/kprog-raw/arange123/gen/arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR')
a=json.loads((d/'artifacts.json').read_text());g=json.loads((d/'gen.json').read_text())
functions,rodata=ts.gen.parse_native_linked_program(ts.gen.Bench('trusted_arm64',g['entry'],'raw'),d)
functions=ts.arm64_section_map_relocations(functions,d/'trusted_arm64.proof.o',a['maps'],isa=ts.gen)
text=ts.gen.render_program('trusted_arm64',g['entry'],functions,a['context_kind'],rodata16=rodata,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in a['maps']])
text=ts.arm64_masked_ranges(text,functions,isa=ts.gen)
scratch=Path('/var/tmp/kprog-tmp/arange124');scratch.mkdir(parents=True,exist_ok=True);(scratch/'post-3JT6pR.c').write_text(text)
rows={};last=None
for number,line in enumerate(text.splitlines(),1):
 m=re.search(r'/\* (0x[0-9a-f]+):\s*(.*?)\s*\*/',line)
 if m:last=dict(P=m[1],native=m[2])
 if last:rows[str(number)]=dict(last,text=line.strip())
(R/'generated-line-map.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
print('reconstructed source lines',len(text.splitlines()))
