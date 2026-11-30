import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZTest

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZCall
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigByteCBZTest (answer)

private structure Parts where
  call : CC.Stmt
  copy : CC.Stmt
  tail : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "original CBZ helper call changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteCBZEntry.branch)) none
    let body ← peel original
    let pair ← peel body[0]!
    Lean.Elab.Tactic.closeMainGoal `actual_cbz_call_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[pair[0]!,pair[1]!,body[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_cbz_call_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def call : CC.Stmt := by run_tac cache (← `(parts.call))
noncomputable def copy : CC.Stmt := by run_tac cache (← `(parts.copy))
noncomputable def tail : CC.Stmt := by run_tac cache (← `(parts.tail))
private noncomputable def functionType : CC.Ty := .Tfunction [CC.tulong,CC.tulong,CC.tulong] CC.tint CC.cc_default
theorem source : Arm64CiliumCallerConfigByteCBZEntry.branch = .Ssequence (.Ssequence call copy) tail ∧
    call = .Scall (some _t'745) (.Evar _kprog_arm64_branch_test functionType)
      [.Econst_int (CC.Integers.Int.repr 0) CC.tuint,.Etempvar ___a64_l_value__1 CC.tulong,
       .Econst_long (CC.Integers.Int64.repr 0) CC.tulong] ∧
    copy = .Sset ___a64_l_taken (.Etempvar _t'745 CC.tint) := ⟨rfl,rfl,rfl⟩
noncomputable def continuation (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'745) procedure e le (.Kseq copy (.Kseq tail k))
noncomputable def resultEnv (le : CC.TempEnv) (byte : BitVec 8) : CC.TempEnv :=
  (le.set _t'745 (.Vint (answer byte))).set ___a64_l_taken (.Vint (answer byte))
private theorem resolved :
    (CC.Genv.findSymbol ge.genv_genv _kprog_arm64_branch_test).bind (CC.Genv.findFunctPtr ge.genv_genv) =
      some (.Internal Arm64Numeric.f_kprog_arm64_branch_test) := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []
theorem callee_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv _kprog_arm64_branch_test = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal Arm64Numeric.f_kprog_arm64_branch_test) :=
  Option.bind_eq_some_iff.mp resolved
private theorem absent : _kprog_arm64_branch_test ∉ CC.varNames procedure.fn_vars := by decide +kernel
private theorem unshadowed {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) : e.get _kprog_arm64_branch_test = none := by
  cases entered with
  | intro _ _ _ allocated _ =>
    simpa only [CC.emptyEnv,CC.PTree.gempty] using CC.allocVariables_env_other allocated absent

private theorem ready {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (byte : BitVec 8)
    (read : le.get ___a64_l_value__1 = some (.Vlong (byte.setWidth 64))) :
    InternalRun ge 3 (.State procedure Arm64CiliumCallerConfigByteCBZEntry.branch k e le memory)
      (.Callstate (.Internal Arm64Numeric.f_kprog_arm64_branch_test)
        [.Vlong (0#64),.Vlong (byte.setWidth 64),.Vlong (0#64)] (continuation e le k) memory) := by
  obtain ⟨b,symbol,found⟩ := callee_lookup
  have fn : CC.doEvalExpr ge e le memory (.Evar _kprog_arm64_branch_test functionType) = some (.Vptr b 0) := by
    simp only [CC.doEvalExpr,CC.lvalOfVar,unshadowed entered,symbol]; rfl
  have arguments : CC.doEvalExprlist ge e le memory
      [.Econst_int (CC.Integers.Int.repr 0) CC.tuint,.Etempvar ___a64_l_value__1 CC.tulong,
       .Econst_long (CC.Integers.Int64.repr 0) CC.tulong] [CC.tulong,CC.tulong,CC.tulong] =
      some [.Vlong (0#64),.Vlong (byte.setWidth 64),.Vlong (0#64)] := by
    simp only [CC.doEvalExprlist,CC.doEvalExpr,read]; rfl
  have called : InternalRun ge 1 (.State procedure call (.Kseq copy (.Kseq tail k)) e le memory)
      (.Callstate (.Internal Arm64Numeric.f_kprog_arm64_branch_test)
        [.Vlong (0#64),.Vlong (byte.setWidth 64),.Vlong (0#64)] (continuation e le k) memory) := by
    apply InternalRun.step
    · trivial
    · rw [source.2.1]
      apply CC.Step.call
      · rfl
      · exact CC.doEvalExpr_sound _ _ _ _ _ _ fn
      · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ arguments
      · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
      · rfl
    · exact .refl _
  rw [source.1]
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl) called)

private theorem leave (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (byte : BitVec 8) :
    InternalRun ge 4 (.Returnstate (.Vint (answer byte)) (continuation e le k) memory)
      (.State procedure tail k e (resultEnv le byte) memory) := by
  simp only [continuation]
  rw [source.2.2]
  run_tac do
    for _ in [:4] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic|
        simp only [continuation,CC.doStep,CC.callCont,CC.setOpttemp,CC.doEvalExpr,CC.PTree.gss] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

/-- ORIGINAL caller evaluates its three real arguments, invokes the CURRENT
linked helper, derives BOTH branch answers and copies the actual return. -/
theorem execute {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (byte : BitVec 8)
    (read : le.get ___a64_l_value__1 = some (.Vlong (byte.setWidth 64))) :
    InternalRun ge 36 (.State procedure Arm64CiliumCallerConfigByteCBZEntry.branch k e le memory)
      (.State procedure tail k e (resultEnv le byte) memory) := by
  have first := ready entered le memory k byte read
  have helper := Arm64CiliumCallerConfigByteCBZTest.execute memory (continuation e le k) byte
  simpa only [CC.callCont] using first.trans (helper.trans (leave e le memory k byte))

theorem value (le : CC.TempEnv) (byte : BitVec 8) :
    (resultEnv le byte).get ___a64_l_taken = some (.Vint (answer byte)) := CC.PTree.gss _ _ _

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZCall
