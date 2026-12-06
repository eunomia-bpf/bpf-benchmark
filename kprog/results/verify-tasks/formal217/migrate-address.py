from pathlib import Path
r=Path('/workspaces/repository/kprog/formal/KProgFormal/ClightRefinement')
for name in ['Arm64CiliumCallerMemoryWriterAddress.lean','Arm64CiliumCallerMOVMemoryWriterAddress.lean']:
 p=r/name; s=p.read_text()
 s=s.replace('let storeWidth ← peel index[1]! ``CC.Stmt.Ssequence 2','let tagIndex ← peel index[1]! ``CC.Stmt.Ssequence 2\n    let storeWidth ← peel tagIndex[1]! ``CC.Stmt.Ssequence 2')
 s=s.replace('(.Ssequence (.Sset ___a64_stw_width (.Ecast (.Etempvar ___a64_loss_width CC.tuchar) CC.tuchar))\n      after) := rfl','(.Ssequence (.Sset ___a64_stw_tag_index (.Etempvar ___a64_stw_index CC.tulong))\n      (.Ssequence (.Sset ___a64_stw_width (.Ecast (.Etempvar ___a64_loss_width CC.tuchar) CC.tuchar))\n        after)) := rfl')
 s=s.replace('(CC.PTree.set ___a64_stw_index (CC.Val.Vlong ((32#64) + sp))','(CC.PTree.set ___a64_stw_tag_index (CC.Val.Vlong ((32#64) + sp))\n      (CC.PTree.set ___a64_stw_index (CC.Val.Vlong ((32#64) + sp))',1)
 s=s.replace('(CC.PTree.set ___a64_loss_off (CC.Val.Vlong sp) le))))','(CC.PTree.set ___a64_loss_off (CC.Val.Vlong sp) le)))))',1)
 s=s.replace('Eighteen original steps','Twenty-one original steps').replace('then the stack index and width.','then the stack index, tag index and width.').replace('InternalRun ge 18 ', 'InternalRun ge 21 ').replace('composes with18 address-setup','composes with21 address-setup').replace('InternalRun ge 89','InternalRun ge 92')
 s=s.replace('have lossWidthFrame : ∀ a b c d, (CC.PTree.set ___a64_stw_index d','have lossWidthFrame : ∀ a b c d, (CC.PTree.set ___a64_stw_tag_index d (CC.PTree.set ___a64_stw_index d')
 s=s.replace('(CC.PTree.set ___a64_loss_off a le)))).get ___a64_loss_width','(CC.PTree.set ___a64_loss_off a le))))).get ___a64_loss_width')
 s=s.replace('rw [CC.PTree.gso ___a64_stw_index ___a64_loss_width','rw [CC.PTree.gso ___a64_stw_tag_index ___a64_loss_width _ _ (by decide +kernel),\n      CC.PTree.gso ___a64_stw_index ___a64_loss_width')
 s=s.replace('(h3 : id ≠ ___a64_stw_index) (h4 : id ≠ ___a64_stw_width) :','(h3 : id ≠ ___a64_stw_index) (h4 : id ≠ ___a64_stw_width)\n    (h5 : id ≠ ___a64_stw_tag_index) :')
 s=s.replace('CC.PTree.gso ___a64_stw_index id _ _ (Ne.symm h3),','CC.PTree.gso ___a64_stw_tag_index id _ _ (Ne.symm h5),\n    CC.PTree.gso ___a64_stw_index id _ _ (Ne.symm h3),')
 for v in ['___a64_loss_off','___a64_stw_index','___a64_loss_value']:
  old=f'CC.PTree.gso ___a64_stw_width {v} _ _ (by decide +kernel)'
  s=s.replace(old,old+f',\n      CC.PTree.gso ___a64_stw_tag_index {v} _ _ (by decide +kernel)')
 s=s.replace("_t'14577","_t'14501")
 p.write_text(s)
raw=Path('/workspaces/kprog-raw/formal217'); (raw/'dependents2.sh').write_text((raw/'dependents.sh').read_text().replace('/dependents.','/dependents2.'))
