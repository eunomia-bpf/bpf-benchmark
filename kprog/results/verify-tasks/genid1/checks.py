"""Synthetic generation-state checks; no compiler or checker is invoked."""
import importlib.util,json,tempfile
from pathlib import Path
ROOT=Path('/var/tmp/kprog-worktrees/kprog-genid1')
spec=importlib.util.spec_from_file_location('gen',ROOT/'kprog/verify/gen.py')
g=importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
row=['run','app','post-unit','entry','native','meta']
calls=[]
def generate(row,out,scratch,identity):
 p=Path(out)/'run-post-unit'; p.mkdir(exist_ok=True)
 f=p/'gen.json'
 if not f.exists():
  calls.append(identity)
  f.write_text(json.dumps(dict(status='generated',source_commit=identity[0],source_content=identity[2],original_record=len(calls))))
  (p/'product').write_text(str(len(calls)))
 return p.name,'generated'
g.one_unlocked=generate
checks=[]
with tempfile.TemporaryDirectory(prefix='genid1-') as temp:
 out=Path(temp); d=out/'run-post-unit'
 def run(identities):
  sequence=iter(identities); g.source_identity=lambda row:next(sequence)
  return g.one(row,out,out/'scratch')
 a=('head-a','diff-a','content-a'); committed=('head-b','','content-a'); changed=('head-b','diff-b','content-b')
 run([a,committed])
 assert len(calls)==1 and not list(d.glob('attempt-*'))
 checks.append('commit during generation: one generation')
 run([committed,committed])
 assert len(calls)==1 and json.loads((d/'gen.json').read_text())['source_identity_history'][-1]['reused']
 checks.append('same content across calls: reuse')
 run([committed,changed,changed,changed])
 assert len(calls)==2 and (d/'attempt-1/product').read_text()=='1'
 checks.append('content changes during generation: retry and preserve earlier record')
 c=('head-c','','content-c')
 run([c,c])
 assert len(calls)==3 and (d/'attempt-2/product').read_text()=='2'
 assert json.loads((d/'attempt-1/gen.json').read_text())['original_record']==1
 checks.append('later content change: preserve both archived generations')
 (d/'gen.json').write_text(json.dumps(dict(status='generated',legacy_record='kept')))
 run([c,c])
 assert json.loads((d/'attempt-3/gen.json').read_text())['legacy_record']=='kept'
 checks.append('legacy identity: retain record before generation')
print(json.dumps(dict(passed=len(checks),checks=checks),indent=2))
