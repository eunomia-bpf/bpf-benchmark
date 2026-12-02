import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVAllocation
import KProgFormal.ClightRefinement.Arm64CiliumCallerContext

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContextCall
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation initialTemps)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerContext

private noncomputable def abiComposite : CC.Composite := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerContext.layout
    let lookup := info.type.getAppArgs[0]!
    unless lookup.isAppOfArity ``Eq 3 do throwError "original ABI lookup certificate changed"
    let rhs := lookup.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "original ABI composite absent"
    Lean.Elab.Tactic.closeMainGoal `current_abi_composite rhs.getAppArgs[1]!

private theorem abi_lookup : ge.genv_cenv.get _arm64_sim_xdp_abi = some abiComposite := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

private theorem abi_size : CC.sizeof ge.genv_cenv abiType = 40 := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

private theorem field_offset (endPointer : Bool) :
    CC.fieldOffset ge.genv_cenv (field endPointer) abiComposite.co_members = .OK (offset endPointer,.Full) := by
  cases endPointer <;> rfl
private theorem cb_offset :
    CC.fieldOffset ge.genv_cenv _cb abiComposite.co_members = .OK (16,.Full) := rfl

/-- Actual linked composite lookup and offsets, without global-environment equality. -/
theorem layout :
    ge.genv_cenv.get _arm64_sim_xdp_abi = some abiComposite ∧
    CC.sizeof ge.genv_cenv abiType = 40 ∧
    (∀ endPointer,CC.fieldOffset ge.genv_cenv (field endPointer) abiComposite.co_members =
      .OK (offset endPointer,.Full)) ∧
    CC.fieldOffset ge.genv_cenv _cb abiComposite.co_members = .OK (16,.Full) :=
  ⟨abi_lookup,abi_size,field_offset,cb_offset⟩

private theorem resolved :
    (CC.Genv.findSymbol ge.genv_genv _kprog_c_context_pointer).bind
      (CC.Genv.findFunctPtr ge.genv_genv) = some callee := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

theorem callee_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv _kprog_c_context_pointer = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some callee :=
  (Option.bind_eq_some_iff (x := CC.Genv.findSymbol ge.genv_genv _kprog_c_context_pointer)
    (f := CC.Genv.findFunctPtr ge.genv_genv) (b := callee)).mp resolved

private theorem unshadowed (m : CC.Mem) :
    (allocation m).1.get _kprog_c_context_pointer = none := by
  have absent : _kprog_c_context_pointer ∉ CC.varNames procedure.fn_vars := by
    rw [Arm64CiliumCallerLink.variable_names_source]
    decide +kernel
  exact Arm64CiliumCallerMOVAllocation.unshadowed m _kprog_c_context_pointer absent

noncomputable def continuation (endPointer : Bool) (k : CC.Cont) : CC.Cont :=
  .Kseq (assign endPointer) (.Kseq (next endPointer) k)
noncomputable def callContinuation {m : CC.Mem} (endPointer : Bool)
    (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some (temp endPointer)) procedure (allocation m).1 le (continuation endPointer k)

private theorem call_ready_at (world : CC.CGenv) (e : CC.Env) (before : CC.Mem)
    (endPointer : Bool) (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (le : CC.TempEnv) (k : CC.Cont) (b : CC.Block)
    (free : e.get _kprog_c_context_pointer = none)
    (symbol : CC.Genv.findSymbol world.genv_genv _kprog_c_context_pointer = some b)
    (found : CC.Genv.findFunctPtr world.genv_genv b = some callee)
    (input : le.get _ctx = some (.Vptr ctx ctxOfs)) :
    InternalRun world 3
      (.State procedure (stage endPointer) k e le before)
      (.Callstate callee [.Vptr ctx ctxOfs,.Vint (0#32),
        .Vint (CC.Integers.Int.repr (inputOffset endPointer))]
        (.Kcall (some (temp endPointer)) procedure e le (continuation endPointer k)) before) := by
  have fn : CC.doEvalExpr world e le before
      (.Evar _kprog_c_context_pointer functionType) = some (.Vptr b 0) := by
    simp only [CC.doEvalExpr,CC.lvalOfVar,free,symbol]
    rfl
  have args : CC.doEvalExprlist world e le before
      [.Etempvar _ctx contextType,.Econst_int (CC.Integers.Int.repr 0) CC.tuint,
        .Econst_long (CC.Integers.Int64.repr (inputOffset endPointer)) CC.tulong]
      argTypes = some [.Vptr ctx ctxOfs,.Vint (0#32),
        .Vint (CC.Integers.Int.repr (inputOffset endPointer))] := by
    simp only [CC.doEvalExprlist,CC.doEvalExpr,input,argTypes]
    cases endPointer <;> rfl
  have callable : CC.Genv.findFunct world.genv_genv (.Vptr b 0) = some callee := by
    simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,
      CC.Integers.MI.eq,CC.Integers.MI.zero] using found
  have step : CC.Step2 world
      (.State procedure (call endPointer) (continuation endPointer k) e le before) CC.E0
      (.Callstate callee [.Vptr ctx ctxOfs,.Vint (0#32),
        .Vint (CC.Integers.Int.repr (inputOffset endPointer))]
        (.Kcall (some (temp endPointer)) procedure e le (continuation endPointer k)) before) := by
    apply CC.Step.call
    · rfl
    · exact CC.doEvalExpr_sound _ _ _ _ _ _ fn
    · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ args
    · exact callable
    · rfl
  rw [source]
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.step trivial step (.refl _)))


/-- Exact original context-argument casts,including long0/4 to declared uint. -/
theorem call_ready {m before : CC.Mem} (endPointer : Bool) (ctx : CC.Block)
    (ctxOfs : CC.Integers.Ptrofs) (le : CC.TempEnv) (k : CC.Cont)
    (input : le.get _ctx = some (.Vptr ctx ctxOfs)) :
    InternalRun ge 3
      (.State procedure (stage endPointer) k (allocation m).1 le before)
      (.Callstate callee [.Vptr ctx ctxOfs,.Vint (0#32),
        .Vint (CC.Integers.Int.repr (inputOffset endPointer))]
        (callContinuation (m := m) endPointer le k) before) := by
  obtain ⟨b,symbol,found⟩ := callee_lookup
  exact call_ready_at ge (allocation m).1 before endPointer ctx ctxOfs le k b
    (unshadowed m) symbol found input

/-- Reach the actual first external context adapter from the real current
three-unit caller entry. No provider outcome or old-world execution is assumed. -/
theorem from_entry (m : CC.Mem) (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs) (k : CC.Cont) :
    InternalRun ge 4 (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m)
      (.Callstate callee [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (0#32)]
        (callContinuation (m := m) false (initialTemps (.Vptr ctx ctxOfs)) k) (allocation m).2) := by
  have ready := call_ready (m := m) (before := (allocation m).2) false ctx ctxOfs
    (initialTemps (.Vptr ctx ctxOfs)) k (CC.PTree.gss _ _ _)
  refine .step trivial (Arm64CiliumCallerMOVAllocation.entry_step m (.Vptr ctx ctxOfs) k) ?_
  have reprZero : CC.Integers.Int.repr 0 = (0#32) := by decide +kernel
  simpa only [first_stage,inputOffset,Bool.false_eq_true,ite_false,reprZero] using ready

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContextCall
