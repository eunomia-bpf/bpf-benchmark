import KProgFormal.Clight.Arm64Entry
import KProgFormal.Clight.Arm64Program
import CCLib.Linking
import Lean

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64LinkedProgramSource

/-- The complete composite merge comes from the imported linker. -/
def types : List CC.CompositeDef :=
  (CC.Link.mergeComposites Arm64Program.composites Arm64Entry.composites).get (by decide +kernel)

theorem composites : CC.Link.mergeComposites Arm64Program.prog.prog_types Arm64Entry.prog.prog_types =
    some types := by
  exact (Option.some_get (x := CC.Link.mergeComposites Arm64Program.composites Arm64Entry.composites) (by decide +kernel)).symm

/-- The complete definition merge preserves every original program row and
appends the five actual entry functions in their exported order. -/
theorem definitions : CC.Link.mergeDefs Arm64Program.prog.prog_defs Arm64Entry.prog.prog_defs =
    some (Arm64Program.global_definitions ++ Arm64Entry.global_definitions.drop 58) := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    unless target.isAppOfArity ``Eq 3 do throwError "expected complete definition merge"
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

end KProgFormal.ClightRefinement.Arm64LinkedProgramSource
