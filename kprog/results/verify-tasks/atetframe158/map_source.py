import sys,json,importlib.util
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-atetframe156')
spec=importlib.util.spec_from_file_location('ts',root/'kprog/arm64/trusted_specializer.py');ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
directory=Path('/workspaces/kprog-raw/atetframe156/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA');a=json.loads((directory/'artifacts.json').read_text());g=json.loads((directory/'gen.json').read_text())
functions,rodata=ts.gen.parse_native_linked_program(ts.gen.Bench('trusted_arm64',g['entry'],'raw'),directory)
functions=ts.arm64_section_map_relocations(functions,directory/'trusted_arm64.proof.o',a['maps'],isa=ts.gen)
text=ts.gen.render_program('trusted_arm64',g['entry'],functions,a['context_kind'],rodata16=rodata,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in a['maps']])
text=ts.arm64_masked_ranges(text,functions,isa=ts.gen)
p=Path('/var/tmp/kprog-tmp/atetframe158');p.mkdir(parents=True,exist_ok=True);(p/'post-BZEDvA.c').write_text(text)
lines=text.splitlines();target=16371;snippet=[dict(line=i+1,text=lines[i]) for i in range(target-8,target+4)]
Path('/workspaces/kprog-raw/atetframe158/native-instruction-evidence.json').write_text(json.dumps(snippet,indent=2)+'\n');print('source reconstructed',len(lines),'lines; mapped snippet saved')
for x in snippet:
 if '/*' in x['text'] or 'ARM64_OP_LDP' in x['text']:print(x['line'],x['text'][:220])
