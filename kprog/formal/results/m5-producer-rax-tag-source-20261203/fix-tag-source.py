from pathlib import Path
import subprocess
root=Path('/workspaces/repository')
d=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal42')
# Retain the downstream migration drafts at this newly found source boundary.
paths=['kprog/formal/KProgFormal/ClightRefinement/'+n+'.lean' for n in ['X86ProducerGprStore','X86ProducerRaxReturn','X86ProducerRaxPrefix']]
(d/'pending-rax-consumers.patch').write_bytes(subprocess.check_output(['git','diff','--',*paths],cwd=root))
for name in paths:
 (root/name).write_bytes(subprocess.check_output(['git','show','HEAD:'+name],cwd=root))
p=root/'kprog/formal/KProgFormal/ClightRefinement/X86ProducerGprAddress.lean'
s=p.read_text()
anchor='private theorem named_value'
new='''/-- The actual tag update indexes the original GPR-cell array. -/
def arrayTagTarget (i : Fin 16) : CC.Expr :=
  .Efield (.Ederef (.Ebinop .Oadd
    (.Efield (.Evar X86_program_profile_bpf.___x86_local_gprs registersType)
      X86_program_profile_bpf._gpr_cells
      (CC.tarray (.Tstruct X86_program_profile_bpf._x86_sim_gpr_cell CC.noattr) 16))
    (.Ecast (.Econst_int (CC.Integers.Int.repr i.val) CC.tuint) CC.tuchar)
    (CC.tptr (.Tstruct X86_program_profile_bpf._x86_sim_gpr_cell CC.noattr)))
    (.Tstruct X86_program_profile_bpf._x86_sim_gpr_cell CC.noattr))
    X86_program_profile_bpf._tag CC.tuchar

'''
assert s.count(anchor)==1;s=s.replace(anchor,new+anchor)
s=s.replace('theorem source_tag : X86ProducerInputReturn.following =\n    .Ssequence (.Sassign (tagTarget 0) (.Econst_int (CC.Integers.Int.repr 0) CC.tuint)) afterRax := by rfl',
'''/-- The original RAX tag update retains its array lvalue and one-shot loop. -/
theorem source_tag : X86ProducerInputReturn.following =
    .Ssequence (.Sloop (.Sassign (arrayTagTarget 0)
      (.Econst_int (CC.Integers.Int.repr 0) CC.tuint)) .Sbreak) afterRax := by rfl''')
p.write_text(s)
