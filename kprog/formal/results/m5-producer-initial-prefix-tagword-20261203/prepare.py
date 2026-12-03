from pathlib import Path
import shutil
root=Path('/workspaces/repository/kprog/formal')
d=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal40')
p=root/'KProgFormal/ClightRefinement/X86ProducerInitialPrefix.lean'
s=p.read_text()
s=s.replace('six ghost tag/pointer pairs, and executes the real context updates in613\ntransitions.', 'the shared tag word and six ghost pointers, and executes the real context updates\nin the imported Clight transition closure.')
s=s.replace('InternalRun ge 613 (.Callstate (.Internal producer) [ctx] k before)', 'CC.Star (CC.Step2 ge) (.Callstate (.Internal producer) [ctx] k before) CC.E0')
s=s.replace('(? i, CC.Mem.load (chunk i) after (locals i).block 0 = some (value i)) ?', '(? i, CC.Mem.load (chunk i) after (locals i).block 0 = some (value i)) ?\n    (? source : X86ProducerHeaderLocals.SourceLocal ge.genv_cenv before (8 : Fin 19),\n      CC.Mem.load .Mint64 after source.block 0 = some (.Vlong 0)) ?')
s=s.replace('? i : Fin 12,', '? i : Fin 7,')
s=s.replace('abiRun.trans setupRun, ?_, ghostReads,', 'star_trans abiRun.sound setupRun, ?_, ghostReads,\n    X86ProducerGhostInitialize.tag_word_read before after locals (ghostReads 0),')
assert s!=p.read_text()
p.write_text(s)
src=Path('/var/tmp/kprog-tmp/formal39/lean');dst=Path('/var/tmp/kprog-tmp/formal40/lean')
for f in src.rglob('*'):
 if f.is_file():
  target=dst/f.relative_to(src);target.parent.mkdir(parents=True,exist_ok=True)
  if not target.exists():target.symlink_to(f.resolve())
out=dst/'KProgFormal/ClightRefinement/X86ProducerInitialPrefix.olean'
if out.is_symlink():out.unlink()
run=(root/'results/m5-producer-ghost-initialize-tagword-20261203/run.py').read_text()
run=run.replace("'/var/tmp/kprog-tmp/formal39/lean:/var/tmp/kprog-tmp/formal38/lean:/var/tmp/kprog-tmp/formal37/lean:/var/tmp/kprog-tmp/formal36/lean:'", "'/var/tmp/kprog-tmp/formal40/lean:'")
(d/'run.py').write_text(run)
