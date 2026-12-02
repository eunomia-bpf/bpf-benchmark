import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfNext

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextWidth
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)
variable (world : CC.CGenv)
private noncomputable def widthType : CC.Ty := .Tfunction [CC.tuchar] CC.tuchar CC.cc_default

private structure Parts where
  body : CC.Stmt
  call : CC.Stmt
  setWidth : CC.Stmt
  tail : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label34 ADD body changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigHalfNext.landed)) none
    let loop ← peel original ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let pair ← peel body[0]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_ldp_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[loop[0]!,pair[0]!,pair[1]!,body[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_ldp_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def body : CC.Stmt := by run_tac cache (← `(parts.body))
noncomputable def call : CC.Stmt := by run_tac cache (← `(parts.call))
noncomputable def setWidth : CC.Stmt := by run_tac cache (← `(parts.setWidth))
noncomputable def tail : CC.Stmt := by run_tac cache (← `(parts.tail))
noncomputable def callCont (k : CC.Cont) : CC.Cont :=
  .Kseq setWidth (.Kseq tail (.Kloop1 body .Sbreak k))

theorem source : Arm64CiliumCallerConfigHalfNext.landed = .Sloop body .Sbreak ∧
    body = .Ssequence (.Ssequence call setWidth) tail ∧
    call = .Scall (some _t'1445) (.Evar _arm64_width_effective widthType)
      [.Econst_int (CC.Integers.Int.repr 8) CC.tuint] ∧
    setWidth = .Sset ___a64_l_width__10 (.Ecast (.Etempvar _t'1445 CC.tuchar) CC.tuchar) := ⟨rfl,rfl,rfl,rfl⟩

/-- The goto-resolved label34 statement enters its original width call. -/
theorem enter (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun world 3
      (.State procedure Arm64CiliumCallerConfigHalfNext.landed k e le memory)
      (.State procedure call (callCont k) e le memory) := by
  simp only [(source).1,(source).2.1]
  run_tac do
    for _ in [:3] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic| rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

private noncomputable def widthCont (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'1445) procedure e le (callCont k)
noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  (le.set _t'1445 (.Vint (8#32))).set ___a64_l_width__10 (.Vint (8#32))
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (b : CC.Block)
    (free : e.get _arm64_width_effective = none)
    (symbol : CC.Genv.findSymbol world.genv_genv _arm64_width_effective = some b)
    (found : CC.Genv.findFunctPtr world.genv_genv b = some (.Internal f_arm64_width_effective)) :
    InternalRun world 11
      (.State procedure call (callCont k) e le memory)
      (.State procedure tail (.Kloop1 body .Sbreak k) e (resultEnv le) memory) := by
  have ready : InternalRun world 1
      (.State procedure call
        (callCont k) e le memory)
      (.Callstate (.Internal f_arm64_width_effective) [.Vint 8] (widthCont e le k) memory) := by
    apply InternalRun.step
    · trivial
    · rw [source.2.2.1]
      apply CC.Step.call (tyargs := [CC.tuchar]) (tyres := CC.tuchar) (cconv := CC.cc_default) (vf := .Vptr b 0)
      · rfl
      · apply CC.doEvalExpr_sound
        simp only [CC.doEvalExpr,CC.lvalOfVar,free,symbol]
        rfl
      · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ rfl
      · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
      · rfl
    · exact .refl _
  have helper : InternalRun world 6
      (.Callstate (.Internal f_arm64_width_effective) [CC.Val.Vint 8] (widthCont e le k) memory)
      (.Returnstate (CC.Val.Vint 8) (widthCont e le k) memory) := by
    have empty : (CC.PTree.empty : CC.Env).elements = [] := rfl
    have ids : _code ≠ _t'1 := by decide +kernel
    apply internalRun_of_steps
    all_goals
      simp [empty,ids,widthCont,CC.callCont,steps,InternalPath,InternalState,CC.doStep,CC.doFunctionEntry2,
        f_arm64_width_effective,CC.listNorepet,CC.varNames,CC.listDisjoint,CC.doAllocVariables,
        CC.bindParameterTemps,CC.createUndefTemps,CC.doEvalExpr,CC.typeof,CC.typeconv,
        CC.removeAttributes,CC.tattr,CC.tuchar,CC.tuint,CC.tint,
        CC.Cop.semBinaryOperation,CC.Cop.semCmp,CC.Cop.classifyCmp,
        CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,
        CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,
        CC.Cop.boolVal,CC.Cop.classifyBool,CC.Val.ofBool,
        CC.Integers.Int.cmpu,CC.Integers.MI.cmpu,CC.Integers.Int.eq,CC.Integers.MI.eq,
        CC.Integers.Int.zero,CC.Integers.Int.one,CC.Integers.MI.zero,CC.Integers.MI.one,
        CC.Integers.Int.repr,CC.Integers.MI.repr,CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,
        CC.Eapp,CC.E0,CC.Val.Vtrue,CC.Val.Vfalse,CC.blocksOfEnv,CC.emptyEnv,CC.Mem.freeList]
  have leave : InternalRun world 4 (.Returnstate (.Vint 8) (widthCont e le k) memory)
      (.State procedure tail (.Kloop1 body .Sbreak k) e (resultEnv le) memory) := by
    run_tac do
      for _ in [:4] do
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
        Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
        Lean.Elab.Tactic.evalTactic (← `(tactic|
          simp only [widthCont,callCont,source.2.2.2,
            CC.doStep,CC.doEvalExpr,CC.callCont,CC.setOpttemp,CC.PTree.gss] <;> rfl))
      Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))
  exact ready.trans (helper.trans leave)



theorem value (le : CC.TempEnv) :
    (resultEnv le).get ___a64_l_width__10 = some (.Vint (8#32)) := CC.PTree.gss _ _ _
theorem frame (le : CC.TempEnv) (id : CC.Ident) (notReturn : id ≠ _t'1445) (notWidth : id ≠ ___a64_l_width__10) :
    (resultEnv le).get id = le.get id := by
  simp only [resultEnv,CC.PTree.gso _ _ _ _ notWidth.symm,CC.PTree.gso _ _ _ _ notReturn.symm]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextWidth
