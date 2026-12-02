import KProgFormal.ClightRefinement.Arm64ProgramFixtureLink
import KProgFormal.Clight.Arm64Numeric
import KProgFormal.ClightRefinement.Arm64ProgramNumericMerge2

set_option Elab.async false
set_option maxRecDepth 4096

noncomputable section

namespace KProgFormal.ClightRefinement.Arm64ProgramNumericLink

private def sourceEquality : Lean.Elab.Tactic.TacticM Unit := do
  let goal ← Lean.Elab.Tactic.getMainGoal
  let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
  unless target.isAppOfArity ``Eq 3 do throwError "expected complete source equality"
  goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
  Lean.Elab.Tactic.replaceMainGoal []

/-- The complete Numeric support merge retains the actual imported definitions. -/
def definitions : List (CC.Ident × CC.GlobDef CC.FunDef CC.Ty) :=
  Arm64ProgramNumericMerge.state2.toList

/-- The sole actual entry world includes the unchanged Numeric support unit. -/
def program : CC.Program := CC.mkprogram Arm64ProgramFixtureLink.types definitions
  (Arm64ProgramFixtureLink.program.prog_public ++ Arm64Numeric.prog.prog_public.filter
    (fun id => !Arm64ProgramFixtureLink.program.prog_public.contains id)) Arm64ProgramFixtureLink.program.prog_main

def ge : CC.CGenv := program.globalenv

theorem composites : CC.Link.mergeComposites Arm64ProgramFixtureLink.types Arm64Numeric.composites =
    some Arm64ProgramFixtureLink.types := by run_tac sourceEquality

private theorem all_rows : CC.Link.mergeInto Arm64ProgramNumericMerge.seed Arm64Numeric.global_definitions =
    some Arm64ProgramNumericMerge.state2 := by
  have finish : CC.Link.mergeInto Arm64ProgramNumericMerge.state2
      (Arm64Numeric.global_definitions.drop 96) = some Arm64ProgramNumericMerge.state2 := rfl
  have part2 := ClightLinkChunks.merge_slice Arm64Numeric.global_definitions 64 32
    Arm64ProgramNumericMerge.state1 Arm64ProgramNumericMerge.state2 Arm64ProgramNumericMerge.state2
    Arm64ProgramNumericMerge.state2_source finish
  have part1 := ClightLinkChunks.merge_slice Arm64Numeric.global_definitions 32 32
    Arm64ProgramNumericMerge.state0 Arm64ProgramNumericMerge.state1 Arm64ProgramNumericMerge.state2
    Arm64ProgramNumericMerge.state1_source part2
  have part0 := ClightLinkChunks.merge_slice Arm64Numeric.global_definitions 0 32
    Arm64ProgramNumericMerge.seed Arm64ProgramNumericMerge.state0 Arm64ProgramNumericMerge.state2
    Arm64ProgramNumericMerge.state0_source part1
  exact part0

/-- The complete Numeric definition merge follows from its checked slices. -/
theorem merged_definitions : CC.Link.mergeDefs Arm64ProgramFixtureLink.definitions Arm64Numeric.global_definitions =
    some definitions := by
  exact ClightLinkChunks.merge_from _ _ _ _
    Arm64ProgramNumericMerge.seed_source all_rows

theorem wellformed : CC.compositesWellFormed program = true := by decide +kernel

/-- The original Numeric support unit links into the same reached fixture world. -/
theorem linked_source : CC.Link.linkProgram Arm64ProgramFixtureLink.program Arm64Numeric.prog = some program := by
  exact ClightLinkChunks.link_from _ _ _ _ composites merged_definitions wellformed

end KProgFormal.ClightRefinement.Arm64ProgramNumericLink
