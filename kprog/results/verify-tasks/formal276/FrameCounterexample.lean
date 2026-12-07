import KProgFormal.ClightRefinement.X86ShiftFlagCF

noncomputable section

namespace KProgFormal.ClightRefinement.Formal276FrameCounterexample

def flag (value : Bool) : CC.Val := .Vint (if value then 1 else 0)

def afterTemps (le : CC.TempEnv) (ofPtr sfPtr cfPtr : CC.Val) (sf cf : Bool) : CC.TempEnv :=
  ((((le.set X86_program_profile_bpf._t'204 ofPtr).set
    X86_program_profile_bpf._t'205 sfPtr).set X86_program_profile_bpf._t'206 (flag sf)).set
      X86_program_profile_bpf._t'207 cfPtr).set X86_program_profile_bpf._t'208 (flag cf)

example :
    X86_program_profile_bpf._t'204 ≠ X86_program_profile_bpf._t'212 ∧
    X86_program_profile_bpf._t'204 ≠ X86_program_profile_bpf._t'213 ∧
    X86_program_profile_bpf._t'204 ≠ X86_program_profile_bpf._t'214 ∧
    X86_program_profile_bpf._t'204 ≠ X86_program_profile_bpf._t'215 ∧
    X86_program_profile_bpf._t'204 ≠ X86_program_profile_bpf._t'216 ∧
    (afterTemps CC.PTree.empty .Vundef .Vundef .Vundef false false).get
      X86_program_profile_bpf._t'204 ≠
      (CC.PTree.empty : CC.TempEnv).get X86_program_profile_bpf._t'204 := by
  decide +kernel

end KProgFormal.ClightRefinement.Formal276FrameCounterexample
