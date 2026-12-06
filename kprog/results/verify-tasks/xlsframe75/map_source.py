from pathlib import Path
import sys,json,subprocess
w=Path('/var/tmp/kprog-worktrees/kprog-xlsframe72');sys.path.insert(0,str(w/'kprog/x86'));import trusted_specializer as t
from trusted_service import normalize
r=Path('/workspaces/kprog-raw/xlsframe75');g=Path('/workspaces/kprog-raw/xlsframe74/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v')
m=json.loads(Path('/workspaces/repository/corpus/results/x86_kvm_corpus_20261201_143829_608812/details/shim-logs/kprog-verdicts/post-LSEu4v/metadata.json').read_text());m=normalize(m)
i,f,e,ro=t.gen.parse_native_linked_program('trusted_x86',g)
s=t.gen.render_program('trusted_x86',i,f,kind=t.context_kind(m['prog_type']),exit_addr=e,rodata16=ro,program_section=m['section'],trusted_map_bindings=[dict(native_symbol=x['name'],value_offset=x.get('value_offset')) for x in m['maps']],kernel_functions={})
s=t.x86_affine_ranges(s,[i,*f.values()],isa=t.gen);s=s.replace('#include "../x86_sim_local_bpf.h"','#include '+json.dumps(str(w/'kprog/x86/x86_sim_local_bpf.h')));s=s.replace('\nx86_l_','\n'+'\n'.join(t.x86_range_identity_declarations())+'x86_l_',1)
a=s.splitlines();line=6798
label=next((a[k] for k in range(line-1,-1,-1) if a[k].startswith('x86_l_')),None)
d=dict(request='post-LSEu4v',instruction=6416,source_commit='cdbe6c87b9c251e3b8a1bb28c0dbd1f9ce5e9617',source_line=line,native_label=label,source_excerpt=[dict(line=k+1,text=a[k]) for k in range(line-6,line+2)])
(r/'source-evidence.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d))
