from pathlib import Path
import importlib.util,inspect,json,sys
sys.path.insert(0,"/var/tmp/kprog-worktrees/kprog-xframe29/kprog")
p=Path('/var/tmp/kprog-worktrees/kprog-xframe29/kprog/verifier_shaping.py')
spec=importlib.util.spec_from_file_location('shaping',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
s=inspect.getsource(m.reuse_frame_storage);s=s[:s.index('    bits=')];s=s.replace('if len(slots)<2:return document,[]','if len(slots)<2:return dict(declared=len(declarations),eligible=len(slots),early=True)')
s+='    return dict(declared=len(declarations), eligible=len(slots), observed=len(observed), sizes={str(n):sum(sizes[x]==n for x in slots) for n in [4,8]})\n'
exec(s,m.__dict__)
obs=[]
for p in Path('/var/tmp/kprog-tmp/xframe29-analysis').glob('*/*.packed.mir'):
 for d in p.read_text().split('\n---\n'):
  if 'body:             |' in d:obs.append(dict(post=p.parent.name,**m.reuse_frame_storage(d)))
Path('/workspaces/kprog-raw/xframe29/eligibility.json').write_text(json.dumps(obs,indent=2));print(json.dumps(obs))
