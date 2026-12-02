import KProgFormal.Clight.Arm64ProgramFixture
import KProgFormal.Clight.Arm64Program
import KProgFormal.ClightRefinement.ClightLinkSlices
import KProgFormal.ClightRefinement.Arm64ProgramFixtureMerge5

set_option Elab.async false

noncomputable section

namespace KProgFormal.ClightRefinement.Arm64ProgramFixtureLink

def types : List CC.CompositeDef :=
  (CC.Link.mergeComposites Arm64ProgramFixture.composites Arm64Program.composites).get
    (by decide +kernel)

/-- Retain every definition returned by the imported linker. -/
def definitions : List (CC.Ident × CC.GlobDef CC.FunDef CC.Ty) :=
  Arm64ProgramFixtureMerge.state5.toList

def program : CC.Program := CC.mkprogram types definitions
  (Arm64ProgramFixture.prog.prog_public ++ Arm64Program.prog.prog_public.filter
    (fun id => !Arm64ProgramFixture.prog.prog_public.contains id)) Arm64ProgramFixture.prog.prog_main

theorem composites : CC.Link.mergeComposites Arm64ProgramFixture.composites Arm64Program.composites =
    some types := by
  exact (Option.some_get (x := CC.Link.mergeComposites Arm64ProgramFixture.composites Arm64Program.composites) (by decide +kernel)).symm

private def sourceEquality : Lean.Elab.Tactic.TacticM Unit := do
  let goal ← Lean.Elab.Tactic.getMainGoal
  let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
  unless target.isAppOfArity ``Eq 3 do throwError "expected complete source equality"
  goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
  Lean.Elab.Tactic.replaceMainGoal []

/-- Every source slice uses the original linker and its exact prior index. -/

private theorem all_rows : CC.Link.mergeInto Arm64ProgramFixtureMerge.seed Arm64Program.global_definitions =
    some Arm64ProgramFixtureMerge.state5 := by
  have finish : CC.Link.mergeInto Arm64ProgramFixtureMerge.state5
      (Arm64Program.global_definitions.drop 192) = some Arm64ProgramFixtureMerge.state5 := rfl
  have part5 := ClightLinkChunks.merge_slice Arm64Program.global_definitions 160 32
    Arm64ProgramFixtureMerge.state4 Arm64ProgramFixtureMerge.state5 Arm64ProgramFixtureMerge.state5
    Arm64ProgramFixtureMerge.state5_source finish
  have part4 := ClightLinkChunks.merge_slice Arm64Program.global_definitions 128 32
    Arm64ProgramFixtureMerge.state3 Arm64ProgramFixtureMerge.state4 Arm64ProgramFixtureMerge.state5
    Arm64ProgramFixtureMerge.state4_source part5
  have part3 := ClightLinkChunks.merge_slice Arm64Program.global_definitions 96 32
    Arm64ProgramFixtureMerge.state2 Arm64ProgramFixtureMerge.state3 Arm64ProgramFixtureMerge.state5
    Arm64ProgramFixtureMerge.state3_source part4
  have part2 := ClightLinkChunks.merge_slice Arm64Program.global_definitions 64 32
    Arm64ProgramFixtureMerge.state1 Arm64ProgramFixtureMerge.state2 Arm64ProgramFixtureMerge.state5
    Arm64ProgramFixtureMerge.state2_source part3
  have part1 := ClightLinkChunks.merge_slice Arm64Program.global_definitions 32 32
    Arm64ProgramFixtureMerge.state0 Arm64ProgramFixtureMerge.state1 Arm64ProgramFixtureMerge.state5
    Arm64ProgramFixtureMerge.state1_source part2
  have part0 := ClightLinkChunks.merge_slice Arm64Program.global_definitions 0 32
    Arm64ProgramFixtureMerge.seed Arm64ProgramFixtureMerge.state0 Arm64ProgramFixtureMerge.state5
    Arm64ProgramFixtureMerge.state0_source part1
  exact part0

/-- The complete ordered merge follows from the independently checked slices. -/

theorem merged_definitions : CC.Link.mergeDefs Arm64ProgramFixture.global_definitions Arm64Program.global_definitions =
    some definitions := by
  exact ClightLinkChunks.merge_from _ _ _ _
    Arm64ProgramFixtureMerge.seed_source all_rows

theorem wellformed : CC.compositesWellFormed program = true := by decide +kernel

/-- The imported linker joins both original complete source units. -/

theorem linked_source :
    CC.Link.linkProgram Arm64ProgramFixture.prog Arm64Program.prog = some program := by
  exact ClightLinkChunks.link_from _ _ _ _ composites merged_definitions wellformed

end KProgFormal.ClightRefinement.Arm64ProgramFixtureLink
