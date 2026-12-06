import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigBytePrefix
open KProgFormal.ClightRefinement
open Arm64CiliumCallerUnit
-- Record the actual tag6 branch selected by the prefix's derived tag.
example : ∃ rest : CC.Stmt,
    Arm64CiliumCallerConfigBytePrefix.checks =
      .Sifthenelse (.Ebinop .Oeq (.Etempvar ___a64_fault_tag__1 CC.tuchar)
        (.Econst_int (CC.Integers.Int.repr 6) CC.tuint) CC.tint)
        (.Ssequence (.Sloop s_trusted_arm64_arm64_sim_xdp_626 s_trusted_arm64_arm64_sim_xdp_627)
          (.Sset ___a64_fault_result__1
            (.Ebinop .Oeq (.Etempvar ___a64_fault_pointer__1 (CC.tptr CC.tvoid))
              (.Ecast (.Econst_int (CC.Integers.Int.repr 0) CC.tint) (CC.tptr CC.tvoid)) CC.tint))) rest :=
  ⟨_, rfl⟩
example (le : CC.TempEnv) (cell : CC.Block) :
    (Arm64CiliumCallerConfigBytePrefix.resultEnv le cell).get ___a64_fault_tag__1 =
      some (CC.Val.Vint 6) := CC.PTree.gss _ _ _
