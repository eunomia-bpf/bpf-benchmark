import sys,json,subprocess,types,hashlib
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-xregress3')
sys.path[:0]=[str(w/'kprog'),str(w/'kprog/x86/micro-prog')]
import verifier_shaping as old
import generate_micro_sim_proofs as gen
from trusted_generation import context_kind
from trusted_service import normalize
head=subprocess.check_output(['git','-C',str(w),'rev-parse','master'],text=True).strip()
source=subprocess.check_output(['git','-C',str(w),'show',head+':kprog/verifier_shaping.py'],text=True)
new=types.ModuleType('merge_shaping');new.__file__=str(w/'kprog/verifier_shaping.py');exec(compile(source,new.__file__,'exec'),new.__dict__)
records=[]
for row in [l.split('\t') for l in Path('/workspaces/kprog-raw/xregress3/requests.tsv').read_text().splitlines()]:
 key=row[0]+'-'+row[2];d=Path('/workspaces/kprog-raw/xregress3/master-tags/gen')/key
 insns,funcs,end,rodata=gen.parse_native_linked_program('trusted_x86',d)
 md=normalize(json.loads(Path(row[5]).read_text()));kind=context_kind(md['prog_type'])
 text=gen.render_program('trusted_x86',insns,funcs,kind=kind,exit_addr=end,rodata16=rodata,program_section=md['section'],trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in md['maps']])
 before=old.x86_affine_ranges(text,[insns,*funcs.values()],isa=gen)
 after=new.x86_affine_ranges(new.x86_context_layout(text,kind=kind),[insns,*funcs.values()],isa=gen)
 records.append(dict(post=row[2],kind=kind,same=before==after,before_sha256=hashlib.sha256(before.encode()).hexdigest(),after_sha256=hashlib.sha256(after.encode()).hexdigest()))
 print(row[2],kind,before==after,flush=True)
Path('/workspaces/kprog-raw/xregress3/merge-render.json').write_text(json.dumps(dict(master=head,records=records),indent=2))
