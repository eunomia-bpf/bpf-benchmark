import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkNameCheck

set_option Elab.async false
set_option maxRecDepth 4096

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLink

private theorem numbers_checked :
    ClightUniqueNames.check (variableNumbers.map CC.Positive.ofNat) CC.PTree.empty = true := by
  exact variable_keys_checked

/-- Source-local uniqueness follows from the independently checked numeric
slices, a pure trie decision, and its proved list-uniqueness implication. -/
theorem variables_norepet : CC.listNorepet (CC.varNames procedure.fn_vars) := by
  rw [variable_names_source]
  apply nodup_of_numbers
  rw [variable_numbers_source]
  have distinct := (ClightUniqueNames.sound (variableNumbers.map CC.Positive.ofNat)
    CC.PTree.empty numbers_checked).1
  exact List.Pairwise.of_map CC.Positive.ofNat
    (fun _ _ different same => different (congrArg CC.Positive.ofNat same)) distinct

end KProgFormal.ClightRefinement.Arm64CiliumCallerLink
