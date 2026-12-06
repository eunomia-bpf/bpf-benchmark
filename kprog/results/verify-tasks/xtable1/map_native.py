from pathlib import Path
import json,re,sys,hashlib
W=Path('/var/tmp/kprog-worktrees/kprog-xtable1');R=Path('/workspaces/kprog-raw/xtable1')
sys.path.insert(0,str(W/'kprog/x86'))
import trusted_specializer as a
from trusted_service import normalize
from verifier_shaping import x86_affine_ranges,x86_range_identity_declarations
records=json.loads((R/'comparisons.json').read_text()); evidence=json.loads((R/'instruction-evidence.json').read_text()); rows={r.split('\t')[2]:r.split('\t') for r in (R/'requests.tsv').read_text().splitlines()}
for rec,e in zip(records,evidence):
 g=Path(rec['object']).parent
 ins,funcs,exit_,ro=a.gen.parse_native_linked_program('trusted_x86',g)
 art=json.loads((g/'artifacts.json').read_text());md=normalize(json.loads(Path(rows[rec['post']][5]).read_text()))
 text=a.gen.render_program('trusted_x86',ins,funcs,kind=a.context_kind(md['prog_type']),exit_addr=exit_,rodata16=ro,program_section=md['section'],trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in art['maps']],kernel_functions={})
 text=x86_affine_ranges(text,[ins,*funcs.values()],isa=a.gen)
 text=text.replace('#include "../x86_sim_local_bpf.h"','#include '+json.dumps(str(W/'kprog/x86/x86_sim_local_bpf.h')))
 text=text.replace('\nx86_l_','\n'+'\n'.join(x86_range_identity_declarations())+'x86_l_',1)
 src=text.splitlines(); c=e['generated_btf'];ix=c['line']-1
 assert src[ix].strip()==c['text'].strip(),(rec['post'],c['line'])
 for j in range(ix,-1,-1):
  m=re.search(r'/\* 0x([a-f0-9]+): (.*?) \*/',src[j])
  if m:
   e['native']='P0x'+m[1]+' '+m[2];e['source_excerpt']=src[j:ix+2];break
 e['proof_sha256']=hashlib.sha256((g/'trusted_x86.proof.o').read_bytes()).hexdigest()
 print(rec['post'],e['native'],'source line matched')
(R/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
