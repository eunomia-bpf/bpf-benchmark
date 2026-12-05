import sys,json
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-copyhelper84');sys.path[:0]=[str(root/'kprog'),str(root/'kprog/x86')]
import trusted_specializer as s
from trusted_service import normalize
r=Path('/workspaces/kprog-raw/copyhelper79/requests.tsv').read_text().splitlines()[0].split('\t');meta=normalize(json.loads(Path(r[5]).read_text()));out=Path('/var/tmp/kprog-tmp/copyhelper84')
(out/'trusted_x86.proof.o').symlink_to('/workspaces/kprog-raw/copyhelper79/gen-x86/'+r[0]+'-'+r[2]+'/trusted_x86.proof.o')
i,f,e,ro=s.gen.parse_native_linked_program('trusted_x86',out)
original=s.gen.x86_strided_copy_loops
def inspect(*a,**kw):
 result=original(*a,**kw)
 (out/'strided-matches.json').write_text(json.dumps({hex(k):dict(index=v[1],counter=v[2],mask=v[3],native=[i.raw for i in v[0]]) for k,v in result.items()},indent=2)+'\n')
 tests={}
 for pc,plan in result.items():
  assert pc not in original(*a,**(kw | {'incoming':set(kw.get('incoming',())) | {plan[0][2].addr}}))
  assert pc not in original(a[0],{},**kw)
  from dataclasses import replace
  changed=[replace(i,operands=(i.operands[0],'0x18')) if i.addr==plan[0][4].addr else i for i in a[0]]
  assert pc not in original(changed,a[1],**kw)
  tests[hex(pc)]=dict(interior_entry='rejected',missing_invariant='rejected',changed_stride='rejected')
 (out/'matcher-check.json').write_text(json.dumps(tests,indent=2)+'\n')
 return result
s.gen.x86_strided_copy_loops=inspect
t=s.gen.render_program('trusted_x86',i,f,kind=s.context_kind(meta['prog_type']),exit_addr=e,rodata16=ro,program_section=meta['section'],trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in meta['maps']],kernel_functions={})
t=s.x86_affine_ranges(t,[i,*f.values()],isa=s.gen)
t=t.replace('#include "../x86_sim_local_bpf.h"','#include '+json.dumps(str(root/'kprog/x86/x86_sim_local_bpf.h')))
t=t.replace('\nx86_l_','\n'+'\n'.join(s.x86_range_identity_declarations())+'x86_l_',1)
(out/'source.c').write_text(t)
print('source mapping regenerated')
