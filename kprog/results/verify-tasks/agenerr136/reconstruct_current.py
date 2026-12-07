from pathlib import Path
import sys,json
W=Path('/var/tmp/kprog-worktrees/kprog-agenerr136'); sys.path.insert(0,str(W/'kprog/arm64'))
import trusted_specializer as a
from verifier_shaping import arm64_section_map_relocations,arm64_masked_ranges
R=Path('/workspaces/kprog-raw/agenerr136'); B=R/'candidate/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz'
req=(R/'requests.tsv').read_text().strip().split('\t'); meta=json.loads(Path(req[5]).read_text())
f,r=a.gen.parse_native_linked_program(a.gen.Bench('trusted_arm64',req[3],'raw'),B)
f=arm64_section_map_relocations(f,Path(req[4]),meta['maps'],isa=a.gen)
t=a.gen.render_program('trusted_arm64',req[3],f,a.context_kind(meta['prog_type']),rodata16=r,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in meta['maps']])
t=arm64_masked_ranges(t,f,isa=a.gen)
O=Path('/var/tmp/kprog-tmp/agenerr136');O.mkdir(parents=True,exist_ok=True);(O/'reconstructed.bpf.c').write_text(t)
print('reconstructed source lines',len(t.splitlines()))
