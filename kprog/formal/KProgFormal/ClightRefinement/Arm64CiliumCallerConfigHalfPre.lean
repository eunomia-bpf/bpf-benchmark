import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfCopy

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfPre
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)

variable (world : CC.CGenv)


syntax (name := halfWalk) "half_walk" "[" Lean.Parser.Tactic.simpLemma,* "]"
  "[" Lean.Parser.Tactic.simpLemma,* "]" "[" Lean.Parser.Tactic.simpLemma,* "]" : tactic
open Lean Elab Tactic in
elab_rules : tactic
  | `(tactic| half_walk [$defs,*] [$lemmas,*] [$facts,*]) => do
    evalTactic (← `(tactic| repeat apply Exists.intro))
    let mut done := false
    for _ in [:1500] do
      if !done then
        try
          evalTactic (← `(tactic| exact InternalRun.refl _))
          done := true
        catch _ =>
          let goal ← getMainGoal
          let runType ← Meta.withTransparency .reducible (Meta.whnf (← goal.getType))
          unless runType.isAppOfArity ``InternalRun 4 do throwError "halfword execution goal changed"
          let state ← Meta.withTransparency .all (Meta.whnf runType.getAppArgs[2]!)
          unless state.isAppOfArity ``CC.State.State 6 do throwError "halfword execution reached a call"
          let statement ← Meta.withTransparency .all (Meta.whnf state.getAppArgs[1]!)
          let normalized := mkAppN runType.getAppFn (runType.getAppArgs.set! 2
            (mkAppN state.getAppFn (state.getAppArgs.set! 1 statement)))
          liftMetaTactic fun current => do pure [← current.change normalized]
          evalTactic (← `(tactic| apply InternalRun.step))
          evalTactic (← `(tactic| trivial))
          evalTactic (← `(tactic| apply CC.doStep_sound))
          evalTactic (← `(tactic| simp only [CC.doStep,$defs,*]))
          if lemmas.getElems.size > 0 then evalTactic (← `(tactic| try simp only [$lemmas,*]))
          evalTactic (← `(tactic| first | rfl |
            (simp (disch := decide +kernel) only [CC.doEvalExpr,CC.PTree.gss,CC.PTree.gso,$facts,*] <;> rfl)))
    unless done do throwError "halfword execution did not reach its target"

private structure Parts where
  guard : CC.Stmt
  overlap : CC.Stmt
  pre : CC.Stmt
  access : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual label30 load prefix changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(s_trusted_arm64_arm64_sim_xdp_1505)) none
    let r1 ← peel original
    let r2 ← peel r1[1]!
    let r3 ← peel r2[1]!
    Lean.Elab.Tactic.closeMainGoal `actual_half_prefix_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[r1[0]!,r2[0]!,r3[0]!,r3[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_half_prefix_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def guard : CC.Stmt := by run_tac cache (← `(parts.guard))
noncomputable def overlap : CC.Stmt := by run_tac cache (← `(parts.overlap))
noncomputable def pre : CC.Stmt := by run_tac cache (← `(parts.pre))
noncomputable def access : CC.Stmt := by run_tac cache (← `(parts.access))

theorem source : s_trusted_arm64_arm64_sim_xdp_1505 =
    .Ssequence guard (.Ssequence overlap (.Ssequence pre access)) := rfl

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  (((le.set _t'1331 (.Vint 0)).set _t'1332 (.Vint 0)).set _t'1333 (.Vint 0)).set
    _t'1334 (.Vlong 0) |>.set ___a64_l_pp__10 (.Vlong 0)

/-- With a zero fault answer the original overlap and pre-writeback tests
reach the packet access body on the same heap. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (clear : le.get ___a64_load_fault__2 = some (.Vint 0)) :
    ∃ n, InternalRun world n
      (.State procedure s_trusted_arm64_arm64_sim_xdp_1505 k e le memory)
      (.State procedure access k e (resultEnv le) memory) := by
  half_walk [source,guard,overlap,pre] [] [clear]

theorem width_frame (le : CC.TempEnv) :
    (resultEnv le).get ___a64_l_width__9 = le.get ___a64_l_width__9 := by
  simp (disch := decide +kernel) only [resultEnv,CC.PTree.gso]

theorem fault_frame (le : CC.TempEnv) :
    (resultEnv le).get ___a64_load_fault__2 = le.get ___a64_load_fault__2 := by
  simp (disch := decide +kernel) only [resultEnv,CC.PTree.gso]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfPre
