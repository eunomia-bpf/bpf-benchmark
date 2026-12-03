from pathlib import Path
root=Path('/workspaces/repository/kprog/formal')
d=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal42')
src=Path('/var/tmp/kprog-tmp/formal41/lean');dst=Path('/var/tmp/kprog-tmp/formal42/lean')
for f in src.rglob('*'):
 if f.is_file():
  target=dst/f.relative_to(src);target.parent.mkdir(parents=True,exist_ok=True)
  if not target.exists():target.symlink_to(f.resolve())
for name in ['X86ProducerGprLayout','X86ProducerInputReturn','X86ProducerGprAddress']:
 out=dst/'KProgFormal/ClightRefinement'/(name+'.olean')
 if out.is_symlink():out.unlink()
run=(root/'results/m5-producer-first-input-tagword-20261203/run.py').read_text().replace('/var/tmp/kprog-tmp/formal41/lean','/var/tmp/kprog-tmp/formal42/lean')
(d/'run.py').write_text(run)
