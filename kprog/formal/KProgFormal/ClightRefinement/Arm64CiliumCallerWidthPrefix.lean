import KProgFormal.ClightRefinement.Arm64CiliumCallerReaderEntry
import KProgFormal.ClightRefinement.Arm64Width

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerWidthPrefix
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure ge allocation)

noncomputable def widthCall : CC.Stmt := s_trusted_arm64_arm64_sim_xdp_31
noncomputable def setWidth : CC.Stmt :=
  .Sset ___a64_l_width (.Ecast (.Etempvar _t'133 CC.tuchar) CC.tuchar)
noncomputable def next : CC.Stmt :=
  by
    run_tac do
      let mut node ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerVectorPointerLoopSource.after)) none
      for index in [0, 1, 0] do
        node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf node)
        node := node.getAppArgs[index]!
      node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf node)
      unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual first instruction body changed"
      Lean.Elab.Tactic.closeMainGoal `actual_first_instruction_next node.getAppArgs[1]!
noncomputable def body : CC.Stmt := .Ssequence (.Ssequence widthCall setWidth) next
noncomputable def loop : CC.Stmt := .Sloop body .Sbreak
noncomputable def rest : CC.Stmt := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerVectorPointerLoopSource.after)) none
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual first instruction successor changed"
    Lean.Elab.Tactic.closeMainGoal `actual_first_instruction_rest node.getAppArgs[1]!

theorem source : Arm64CiliumCallerVectorPointerLoopSource.after =
    .Ssequence (.Slabel _arm64_l_0 loop) rest := rfl
theorem call_source : widthCall =
    .Scall (some _t'133)
      (.Evar _arm64_width_effective (.Tfunction [CC.tuchar] CC.tuchar CC.cc_default))
      [.Econst_int (8#32) CC.tuint] := rfl

private theorem resolved :
    (CC.Genv.findSymbol ge.genv_genv _arm64_width_effective).bind
      (CC.Genv.findFunctPtr ge.genv_genv) = some (.Internal f_arm64_width_effective) := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

theorem callee_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv _arm64_width_effective = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal f_arm64_width_effective) :=
  (Option.bind_eq_some_iff
    (x := CC.Genv.findSymbol ge.genv_genv _arm64_width_effective)
    (f := CC.Genv.findFunctPtr ge.genv_genv)
    (b := .Internal f_arm64_width_effective)).mp resolved

theorem unshadowed (m : CC.Mem) :
    (allocation m).1.get _arm64_width_effective = none := by
  have absent : _arm64_width_effective ∉ CC.varNames procedure.fn_vars := by decide +kernel
  simpa only [CC.emptyEnv,CC.PTree.gempty] using
    CC.allocVariables_env_other (Arm64CiliumCallerLink.allocated m) absent

noncomputable def continuation (k : CC.Cont) : CC.Cont :=
  .Kseq setWidth (.Kseq next (.Kloop1 body .Sbreak (.Kseq rest k)))
noncomputable def callContinuation {m : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'133) procedure (allocation m).1 le (continuation k)
noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  (le.set _t'133 (.Vint (8#32))).set ___a64_l_width (.Vint (8#32))

/-- Actual symbol lookup and the original label/loop prefix reach the real internal helper. -/
theorem call_ready_in (world : CC.CGenv)
    (lookup : ∃ b, CC.Genv.findSymbol world.genv_genv _arm64_width_effective = some b ∧
      CC.Genv.findFunctPtr world.genv_genv b = some (.Internal f_arm64_width_effective)) {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun world 6
      (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 le memory)
      (.Callstate (.Internal f_arm64_width_effective) [.Vint (8#32)] (callContinuation (m := m) le k) memory) := by
  obtain ⟨block,symbol,function⟩ := lookup
  have fn : CC.EvalExpr world (allocation m).1 le memory
      (.Evar _arm64_width_effective (.Tfunction [CC.tuchar] CC.tuchar CC.cc_default))
      (.Vptr block 0) :=
    .Elvalue _ block 0 .Full (.Vptr block 0)
      (.Evar_global _arm64_width_effective block _ (unshadowed m) symbol) (.reference rfl)
  have args : CC.EvalExprlist world (allocation m).1 le memory
      [.Econst_int (8#32) CC.tuint] [CC.tuchar] [.Vint (8#32)] :=
    .cons _ _ _ _ _ _ _ (.Econst_int (8#32) CC.tuint) rfl .nil
  have callStep : CC.Step2 world
      (.State procedure widthCall (continuation k) (allocation m).1 le memory) CC.E0
      (.Callstate (.Internal f_arm64_width_effective) [.Vint (8#32)]
        (callContinuation (m := m) le k) memory) := by
    rw [call_source]
    exact CC.Step.call procedure (some _t'133) _ _ (continuation k) (allocation m).1 le memory
      [CC.tuchar] CC.tuchar CC.cc_default (.Vptr block 0) [.Vint (8#32)]
      (.Internal f_arm64_width_effective) rfl fn args function rfl
  rw [source]
  exact .step trivial (CC.Step.seq procedure _ rest k (allocation m).1 le memory)
    (.step trivial (CC.Step.label procedure _arm64_l_0 loop (.Kseq rest k) (allocation m).1 le memory)
      (.step trivial (CC.Step.loop procedure body .Sbreak (.Kseq rest k) (allocation m).1 le memory)
        (.step trivial (CC.Step.seq procedure (.Ssequence widthCall setWidth) next
          (.Kloop1 body .Sbreak (.Kseq rest k)) (allocation m).1 le memory)
          (.step trivial (CC.Step.seq procedure widthCall setWidth
            (.Kseq next (.Kloop1 body .Sbreak (.Kseq rest k))) (allocation m).1 le memory)
            (.step trivial callStep (.refl _))))))


/-- Keep the original exported-world call interface as an instance. -/
theorem call_ready {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 6
      (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 le memory)
      (.Callstate (.Internal f_arm64_width_effective) [.Vint (8#32)] (callContinuation (m := m) le k) memory) :=
  call_ready_in ge callee_lookup le k

/-- The actual caller export has different temporary identifiers; execute that body directly. -/
theorem helper_in (world : CC.CGenv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun world 6
      (.Callstate (.Internal f_arm64_width_effective) [.Vint (8#32)] k memory)
      (.Returnstate (.Vint (8#32)) (CC.callCont k) memory) := by
  have empty : (CC.PTree.empty : CC.Env).elements = [] := rfl
  have ids : _code ≠ _t'1 := by decide +kernel
  apply internalRun_of_steps
  all_goals
    simp [empty,ids,steps,InternalPath,InternalState,CC.doStep,CC.doFunctionEntry2,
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

/-- Keep the original helper interface as the same computation. -/
theorem helper (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 6
      (.Callstate (.Internal f_arm64_width_effective) [.Vint (8#32)] k memory)
      (.Returnstate (.Vint (8#32)) (CC.callCont k) memory) :=
  helper_in ge memory k

private theorem leave_in (world : CC.CGenv) {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun world 4
      (.Returnstate (.Vint (8#32)) (callContinuation (m := m) le k) memory)
      (.State procedure next (.Kloop1 body .Sbreak (.Kseq rest k)) (allocation m).1 (resultEnv le) memory) := by
  let updated := le.set _t'133 (.Vint (8#32))
  have evaluated : CC.EvalExpr world (allocation m).1 updated memory
      (.Ecast (.Etempvar _t'133 CC.tuchar) CC.tuchar) (.Vint (8#32)) :=
    .Ecast _ _ _ _ (.Etempvar _t'133 CC.tuchar (.Vint (8#32)) (CC.PTree.gss _ _ _)) rfl
  have setStep : CC.Step2 world
      (.State procedure setWidth (.Kseq next (.Kloop1 body .Sbreak (.Kseq rest k)))
        (allocation m).1 updated memory) CC.E0
      (.State procedure .Sskip (.Kseq next (.Kloop1 body .Sbreak (.Kseq rest k)))
        (allocation m).1 (resultEnv le) memory) :=
    CC.Step.set procedure ___a64_l_width _ _ (allocation m).1 updated memory (.Vint (8#32)) evaluated
  exact .step trivial
    (CC.Step.returnstate (.Vint (8#32)) (some _t'133) procedure (allocation m).1 le (continuation k) memory)
    (.step trivial (CC.Step.skip_seq procedure setWidth
      (.Kseq next (.Kloop1 body .Sbreak (.Kseq rest k))) (allocation m).1 updated memory)
      (.step trivial setStep
        (.step trivial (CC.Step.skip_seq procedure next (.Kloop1 body .Sbreak (.Kseq rest k))
          (allocation m).1 (resultEnv le) memory) (.refl _))))


/-- Six prefix steps, six actual helper steps and four return/set steps preserve the whole heap. -/
theorem execute_in (world : CC.CGenv)
    (lookup : ∃ b, CC.Genv.findSymbol world.genv_genv _arm64_width_effective = some b ∧
      CC.Genv.findFunctPtr world.genv_genv b = some (.Internal f_arm64_width_effective)) {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun world 16
      (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 le memory)
      (.State procedure next (.Kloop1 body .Sbreak (.Kseq rest k)) (allocation m).1 (resultEnv le) memory) := by
  have run := (call_ready_in world lookup (m := m) le k).trans
    ((helper_in world memory (callContinuation (m := m) le k)).trans (leave_in world (m := m) le k))
  simpa only [CC.callCont] using run


/-- Preserve the complete original exported-world API. -/
theorem execute {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 16
      (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 le memory)
      (.State procedure next (.Kloop1 body .Sbreak (.Kseq rest k)) (allocation m).1 (resultEnv le) memory) :=
  execute_in ge callee_lookup le k

end KProgFormal.ClightRefinement.Arm64CiliumCallerWidthPrefix
