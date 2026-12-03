import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStoreResources

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedContext
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation initialTemps)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerContext

/-- Reuse the actual795-local allocation, now justified in the linked environment. -/
theorem allocated (m : CC.Mem) :
    CC.AllocVariables ge.genv_cenv CC.emptyEnv m procedure.fn_vars
      (allocation m).1 (allocation m).2 := by
  apply CC.doAllocVariables_sound
  rw [Arm64CiliumCallerLinkedProgram.linked_allocation]

/-- Same original caller entry ABI and temporaries, with linked-world allocation. -/
theorem entry_valid (m : CC.Mem) (context : CC.Val) :
    CC.FunctionEntry2 ge procedure [context] m
      (allocation m).1 (initialTemps context) (allocation m).2 := by
  cases Arm64CiliumCallerLink.entry_valid m context with
  | intro vars params disjoint _ bind =>
      exact .intro vars params disjoint (allocated m) bind

private noncomputable def abiComposite : CC.Composite := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerContext.layout
    let lookup := info.type.getAppArgs[0]!
    unless lookup.isAppOfArity ``Eq 3 do throwError "original ABI lookup certificate changed"
    let rhs := lookup.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "original ABI composite absent"
    Lean.Elab.Tactic.closeMainGoal `original_checked_abi_composite rhs.getAppArgs[1]!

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
  exact (CC.allocVariables_env_other (Arm64CiliumCallerLink.allocated m) absent).trans
    (CC.PTree.gempty _kprog_c_context_pointer)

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

private theorem writeback_at (e : CC.Env) (block : CC.Block)
    (binding : e.get ___a64_sim_abi = some (block,abiType))
    (endPointer : Bool) (result : CC.Block) (resultOfs : CC.Integers.Ptrofs)
    (supplied after : CC.Mem)
    (stored : CC.Mem.store .Mint64 supplied block (offset endPointer)
      (.Vptr result resultOfs) = some after) (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 4
      (.Returnstate (.Vptr result resultOfs)
        (.Kcall (some (temp endPointer)) procedure e le (continuation endPointer k)) supplied)
      (.State procedure (next endPointer) k e
        (le.set (temp endPointer) (.Vptr result resultOfs)) after) := by
  let updated := le.set (temp endPointer) (.Vptr result resultOfs)
  have target : CC.doEvalLvalue ge e updated supplied
      (.Efield (.Evar ___a64_sim_abi abiType) (field endPointer) pointerType) =
      some (block,CC.Integers.Ptrofs.repr (offset endPointer),.Full) := by
    simp only [CC.doEvalLvalue,CC.doEvalExpr,CC.lvalOfVar,binding,
      CC.doDerefLoc,abiType,CC.accessMode,CC.typeof,CC.lvalOfField,
      layout.1,layout.2.2.1 endPointer]
    cases endPointer <;> rfl
  have value : CC.doEvalExpr ge e updated supplied
      (.Etempvar (temp endPointer) pointerType) = some (.Vptr result resultOfs) :=
    CC.PTree.gss _ _ _
  have cast : CC.Cop.semCast (.Vptr result resultOfs) pointerType pointerType supplied =
      some (.Vptr result resultOfs) := rfl
  have assigned : CC.doAssignLoc ge.genv_cenv pointerType supplied block
      (CC.Integers.Ptrofs.repr (offset endPointer)) .Full (.Vptr result resultOfs) = some after := by
    cases endPointer <;> exact stored
  have step : CC.Step2 ge
      (.State procedure (assign endPointer) (.Kseq (next endPointer) k) e updated supplied) CC.E0
      (.State procedure .Sskip (.Kseq (next endPointer) k) e updated after) := by
    apply CC.doStep_sound
    simp only [assign,CC.doStep,target,value,CC.typeof,cast,assigned]
  have run : InternalRun ge 4
      (.Returnstate (.Vptr result resultOfs) (.Kcall (some (temp endPointer)) procedure e le (continuation endPointer k)) supplied)
      (.State procedure (next endPointer) k e updated after) := by
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl)
        (.step trivial step (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))))
  exact run

/-- The real callback RETURN and original ABI assignment execute4internal
steps. The successful store/readback comes from actual ABI allocation. -/
theorem writeback {m supplied : CC.Mem} (abi : ABI m) (endPointer : Bool)
    (result : CC.Block) (resultOfs : CC.Integers.Ptrofs)
    (access : supplied.access = (allocation m).2.access)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ after,
      InternalRun ge 4
        (.Returnstate (.Vptr result resultOfs) (callContinuation (m := m) endPointer le k) supplied)
        (.State procedure (next endPointer) k (allocation m).1
          (le.set (temp endPointer) (.Vptr result resultOfs)) after) ∧
      CC.Mem.store .Mint64 supplied abi.block (offset endPointer)
        (.Vptr result resultOfs) = some after ∧
      CC.Mem.load .Mint64 after abi.block (offset endPointer) =
        some (.Vptr result resultOfs) ∧
      (∀ b,b ≠ abi.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c supplied b o) ∧
      FrameBelow m.nextblock supplied after ∧ after.access = supplied.access ∧
      after.nextblock = supplied.nextblock := by
  have valid := pointer_writable abi endPointer access
  obtain ⟨after,stored⟩ : ∃ after,
      CC.Mem.store .Mint64 supplied abi.block (offset endPointer)
        (.Vptr result resultOfs) = some after := by
    simp only [CC.Mem.store,valid,ite_true]
    exact ⟨_,rfl⟩
  have run := writeback_at (allocation m).1 abi.block abi.binding endPointer result resultOfs
    supplied after stored le k
  exact ⟨after,run,stored,CC.Mem.load_store_same stored,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store abi.fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩

/-- One actual exported context call with its real external semantic outcome.
Trace and supplied heap remain explicit;writeback is the same invocation. -/
theorem execute_pair {m before supplied : CC.Mem} (abi : ABI m) (endPointer : Bool)
    (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (result : CC.Block) (resultOfs : CC.Integers.Ptrofs) (trace : CC.Trace)
    (provider : CC.externalCall effect ge.genv_genv.toSenv
      [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (CC.Integers.Int.repr (inputOffset endPointer))]
      before trace (.Vptr result resultOfs) supplied)
    (access : supplied.access = (allocation m).2.access)
    (le : CC.TempEnv) (k : CC.Cont) (input : le.get _ctx = some (.Vptr ctx ctxOfs)) :
    ∃ after,
      CC.Star (CC.Step2 ge)
        (.State procedure (stage endPointer) k (allocation m).1 le before)
        trace (.State procedure (next endPointer) k (allocation m).1
          (le.set (temp endPointer) (.Vptr result resultOfs)) after) ∧
      CC.Mem.store .Mint64 supplied abi.block (offset endPointer) (.Vptr result resultOfs) = some after ∧
      CC.Mem.load .Mint64 after abi.block (offset endPointer) = some (.Vptr result resultOfs) ∧
      (∀ b,b ≠ abi.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c supplied b o) ∧
      FrameBelow m.nextblock supplied after ∧ after.access = supplied.access ∧
      after.nextblock = supplied.nextblock := by
  obtain ⟨after,suffix,stored,read,other,frame,access,next⟩ :=
    writeback abi endPointer result resultOfs access le k
  have externalStep : CC.Star (CC.Step2 ge)
      (.Callstate callee [.Vptr ctx ctxOfs,.Vint (0#32),
        .Vint (CC.Integers.Int.repr (inputOffset endPointer))]
        (callContinuation (m := m) endPointer le k) before)
      trace (.Returnstate (.Vptr result resultOfs)
        (callContinuation (m := m) endPointer le k) supplied) :=
    .step _ _ _ _ _ _ (.external_function _ _ _ _ _ _ _ _ _ _ provider) (.refl _)
      (by simp [CC.E0,CC.Eapp])
  refine ⟨after,?_,stored,read,other,frame,access,next⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using
    star_trans (call_ready endPointer ctx ctxOfs le k input).sound (star_trans externalStep suffix.sound)



end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedContext
