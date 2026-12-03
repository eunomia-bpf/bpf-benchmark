from pathlib import Path
root=Path('/workspaces/repository/kprog/formal')
d=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal41')
src=Path('/var/tmp/kprog-tmp/formal40/lean');dst=Path('/var/tmp/kprog-tmp/formal41/lean')
for f in src.rglob('*'):
 if f.is_file():
  target=dst/f.relative_to(src);target.parent.mkdir(parents=True,exist_ok=True)
  if not target.exists():target.symlink_to(f.resolve())
for name in ['X86ProducerFirstInput','X86ProducerFirstInputPrefix']:
 out=dst/'KProgFormal/ClightRefinement'/(name+'.olean')
 if out.is_symlink():out.unlink()
run=(root/'results/m5-producer-initial-prefix-tagword-20261203/run.py').read_text().replace('/var/tmp/kprog-tmp/formal40/lean','/var/tmp/kprog-tmp/formal41/lean')
(d/'run.py').write_text(run)
p=root/'KProgFormal/ClightRefinement/X86ProducerFirstInputPrefix.lean'
s=p.read_text()
s=s.replace('kind-6 external Callstate in618 transitions, preserving all constructed','kind-6 external Callstate in the imported Clight transition closure, preserving all constructed')
s=s.replace('readbacks/current typed inputs/rights and the genuine caller continuation.','readbacks, the derived shared tag-word read, current typed inputs/rights and the genuine caller continuation.')
s=s.replace('InternalRun ge 618 (.Callstate (.Internal producer) [ctx] k before)','CC.Star (CC.Step2 ge) (.Callstate (.Internal producer) [ctx] k before) CC.E0')
anchor='    X86ProducerContextSource.Typed contextValues'
assert s.count(anchor)==1
s=s.replace(anchor,'    (\u2200 source : X86ProducerHeaderLocals.SourceLocal ge.genv_cenv before (8 : Fin 19),\n      CC.Mem.load .Mint64 after source.block 0 = some (.Vlong 0)) \u2227\n'+anchor)
s=s.replace('run, abiReads, ghostReads, typed, inputs, frame, access, frontier','run, abiReads, ghostReads, tagWord, typed, inputs, frame, access, frontier')
s=s.replace('    run.trans (X86ProducerFirstInput.enter before after','    star_trans run (X86ProducerFirstInput.enter before after')
s=s.replace('(X86ProducerEntry.initialTemps ctx))) k),','(X86ProducerEntry.initialTemps ctx))) k).sound,')
s=s.replace('    abiReads, ghostReads, typed, inputs, frame, access, frontier','    abiReads, ghostReads, tagWord, typed, inputs, frame, access, frontier')
assert s!=p.read_text()
p.write_text(s)
