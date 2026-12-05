import sys,re,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[4]));import verifier_shaping as v
p=Path('/var/tmp/kprog-tmp/copyhelper60/rematerialized.mir');docs=p.read_text().split('\n---\n');di=next(i for i,d in enumerate(docs) if 'body:             |' in d);d=docs[di];blocks=v.machine_blocks(d.split('body:             |',1)[1]);store=blocks[21528]['lines'][5];load=blocks[21696]['lines'][3];assert store.strip()=='STD killed $r1, %stack.362, 0';assert load.strip().startswith('$r3 = LDD %stack.362, 0')
assert '@__x86_sim_stack_arena' in blocks[21528]['lines'][3] and 'ADD_ri killed $r1, 296' in blocks[21528]['lines'][4]
d=d.replace(store+'\n','',1).replace(load+'\n','    $r3 = LD_imm64 @__x86_sim_stack_arena\n    $r3 = ADD_ri killed $r3, 296\n',1)
d,narrow=v.narrow_scalar_storage(d);d,reused=v.reuse_frame_storage(d);docs[di]=d
Path('/var/tmp/kprog-tmp/copyhelper60/rematerialized-next.mir').write_text('\n---\n'.join(docs));Path('/workspaces/kprog-raw/copyhelper60/next-notes.json').write_text(json.dumps(dict(narrow=narrow,reused=reused),indent=2));print('next rematerialization; narrow',str(narrow)[:180],'reuse',str(reused)[:180])
