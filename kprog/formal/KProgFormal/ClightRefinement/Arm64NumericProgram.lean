import KProgFormal.ClightRefinement.Arm64NumericProgramSource

set_option Elab.async false

noncomputable section

namespace KProgFormal.ClightRefinement.Arm64NumericProgram

noncomputable def program : CC.Program := Arm64NumericProgramSource.program

def ge : CC.CGenv := program.globalenv

/-- Closed source equalities are checked by the kernel, without repeatedly
normalizing the large existing handler in tactic unification. -/
def sourceEquality : Lean.Elab.Tactic.TacticM Unit := do
  let goal ← Lean.Elab.Tactic.getMainGoal
  let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
  unless target.isAppOfArity ``Eq 3 do throwError "expected source equality"
  goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
  Lean.Elab.Tactic.replaceMainGoal []

theorem linked_source : CC.Link.linkProgram Arm64Producer.Binding.program Arm64Numeric.prog =
    some program := Arm64NumericProgramSource.source

theorem composites_same : ge.genv_cenv = Arm64Producer.ge.genv_cenv := by run_tac sourceEquality

theorem old_names : (program.prog_defs.take 188).map Prod.fst =
    Arm64Producer.Binding.program.prog_defs.map Prod.fst := by decide +kernel

theorem definition_count : program.prog_defs.length = 203 := by decide +kernel

end KProgFormal.ClightRefinement.Arm64NumericProgram
