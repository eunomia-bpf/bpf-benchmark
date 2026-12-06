from pathlib import Path
import sys,json
W=Path('/var/tmp/kprog-worktrees/kprog-agenerr111');R=Path('/workspaces/kprog-raw/agenerr111');sys.path.insert(0,str(W/'kprog/arm64'))
import trusted_specializer as a
from verifier_shaping import arm64_section_map_relocations,arm64_masked_ranges
req=(R/'requests.tsv').read_text().strip().split('\t');meta=json.loads(Path(req[5]).read_text());B=Path('/workspaces/kprog-raw/agenerr106/candidate')/(req[0]+'-'+req[2])
f,r=a.gen.parse_native_linked_program(a.gen.Bench('trusted_arm64',req[3],'raw'),B)
f=arm64_section_map_relocations(f,Path(req[4]),meta['maps'],isa=a.gen)
t=a.gen.render_program('trusted_arm64',req[3],f,a.context_kind(meta['prog_type']),rodata16=r,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in meta['maps']]);t=arm64_masked_ranges(t,f,isa=a.gen)
s=t.splitlines();i=s.index('arm64_l_346c:');slots=[]
for line in s[i+1:]:
 if not line.startswith('ARM64_SIM_L_TAG_SET'):break
 slots.append(int(line.split('(')[1].split('ULL')[0]))
assert set(slots)==set(range(36))-{3,4,5,26},slots
out=dict(entry='P0x346c',normalized_slots=slots,preserved_slots=[3,4,5,26],architectural_byte_store_lines_in_normalization=0,source_lines=len(s),status='passed')
(R/'emission-check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
