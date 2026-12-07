import sys,json,hashlib
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit147');raw=Path('/workspaces/kprog-raw/xtetlimit147');scratch=Path('/var/tmp/kprog-tmp/xtetlimit147')
sys.path.insert(0,str(root/'kprog/x86'))
import trusted_specializer as sp
row=(raw/'pair-requests.tsv').read_text().splitlines()[0].split('\t');metadata=json.loads(Path(row[5]).read_text());artdir=raw/'candidate-gen'/(row[0]+'-'+row[2])
insns,functions,exit_addr,rodata=sp.gen.parse_native_linked_program('trusted_x86',artdir)
text=sp.gen.render_program('trusted_x86',insns,functions,kind=sp.context_kind(metadata['prog_type']),exit_addr=exit_addr,rodata16=rodata,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in metadata['maps']],kernel_functions={})
text=sp.x86_affine_ranges(text,[insns,*functions.values()],isa=sp.gen)
text=text.replace('#include "../x86_sim_local_bpf.h"','#include '+json.dumps(str(root/'kprog/x86/x86_sim_local_bpf.h')))
text=text.replace(chr(10)+'x86_l_',chr(10)+chr(10).join(sp.x86_range_identity_declarations())+'x86_l_',1)
(scratch/'trusted_x86.bpf.c').write_text(text)
original=json.loads((raw/'emission-checks.json').read_text())[0]['source_sha256']
current=hashlib.sha256(text.encode()).hexdigest()
(raw/'render-identity.json').write_text(json.dumps(dict(source_sha256=current,initial_generation_source_sha256=original,equal=current==original,lowering_markers=[line.strip() for line in text.splitlines() if 'exact min/borrow' in line]),indent=2)+'\n')
script=Path('/workspaces/kprog-raw/xtetlimit144/map-retained.py').read_text().replace('xtetlimit144','xtetlimit147').replace("source_commit='d3027ec42d'","source_commit='8f4c0461a7'")
exec(compile(script,'map-retained.py','exec'))
print('current renderer equals first emitted source:',current==original)
