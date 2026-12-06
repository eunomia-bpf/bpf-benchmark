import json,importlib.util,re
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-aframe156');R=Path('/workspaces/kprog-raw/aframe156')
spec=importlib.util.spec_from_file_location('ts',root/'kprog/arm64/trusted_specializer.py');ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
directory=Path('/workspaces/kprog-raw/aframe154/gen/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY')
a=json.loads((directory/'artifacts.json').read_text());g=json.loads((directory/'gen.json').read_text())
functions,rodata=ts.gen.parse_native_linked_program(ts.gen.Bench('trusted_arm64',g['entry'],'raw'),directory)
functions=ts.arm64_section_map_relocations(functions,directory/'trusted_arm64.proof.o',a['maps'],isa=ts.gen)
text=ts.gen.render_program('trusted_arm64',g['entry'],functions,a['context_kind'],rodata16=rodata,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in a['maps']])
text=ts.arm64_masked_ranges(text,functions,isa=ts.gen)
p=Path('/var/tmp/kprog-tmp/aframe156');p.mkdir(parents=True,exist_ok=True);(p/'post-TNNfTY.c').write_text(text)
rows=json.loads((R/'source-map.json').read_text());src=text.splitlines()
for row in rows:
 at=row['line'];row['reconstruction_matches_BTF_line']=src[at-1]==row['text'] if at<=len(src) else False
 row['P']=next((v.strip() for v in reversed(src[max(0,at-150):at]) if re.search(r'/\* 0x[0-9a-f]+:',v)),None)
(R/'source-map.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(next(x for x in rows if x['B']==11031)))
