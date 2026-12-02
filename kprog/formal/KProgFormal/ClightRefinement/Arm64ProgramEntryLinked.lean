import KProgFormal.Clight.Arm64ProgramFixture
import KProgFormal.Clight.Arm64Program
import KProgFormal.Clight.Arm64Numeric
import KProgFormal.ClightRefinement.Arm64ProgramNumericLink
import Lean

set_option Elab.async false
set_option maxRecDepth 4096

noncomputable section

namespace KProgFormal.ClightRefinement.Arm64ProgramEntryLinked

/-- The original fixture, simulator and Numeric units share the actual linked world. -/
def program : CC.Program := Arm64ProgramNumericLink.program

def ge : CC.CGenv := program.globalenv

/-- Construct closed reflexivity directly for the kernel to check, avoiding
repeated deep meta-level normalization of source/program environments. -/
def sourceEquality : Lean.Elab.Tactic.TacticM Unit := do
  let goal ← Lean.Elab.Tactic.getMainGoal
  let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
  unless target.isAppOfArity ``Eq 3 do throwError "expected closed source equality"
  goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
  Lean.Elab.Tactic.replaceMainGoal []

/-- Link the three complete source units through their independently checked merges. -/
theorem linked_source :
    (CC.Link.linkProgram Arm64ProgramFixture.prog Arm64Program.prog).bind
      (fun linked => CC.Link.linkProgram linked Arm64Numeric.prog) = some program := by
  apply Option.bind_eq_some_iff.mpr
  exact ⟨Arm64ProgramFixtureLink.program,Arm64ProgramFixtureLink.linked_source,
    Arm64ProgramNumericLink.linked_source⟩

theorem linked_wellformed : CC.compositesWellFormed program = true :=
  Arm64ProgramNumericLink.wellformed

theorem definition_count : program.prog_defs.length = 210 := by run_tac sourceEquality

theorem composite_count : program.prog_types.length = 14 := by run_tac sourceEquality

/-- The imported linker retains every original fixture identifier in order,
while replacing matching external declarations with real definitions. -/
theorem original_names : (program.prog_defs.take 90).map Prod.fst =
    Arm64ProgramFixture.global_definitions.map Prod.fst := by run_tac sourceEquality

/-- This is the global-environment frontier; initial-memory allocation is a
separate fact, not inferred from the older source program's count. -/
theorem global_frontier : ge.genv_genv.genv_next = CC.Positive.ofNat 211 := by run_tac sourceEquality

/-- Every composite already present in the actual fixture retains its complete
computed layout. The linked environment may contain additional composites. -/
theorem fixture_composites_preserved : ∀ i : Fin Arm64ProgramFixture.composites.length,
    ge.genv_cenv.get Arm64ProgramFixture.composites[i].name =
      Arm64ProgramFixture.prog.globalenv.genv_cenv.get Arm64ProgramFixture.composites[i].name := by
  decide +kernel

end KProgFormal.ClightRefinement.Arm64ProgramEntryLinked
