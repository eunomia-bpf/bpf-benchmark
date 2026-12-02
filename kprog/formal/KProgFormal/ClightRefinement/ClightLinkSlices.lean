import KProgFormal.ClightRefinement.ClightLinkChunks

namespace KProgFormal.ClightRefinement.ClightLinkChunks

/-- Compose one source slice with its remaining exact merge, without normalizing
unrelated function bodies while assembling the equality. -/
theorem merge_slice (rows : List (CC.Ident × CC.GlobDef CC.FunDef CC.Ty))
    (offset width : Nat) (before reached final : CC.Link.DefAcc)
    (first : CC.Link.mergeInto before ((rows.drop offset).take width) = some reached)
    (rest : CC.Link.mergeInto reached (rows.drop (offset+width)) = some final) :
    CC.Link.mergeInto before (rows.drop offset) = some final := by
  calc
    _ = CC.Link.mergeInto before (((rows.drop offset).take width) ++ (rows.drop offset).drop width) :=
      congrArg (CC.Link.mergeInto before) (List.take_append_drop width (rows.drop offset)).symm
    _ = (CC.Link.mergeInto before ((rows.drop offset).take width)).bind
        (fun state => CC.Link.mergeInto state (rows.drop (offset+width))) := by
      rw [merge_append,List.drop_drop]
    _ = _ := by rw [first];exact rest

/-- Lift a checked initial index and complete row merge to the original API. -/
theorem merge_from (left right : List (CC.Ident × CC.GlobDef CC.FunDef CC.Ty))
    (seed final : CC.Link.DefAcc)
    (initial : CC.Link.DefAcc.ofList left = seed)
    (rows : CC.Link.mergeInto seed right = some final) :
    CC.Link.mergeDefs left right = some final.toList := by
  unfold CC.Link.mergeDefs
  rw [initial,rows]
  rfl

/-- Assemble the original program linker from its exact component results. -/
theorem link_from (left right : CC.Program)
    (types : List CC.CompositeDef) (defs : List (CC.Ident × CC.GlobDef CC.FunDef CC.Ty))
    (composites : CC.Link.mergeComposites left.prog_types right.prog_types = some types)
    (definitions : CC.Link.mergeDefs left.prog_defs right.prog_defs = some defs)
    (wellformed : CC.compositesWellFormed (CC.mkprogram types defs
      (left.prog_public ++ right.prog_public.filter (fun id => !left.prog_public.contains id))
      left.prog_main) = true) :
    CC.Link.linkProgram left right = some (CC.mkprogram types defs
      (left.prog_public ++ right.prog_public.filter (fun id => !left.prog_public.contains id))
      left.prog_main) := by
  unfold CC.Link.linkProgram
  simp only [composites,definitions,wellformed,ite_true]

end KProgFormal.ClightRefinement.ClightLinkChunks
