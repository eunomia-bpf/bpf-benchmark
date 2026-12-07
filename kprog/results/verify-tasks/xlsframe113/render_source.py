from pathlib import Path
import sys,json,hashlib
W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe113')
sys.path.insert(0,str(W/'kprog/x86'))
import trusted_specializer as t
G=t.gen
O=Path('/workspaces/kprog-raw/xlsframe112/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v')
ins,functions,end,ro=G.parse_native_linked_program('trusted_x86',O)
text=G.render_program('trusted_x86',ins,functions,kind='raw',exit_addr=end,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in json.loads((O/'artifacts.json').read_text())['maps']])
text=t.x86_affine_ranges(text,[ins,*functions.values()],isa=G)
text=t.x86_dead_join_values(text,ins,isa=G,exit_addr=end) if not functions else text
text=text.replace('#include "../x86_sim_local_bpf.h"','#include '+json.dumps('/var/tmp/kprog-worktrees/kprog-xlsframe112/kprog/x86/x86_sim_local_bpf.h'))
marker=chr(10)+'x86_l_'
text=text.replace(marker,chr(10)+chr(10).join(t.x86_range_identity_declarations())+'x86_l_',1)
P=Path('/var/tmp/kprog-tmp/xlsframe113');P.mkdir(parents=True,exist_ok=True);(P/'candidate.c').write_text(text)
a=json.loads((O/'artifacts.json').read_text());r=dict(reconstructed_C_sha256=hashlib.sha256(text.encode()).hexdigest(),retained_preprocessed_C_sha256=a['simulator_frontend']['source_sha256'],products='C and preprocessed C',lines=len(text.splitlines()))
Path('/workspaces/kprog-raw/xlsframe113/render-source.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
