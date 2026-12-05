import sys,importlib.util,json
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-agenerr58');sys.path.insert(0,str(w/'kprog'))
spec=importlib.util.spec_from_file_location('specializer',w/'kprog/arm64/trusted_specializer.py');s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
from trusted_service import normalize
row=Path('/workspaces/kprog-raw/agenerr51/requests.tsv').read_text().strip().split('\t');meta=normalize(json.loads(Path(row[5]).read_text()));meta['maps'].sort(key=lambda x:x['name'])
d=Path('/workspaces/kprog-raw/agenerr51/candidate')/(row[0]+'-'+row[2]);g=s.gen
functions,rodata=g.parse_native_linked_program(g.Bench('trusted_arm64',row[3],'raw'),d)
functions=s.arm64_section_map_relocations(functions,Path(row[4]),meta['maps'],isa=g)
text=g.render_program('trusted_arm64',row[3],functions,s.context_kind(meta['prog_type']),rodata16=rodata,linked_exit=True,program_section=meta['section'],trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in meta['maps']])
text=s.arm64_masked_ranges(text,functions,isa=g)
p=Path('/var/tmp/kprog-tmp/agenerr58/trace.bpf.c');p.write_text(text)
print('Rendered source for instruction tracing:',len(text.splitlines()),'lines')
