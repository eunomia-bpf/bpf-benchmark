import KProgFormal.ClightRefinement.ClightUniqueNames

namespace KProgFormal.ClightRefinement.ClightUniqueNames

/-- Compose an exact identifier-trie checkpoint with the remaining source list. -/
theorem advance_slice (names : List CC.Ident) (offset width : Nat)
    (before reached final : CC.PTree Unit)
    (first : advance ((names.drop offset).take width) before = some reached)
    (rest : advance (names.drop (offset+width)) reached = some final) :
    advance (names.drop offset) before = some final := by
  calc
    _ = advance (((names.drop offset).take width) ++ (names.drop offset).drop width) before :=
      congrArg (fun rows => advance rows before) (List.take_append_drop width (names.drop offset)).symm
    _ = (advance ((names.drop offset).take width) before).bind
        (fun state => advance (names.drop (offset+width)) state) := by
      rw [advance_append,List.drop_drop]
    _ = _ := by rw [first];exact rest

end KProgFormal.ClightRefinement.ClightUniqueNames
