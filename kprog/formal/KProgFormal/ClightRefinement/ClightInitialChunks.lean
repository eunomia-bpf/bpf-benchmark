import KProgFormal.ClightRefinement.ClightLinkSlices

namespace KProgFormal.ClightRefinement.ClightLinkChunks

/-- The imported initial index's exact insertion rule. -/
def initialStep (a : CC.Link.DefAcc) (d : CC.Ident × CC.GlobDef CC.FunDef CC.Ty) : CC.Link.DefAcc :=
  match a.defs.get d.1 with
  | some _ => a
  | none => {order := a.order ++ [d.1],defs := a.defs.set d.1 d.2}

def initialInto (a : CC.Link.DefAcc) (rows : List (CC.Ident × CC.GlobDef CC.FunDef CC.Ty)) : CC.Link.DefAcc :=
  rows.foldl initialStep a

def empty : CC.Link.DefAcc := {order := [],defs := CC.PTree.empty}

theorem initial_source (rows : List (CC.Ident × CC.GlobDef CC.FunDef CC.Ty)) :
    CC.Link.DefAcc.ofList rows = initialInto empty rows := rfl

theorem initial_append (a : CC.Link.DefAcc) (xs ys : List (CC.Ident × CC.GlobDef CC.FunDef CC.Ty)) :
    initialInto a (xs ++ ys) = initialInto (initialInto a xs) ys := List.foldl_append

/-- Assemble the exact initial index from independently checked source slices. -/
theorem initial_slice (rows : List (CC.Ident × CC.GlobDef CC.FunDef CC.Ty))
    (offset width : Nat) (before reached final : CC.Link.DefAcc)
    (first : initialInto before ((rows.drop offset).take width) = reached)
    (rest : initialInto reached (rows.drop (offset+width)) = final) :
    initialInto before (rows.drop offset) = final := by
  calc
    _ = initialInto before (((rows.drop offset).take width) ++ (rows.drop offset).drop width) :=
      congrArg (initialInto before) (List.take_append_drop width (rows.drop offset)).symm
    _ = initialInto (initialInto before ((rows.drop offset).take width)) (rows.drop (offset+width)) := by
      rw [initial_append,List.drop_drop]
    _ = _ := by rw [first];exact rest

end KProgFormal.ClightRefinement.ClightLinkChunks
