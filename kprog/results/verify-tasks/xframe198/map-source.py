import sys,json
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xframe198');sys.path.insert(0,str(W/'kprog/x86'));import trusted_specializer as s
base=Path('/workspaces/kprog-raw/xframe196/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j');d=Path('/var/tmp/kprog-tmp/xframe198/mapping');d.mkdir(parents=True,exist_ok=True)
row=Path('/workspaces/kprog-raw/xframe196/pilot.tsv').read_text().strip('\n').split('\t');meta=json.loads(Path(row[5]).read_text())
ins,functions,exit_addr,rodata=s.gen.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/xframe197/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j'))
text=s.gen.render_program('trusted_x86',ins,functions,kind=s.context_kind(meta['prog_type']),exit_addr=exit_addr,rodata16=rodata,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in meta['maps']],kernel_functions={})
text=s.x86_affine_ranges(text,[ins,*functions.values()],isa=s.gen);text=text.replace('#include "../x86_sim_local_bpf.h"','#include '+json.dumps(str(W/'kprog/x86/x86_sim_local_bpf.h')));marker=chr(10)+'x86_l_';text=text.replace(marker,chr(10)+chr(10).join(s.x86_range_identity_declarations())+'x86_l_',1)
(d/'trusted_x86.bpf.c').write_text(text)
print('reconstructed lines',len(text.splitlines()))
