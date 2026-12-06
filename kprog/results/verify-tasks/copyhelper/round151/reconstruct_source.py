import sys,importlib.util,json
from pathlib import Path
r=Path('/var/tmp/kprog-worktrees/kprog-copyhelper151');sys.path[:0]=[str(r/'kprog'),str(r/'kprog/x86/micro-prog')]
s=importlib.util.spec_from_file_location('reconstruct',r/'kprog/x86/trusted_specializer.py');m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
g=m.gen
root=Path('/workspaces/kprog-raw/copyhelper151/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp');art=json.loads((root/'artifacts.json').read_text())
a,f,e,ro=g.parse_native_linked_program('trusted_x86',root)
text=g.render_program('trusted_x86',a,f,kind='raw',exit_addr=e,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=x['name'],value_offset=x.get('value_offset')) for x in art['maps']],kernel_functions={})
text=m.x86_affine_ranges(text,[a,*f.values()],isa=g)
text=text.replace('#include "../x86_sim_local_bpf.h"','#include '+json.dumps('/var/tmp/kprog-worktrees/kprog-copyhelper151/kprog/x86/x86_sim_local_bpf.h'))
text=text.replace('\nx86_l_','\n'+'\n'.join(m.x86_range_identity_declarations())+'x86_l_',1)
out=Path('/var/tmp/kprog-tmp/copyhelper151/reconstructed.bpf.c');out.write_text(text)
print('reconstructed source lines',len(text.splitlines()))
import gzip,re
outrows=json.loads(Path('/workspaces/kprog-raw/copyhelper151/instruction-evidence.json').read_text())
source=text.splitlines()
for row in outrows['btf_rows']:
 if row['file'].endswith('.c'):
  row['source_statement_matches']=source[row['line']-1].strip()==row['text'].strip()
  row['P']=next((v.strip() for v in reversed(source[:row['line']]) if re.search(r'/\* 0x[0-9a-f]+:',v)),None)
Path('/workspaces/kprog-raw/copyhelper151/instruction-evidence.json').write_text(json.dumps(outrows,indent=2)+'\n')
with gzip.open('/workspaces/kprog-raw/copyhelper151/reconstructed.bpf.c.gz','wt') as f:f.write(text)
for row in outrows['btf_rows']:
 if row.get('P'):print(row['B'],row['P'],'statement matches',row['source_statement_matches'])
