import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedProgram
import KProgFormal.Clight.Arm64Numeric

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMOVProgram

/-- Close the original caller/program's numeric selector declarations with
its actual unchanged exported support unit, using the imported real linker. -/
private theorem linked_exists :
    (CC.Link.linkProgramRenaming Arm64CiliumCallerLinkedProgram.program Arm64Numeric.prog).isSome = true := by
  decide +kernel

noncomputable def program : CC.Program :=
  (CC.Link.linkProgramRenaming Arm64CiliumCallerLinkedProgram.program Arm64Numeric.prog).get linked_exists
noncomputable def ge : CC.CGenv := program.globalenv

theorem linked_source :
    CC.Link.linkProgramRenaming Arm64CiliumCallerLinkedProgram.program Arm64Numeric.prog = some program :=
  (Option.some_get linked_exists).symm

theorem wellformed : CC.compositesWellFormed program = true := by decide +kernel

private def closeLookup : Lean.Elab.Tactic.TacticM Unit := do
  let goal ← Lean.Elab.Tactic.getMainGoal
  let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
  unless target.isAppOfArity ``Eq 3 do throwError "expected original linked lookup equality"
  goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
  Lean.Elab.Tactic.replaceMainGoal []

private theorem caller_resolved :
    (CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._trusted_arm64_arm64_sim_xdp).bind
      (CC.Genv.findFunctPtr ge.genv_genv) = some (.Internal Arm64CiliumCallerLink.procedure) := by
  run_tac closeLookup
private theorem mov_resolved :
    (CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._kprog_arm64_mov_path).bind
      (CC.Genv.findFunctPtr ge.genv_genv) = some (.Internal Arm64Numeric.f_kprog_arm64_mov_path) := by
  run_tac closeLookup
private theorem pointer_resolved :
    (CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._kprog_arm64_program_pointer).bind
      (CC.Genv.findFunctPtr ge.genv_genv) = some (.Internal Arm64Program.f_kprog_arm64_program_pointer) := by
  run_tac closeLookup
private theorem tag_resolved :
    (CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._kprog_arm64_program_tag).bind
      (CC.Genv.findFunctPtr ge.genv_genv) = some (.Internal Arm64Program.f_kprog_arm64_program_tag) := by
  run_tac closeLookup
private theorem writer_resolved :
    (CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._kprog_arm64_program_write_pointer).bind
      (CC.Genv.findFunctPtr ge.genv_genv) = some (.Internal Arm64Program.f_kprog_arm64_program_write_pointer) := by
  run_tac closeLookup
private theorem width_resolved :
    (CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._arm64_width_effective).bind
      (CC.Genv.findFunctPtr ge.genv_genv) = some (.Internal Arm64CiliumCallerUnit.f_arm64_width_effective) := by
  run_tac closeLookup

theorem caller_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._trusted_arm64_arm64_sim_xdp = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal Arm64CiliumCallerLink.procedure) :=
  Option.bind_eq_some_iff.mp caller_resolved

theorem mov_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._kprog_arm64_mov_path = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal Arm64Numeric.f_kprog_arm64_mov_path) :=
  Option.bind_eq_some_iff.mp mov_resolved

theorem pointer_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._kprog_arm64_program_pointer = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal Arm64Program.f_kprog_arm64_program_pointer) :=
  Option.bind_eq_some_iff.mp pointer_resolved

theorem tag_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._kprog_arm64_program_tag = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal Arm64Program.f_kprog_arm64_program_tag) :=
  Option.bind_eq_some_iff.mp tag_resolved

theorem writer_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._kprog_arm64_program_write_pointer = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal Arm64Program.f_kprog_arm64_program_write_pointer) :=
  Option.bind_eq_some_iff.mp writer_resolved

theorem width_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._arm64_width_effective = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal Arm64CiliumCallerUnit.f_arm64_width_effective) :=
  Option.bind_eq_some_iff.mp width_resolved

/-- The actual exported MOV_REG/width8 selector executes26 original steps,
including entry and return. It returns1 without any external result premise,
and its empty local allocation/free retains the complete current heap. -/
theorem selector (m : CC.Mem) (k : CC.Cont) :
    InternalRun ge 26
      (.Callstate (.Internal Arm64Numeric.f_kprog_arm64_mov_path) [.Vlong 2,.Vlong 8] k m)
      (.Returnstate (.Vlong 1) (CC.callCont k) m) := by
  run_tac do
    for _ in [:26] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic| rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMOVProgram
