import sys,json,re,hashlib
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-agenerr88')
sys.path.insert(0,str(W/'kprog/arm64'))
import trusted_specializer as t
R=Path('/workspaces/kprog-raw/agenerr87')
req='arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz'
row=(R/'requests.tsv').read_text().strip().split('\t')
m=json.loads(Path(row[5]).read_text())
functions,rodata=t.gen.parse_native_linked_program(t.gen.Bench('trusted_arm64',row[3],'raw'),R/'candidate'/req)
native=Path(row[4]);functions=t.arm64_section_map_relocations(functions,native,m['maps'],isa=t.gen)
s=t.gen.render_program('trusted_arm64',row[3],functions,t.context_kind(m['prog_type']),rodata16=rodata,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=x['name'],value_offset=x.get('value_offset'),map_type=x['map_type'],value_size=x['value_size']) for x in m['maps']])
s=t.arm64_masked_ranges(s,functions,isa=t.gen)
Path('/var/tmp/kprog-tmp/agenerr88/reconstructed.c').write_text(s)
lines=s.splitlines(); selection=[]
for i in range(53535,53585):
 selection.append(dict(line=i+1,text=lines[i]))
out=dict(candidate='2d172060eccb4af374319e9dd3e4f1ee3e17cb76',native_sha256=hashlib.sha256(native.read_bytes()).hexdigest(),symbol=row[3],lines=selection)
Path('/workspaces/kprog-raw/agenerr88/source-mapping.json').write_text(json.dumps(out,indent=2)+'\n')
for i in range(53549,53561):print(f'{i+1}: {lines[i][:220]}')
