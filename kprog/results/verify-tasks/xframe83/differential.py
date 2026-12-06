import json,random,subprocess,sys,time
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-xframe81');sys.path.insert(0,str(w/'kprog'))
import verifier_shaping as new
namespace=dict(new.__dict__)
source=subprocess.run(['git','show','12eece1317:kprog/verifier_shaping.py'],cwd=w,stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True).stdout
exec(compile(source,'12eece1317:kprog/verifier_shaping.py','exec'),namespace)
rng=random.Random(83);started=time.time()
for case in range(1000):
 head='---\nname: frame\nstack:\n'+''.join(f'  - {{ id: {i}, type: spill-slot, size: 8, alignment: 8 }}\n' for i in range(5))+'body:             |\n'
 body=[]
 for n in range(7):
  targets=sorted(set(rng.randrange(7) for _ in range(rng.randrange(3))))
  body.append(f'  bb.{n}:\n'+('    successors: '+', '.join('%bb.'+str(t) for t in targets)+'\n' if targets else ''))
  for _ in range(6):
   slot=rng.randrange(5);reg=rng.randrange(1,9)
   choices=[f'$r{reg} = LDD %stack.{slot}, 0',f'$w{reg} = LDW32 %stack.{slot}, 0',f'STD $r{reg}, %stack.{slot}, 0',f'STW32 $w{reg}, %stack.{slot}, 0',f'STX $r{reg}, %stack.{slot}, 0',f'$r{reg} = ADD_ri $r{reg}, 8',f'$r{reg} = MOV_ri 7']
   body.append('    '+rng.choice(choices)+'\n')
 text=head+''.join(body)
 a=namespace['rematerialize_frame_values'](text,lifetimes=True);b=new.rematerialize_frame_values(text,lifetimes=True)
 if a!=b:raise AssertionError(f'difference at case {case}')
report=dict(reference='12eece1317',cases=1000,differences=0,seconds=time.time()-started)
Path('/workspaces/kprog-raw/xframe83/differential.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
