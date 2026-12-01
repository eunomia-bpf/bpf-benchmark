import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpRhs

set_option Elab.async false
set_option linter.unusedSimpArgs false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpFlags
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)

private def cachePart (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_compare_math_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private structure Pieces where
  selector : CC.Expr
  cases : CC.LStmts
  arm : CC.Stmt
  dead : CC.Stmt
  subBody : CC.Stmt
  mask : CC.Stmt
  sign : CC.Stmt
  lhs : CC.Stmt
  rhs : CC.Stmt
  result : CC.Stmt
  stores : CC.Stmt
private noncomputable def pieces : Pieces := by
  run_tac do
    let peel (term : Lean.Expr) (constructor : Lean.Name) (arity : Nat) :
        Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let actual ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless actual.isAppOfArity constructor arity do throwError "actual CMP SUB loop changed"
      pure actual.getAppArgs
    let loop ← peel (← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigLdpCmpCalls.flagLoop)) none) ``CC.Stmt.Sloop 2
    let sw ← peel loop[0]! ``CC.Stmt.Sswitch 2
    let chosen ← peel (← Lean.Meta.mkAppM ``CC.seqOfLabeledStatement
      #[← Lean.Meta.mkAppM ``CC.selectSwitch #[Lean.mkIntLit 1, sw[1]!]]) ``CC.Stmt.Ssequence 2
    let arm ← peel chosen[0]! ``CC.Stmt.Ssequence 2
    let sub ← peel arm[0]! ``CC.Stmt.Sloop 2
    let mask ← peel sub[0]! ``CC.Stmt.Ssequence 2
    let sign ← peel mask[1]! ``CC.Stmt.Ssequence 2
    let lhs ← peel sign[1]! ``CC.Stmt.Ssequence 2
    let rhs ← peel lhs[1]! ``CC.Stmt.Ssequence 2
    let res ← peel rhs[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_cmp_math (← Lean.Meta.mkAppM ``Pieces.mk
      #[sw[0]!,sw[1]!,chosen[0]!,chosen[1]!,sub[0]!,mask[0]!,sign[0]!,lhs[0]!,rhs[0]!,res[0]!,res[1]!])
private noncomputable def selector : CC.Expr := by run_tac cachePart (← `(pieces.selector))
private noncomputable def cases : CC.LStmts := by run_tac cachePart (← `(pieces.cases))
private noncomputable def arm : CC.Stmt := by run_tac cachePart (← `(pieces.arm))
@[irreducible] private noncomputable def dead : CC.Stmt := by run_tac cachePart (← `(pieces.dead))
noncomputable def subBody : CC.Stmt := by run_tac cachePart (← `(pieces.subBody))
private noncomputable def maskCode : CC.Stmt := by run_tac cachePart (← `(pieces.mask))
private noncomputable def signCode : CC.Stmt := by run_tac cachePart (← `(pieces.sign))
private noncomputable def lhsCode : CC.Stmt := by run_tac cachePart (← `(pieces.lhs))
private noncomputable def rhsCode : CC.Stmt := by run_tac cachePart (← `(pieces.rhs))
private noncomputable def resultCode : CC.Stmt := by run_tac cachePart (← `(pieces.result))
noncomputable def stores : CC.Stmt := by run_tac cachePart (← `(pieces.stores))
noncomputable def arithmetic : CC.Stmt := .Ssequence lhsCode (.Ssequence rhsCode (.Ssequence resultCode stores))

theorem loop_source : Arm64CiliumCallerConfigLdpCmpCalls.flagLoop = .Sloop (.Sswitch selector cases) .Sbreak := rfl
theorem sub_source : subBody = .Ssequence maskCode (.Ssequence signCode arithmetic) := rfl
private theorem arm_source : arm = .Ssequence (.Sloop subBody .Sbreak) .Sbreak := rfl
private theorem select_source : CC.seqOfLabeledStatement (CC.selectSwitch 1 cases) =
    .Ssequence arm dead := by unfold dead; rfl

noncomputable def continuation (k : CC.Cont) : CC.Cont := .Kloop1 subBody .Sbreak
  (.Kseq .Sbreak (.Kseq dead (.Kswitch (.Kloop1 (.Sswitch selector cases) .Sbreak k))))

noncomputable def mask : BitVec 64 := BitVec.ofInt 64 (-1)
noncomputable def sign : BitVec 64 := BitVec.ofInt 64 (-9223372036854775808)
noncomputable def left (lhs : BitVec 64) : BitVec 64 := lhs &&& mask
noncomputable def right (rhs : BitVec 64) : BitVec 64 := rhs &&& mask
noncomputable def result (lhs rhs : BitVec 64) : BitVec 64 :=
  (left lhs - right rhs) &&& mask

noncomputable def readyTemps (le : CC.TempEnv) : CC.TempEnv :=
  (((((((le.set _t'1303 (.Vlong (mask))).set
    _t'1303 (.Vlong (mask))).set _t'1303 (.Vlong (mask))).set
    ___kprog_a64_sub_mask (.Vlong (mask))).set
    _t'1304 (.Vlong (sign))).set _t'1304 (.Vlong (sign))).set
    _t'1304 (.Vlong (sign))).set ___kprog_a64_sub_sign (.Vlong (sign))
noncomputable def temps (le : CC.TempEnv) (lhs rhs : BitVec 64) : CC.TempEnv :=
  (((readyTemps le).set ___kprog_a64_sub_lhs (.Vlong (left lhs))).set
    ___kprog_a64_sub_rhs (.Vlong (right rhs))).set
    ___kprog_a64_sub_res (.Vlong (result lhs rhs))

set_option hygiene false in
private theorem enter (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv)
    (m : CC.Mem) (k : CC.Cont) :
    InternalRun world 5 (.State procedure Arm64CiliumCallerConfigLdpCmpCalls.flagLoop k e le m)
      (.State procedure subBody (continuation k) e le m) := by
  have selected : CC.Step2 world
      (.State procedure (.Sswitch selector cases)
        (.Kloop1 (.Sswitch selector cases) .Sbreak k) e le m) CC.E0
      (.State procedure (.Ssequence arm dead)
        (.Kswitch (.Kloop1 (.Sswitch selector cases) .Sbreak k)) e le m) := by
    rw [← select_source]
    apply CC.Step.switch (v := .Vint (1#32)) (n := 1)
    · apply CC.doEvalExpr_sound
      rfl
    · rfl
  apply InternalRun.step
  · trivial
  · apply CC.doStep_sound
    simp only [loop_source, CC.doStep]
    rfl
  apply InternalRun.step
  · trivial
  · exact selected
  run_tac do
    for _ in [:3] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic| simp only [CC.doStep, arm_source, continuation] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

set_option hygiene false in
private theorem prepare (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv)
    (m : CC.Mem) (k : CC.Cont) 
    (hw : le.get ___a64_l_width__8 = some (.Vint 8)) :
    InternalRun world 30 (.State procedure subBody k e le m)
      (.State procedure arithmetic k e (readyTemps le) m) := by
  run_tac do
    for _ in [:30] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic| simp +decide only [sub_source, maskCode, signCode,
        Arm64CiliumCallerUnit.s_trusted_arm64_arm64_sim_xdp_1384, Arm64CiliumCallerUnit.s_trusted_arm64_arm64_sim_xdp_1385,
        Arm64CiliumCallerUnit.s_trusted_arm64_arm64_sim_xdp_1386,
        readyTemps, mask, sign, Arm64Modified.Modifier.mask, hw,
        CC.doStep, CC.doEvalExpr, CC.typeof, CC.setOpttemp, CC.PTree.gss, CC.PTree.gso,         CC.Cop.semSwitchArg, CC.Cop.classifySwitch,
        CC.Cop.semBinaryOperation, CC.Cop.semSub, CC.Cop.semAnd, CC.Cop.semOr, CC.Cop.semShl,
    CC.Cop.semShr, CC.Cop.semShift, CC.Cop.classifyShift, CC.Cop.semCmp, CC.Cop.classifyCmp, CC.Cop.semBinarith,
        CC.Cop.classifyBinarith, CC.Cop.binarithType, CC.Cop.semCast, CC.Cop.classifyCast,
        CC.Cop.castIntInt, CC.Cop.castIntLong, CC.Cop.boolVal, CC.Cop.classifyBool,
        CC.typeconv, CC.removeAttributes, CC.tattr, CC.tuchar, CC.tint, CC.tuint, CC.tlong, CC.tulong,
        CC.Val.ofBool, CC.Val.Vtrue, CC.Val.Vfalse, CC.Val.shl, CC.Val.shru, CC.Val.and,
        CC.Integers.Int.cmpu, CC.Integers.Int.eq, CC.Integers.Int.zero, CC.Integers.Int.one,
        CC.Integers.Int.repr, CC.Integers.Int64.repr, CC.Integers.Int.unsigned,
        CC.Integers.Int.zero_ext, CC.Integers.MI.zero_ext, CC.Integers.MI.repr,
        CC.Integers.Int64.shl, CC.Integers.Int64.and, CC.Integers.Int.shru,
        CC.Integers.MI.shl, CC.Integers.MI.shru, CC.Integers.MI.and,
        CC.Integers.MI.unsigned, CC.Integers.MI.cmpu, CC.Integers.MI.eq,
        CC.Integers.MI.zero, CC.Integers.MI.one,
        BitVec.shiftLeft_zero, BitVec.and_allOnes,
        CC.E0, CC.Eapp, List.nil_append, List.append_nil, ite_true, ite_false, eq_self, Bool.false_eq_true, Bool.true_eq_false] <;> try rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

private noncomputable def lhsExpr : CC.Expr := by
  run_tac do
    let code ← Lean.Meta.withTransparency .all (Lean.Meta.whnf
      (← Lean.Elab.Term.elabTerm (← `(lhsCode)) none))
    unless code.isAppOfArity ``CC.Stmt.Sset 2 do throwError "actual CMP arithmetic assignment changed"
    Lean.Elab.Tactic.closeMainGoal `actual_cmp_expression code.getAppArgs[1]!
private noncomputable def rhsExpr : CC.Expr := by
  run_tac do
    let code ← Lean.Meta.withTransparency .all (Lean.Meta.whnf
      (← Lean.Elab.Term.elabTerm (← `(rhsCode)) none))
    unless code.isAppOfArity ``CC.Stmt.Sset 2 do throwError "actual CMP arithmetic assignment changed"
    Lean.Elab.Tactic.closeMainGoal `actual_cmp_expression code.getAppArgs[1]!
private noncomputable def resultExpr : CC.Expr := by
  run_tac do
    let code ← Lean.Meta.withTransparency .all (Lean.Meta.whnf
      (← Lean.Elab.Term.elabTerm (← `(resultCode)) none))
    unless code.isAppOfArity ``CC.Stmt.Sset 2 do throwError "actual CMP arithmetic assignment changed"
    Lean.Elab.Tactic.closeMainGoal `actual_cmp_expression code.getAppArgs[1]!

set_option hygiene false in
private theorem assign_run (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv)
    (m : CC.Mem) (k : CC.Cont) (id : CC.Ident) (expr : CC.Expr) (next : CC.Stmt) (value : CC.Val)
    (evaluated : CC.doEvalExpr world e le m expr = some value) :
    InternalRun world 3 (.State procedure (.Ssequence (.Sset id expr) next) k e le m)
      (.State procedure next k e (le.set id value) m) := by
  run_tac do
    for i in [:3] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      if i == 1 then
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.Step.set))
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doEvalExpr_sound; exact evaluated))
      else
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
        Lean.Elab.Tactic.evalTactic (← `(tactic| simp only [CC.doStep] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

private theorem calculate (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv)
    (m : CC.Mem) (k : CC.Cont) (lhs rhs : BitVec 64) 
    (hl : le.get ___a64_l_lhs = some (.Vlong lhs))
    (hr : le.get ___a64_l_rhs = some (.Vlong rhs)) :
    InternalRun world 9 (.State procedure arithmetic k e (readyTemps le) m)
      (.State procedure stores k e (temps le lhs rhs) m) := by
  let le0 := readyTemps le
  let le1 := le0.set ___kprog_a64_sub_lhs (.Vlong (left lhs))
  let le2 := le1.set ___kprog_a64_sub_rhs (.Vlong (right rhs))
  have reads :
      le0.get ___a64_l_lhs = some (.Vlong lhs) ∧
      le1.get ___a64_l_rhs = some (.Vlong rhs) ∧
      le0.get ___kprog_a64_sub_mask = some (.Vlong (mask)) ∧
      le1.get ___kprog_a64_sub_mask = some (.Vlong (mask)) ∧
      le2.get ___kprog_a64_sub_lhs = some (.Vlong (left lhs)) ∧
      le2.get ___kprog_a64_sub_rhs = some (.Vlong (right rhs)) ∧
      le2.get ___kprog_a64_sub_mask = some (.Vlong (mask)) := by
    dsimp only [le0, le1, le2, readyTemps]
    refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
    all_goals
      repeat first
        | rw [CC.PTree.gss]
        | rw [CC.PTree.gso _ _ _ _ (by decide +kernel)]
    · exact hl
    · exact hr
  obtain ⟨hleft, hright, hm0, hm1, ha, hb, hm2⟩ := reads
  have evalLeft : CC.doEvalExpr world e le0 m lhsExpr = some (.Vlong (left lhs)) := by
    simp only [lhsExpr, CC.doEvalExpr, hleft, hm0, CC.typeof]
    rfl
  have evalRight : CC.doEvalExpr world e le1 m rhsExpr = some (.Vlong (right rhs)) := by
    simp only [rhsExpr, CC.doEvalExpr, hright, hm1, CC.typeof]
    rfl
  have evalResult : CC.doEvalExpr world e le2 m resultExpr = some (.Vlong (result lhs rhs)) := by
    simp only [resultExpr, CC.doEvalExpr, ha, hb, hm2, CC.typeof]
    rfl
  have leftRun := assign_run world e le0 m k ___kprog_a64_sub_lhs lhsExpr
    (.Ssequence rhsCode (.Ssequence resultCode stores)) (.Vlong (left lhs)) evalLeft
  have rightRun := assign_run world e le1 m k ___kprog_a64_sub_rhs rhsExpr
    (.Ssequence resultCode stores) (.Vlong (right rhs)) evalRight
  have resultRun := assign_run world e le2 m k ___kprog_a64_sub_res resultExpr
    stores (.Vlong (result lhs rhs)) evalResult
  exact (leftRun.trans rightRun).trans resultRun

/-- Execute the actual SUB-family selector and W/X arithmetic, reaching the
original four flag stores without changing the heap, locals or caller. -/
theorem execute (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv)
    (m : CC.Mem) (k : CC.Cont) (lhs rhs : BitVec 64) 
    (hw : le.get ___a64_l_width__8 = some (.Vint 8))
    (hl : le.get ___a64_l_lhs = some (.Vlong lhs))
    (hr : le.get ___a64_l_rhs = some (.Vlong rhs)) :
    InternalRun world 44 (.State procedure Arm64CiliumCallerConfigLdpCmpCalls.flagLoop k e le m)
      (.State procedure stores (continuation k) e (temps le lhs rhs) m) := by
  exact ((enter world e le m k).trans (prepare world e le m (continuation k) hw)).trans
    (calculate world e le m (continuation k) lhs rhs hl hr)

/-- All five operands consumed by the pending original flag stores are derived
from the exact eleven source temporary writes. -/
theorem values (le : CC.TempEnv) (lhs rhs : BitVec 64) :
    (temps le lhs rhs).get ___kprog_a64_sub_mask = some (.Vlong (mask)) ∧
    (temps le lhs rhs).get ___kprog_a64_sub_sign = some (.Vlong (sign)) ∧
    (temps le lhs rhs).get ___kprog_a64_sub_lhs = some (.Vlong (left lhs)) ∧
    (temps le lhs rhs).get ___kprog_a64_sub_rhs = some (.Vlong (right rhs)) ∧
    (temps le lhs rhs).get ___kprog_a64_sub_res = some (.Vlong (result lhs rhs)) := by
  dsimp only [temps, readyTemps]
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  all_goals
    repeat first
      | rw [CC.PTree.gss]
      | rw [CC.PTree.gso _ _ _ _ (by decide +kernel)]


end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpFlags
