from pathlib import Path
import sys,json
W=Path('/var/tmp/kprog-worktrees/kprog-xframe205')
sys.path.insert(0,str(W/'kprog'))
from trusted_service import normalize
sys.path.insert(0,str(W/'kprog/x86'))
import trusted_specializer as t
G=Path('/workspaces/kprog-raw/xframe205/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j')
D=Path('/var/tmp/kprog-tmp/xframe206/mapping');D.mkdir(parents=True,exist_ok=True)
(D/'trusted_x86.proof.o').symlink_to(G/'trusted_x86.proof.o')
row=Path('/workspaces/kprog-raw/xframe205/pilot.tsv').read_text().strip().split('\t')
m=normalize(json.loads(Path(row[5]).read_text()));m['maps'].sort(key=lambda x:x['name'])
i,f,e,r=t.gen.parse_native_linked_program('trusted_x86',D)
s=t.gen.render_program('trusted_x86',i,f,kind=t.context_kind(m['prog_type']),exit_addr=e,rodata16=r,program_section=m['section'],trusted_map_bindings=[dict(native_symbol=x['name'],value_offset=x.get('value_offset')) for x in m['maps']])
s=t.x86_affine_ranges(s,[i,*f.values()],isa=t.gen)
s=s.replace('#include "../x86_sim_local_bpf.h"','#include '+json.dumps(str(W/'kprog/x86/x86_sim_local_bpf.h')))
marker=chr(10)+'x86_l_';s=s.replace(marker,chr(10)+chr(10).join(t.x86_range_identity_declarations())+'x86_l_',1)
(D/'trusted_x86.bpf.c').write_text(s)
print('reconstructed',len(s.splitlines()),'lines')
