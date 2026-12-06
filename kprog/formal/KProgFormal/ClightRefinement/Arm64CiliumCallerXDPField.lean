import KProgFormal.ClightRefinement.Arm64CiliumCallerXDPPointer

set_option Elab.async false
set_option linter.unusedSimpArgs false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerXDPField
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64MemcpyReadCall (reader)
open Arm64CiliumCallerContext (offset inputOffset effect argTypes pointerType functionType callee)

private structure Parts where
  guarded : CC.Stmt
  guardStart : CC.Stmt
  first : CC.Stmt
  firstBranch : CC.Stmt
  finalGuard : CC.Stmt
  fieldBody : CC.Stmt
  widthGuard : CC.Stmt
  copyMemory : CC.Stmt
  firstLoop : CC.Stmt
  secondLoop : CC.Stmt
  firstCall : CC.Stmt
  secondCall : CC.Stmt
  firstCopy : CC.Stmt
  secondCopy : CC.Stmt

private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual selected XDP field source changed"
      pure node.getAppArgs
    let source ← peel (← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerXDPContext.afterContext)) none) ``CC.Stmt.Ssequence 2
    let guarded ← peel source[0]! ``CC.Stmt.Ssequence 2
    let start ← peel guarded[0]! ``CC.Stmt.Ssequence 2
    let branch ← peel guarded[1]! ``CC.Stmt.Sifthenelse 3
    let fieldBody ← peel branch[1]! ``CC.Stmt.Ssequence 2
    let choice ← peel fieldBody[0]! ``CC.Stmt.Sifthenelse 3
    let second ← peel choice[2]! ``CC.Stmt.Sifthenelse 3
    let firstLoop ← peel choice[1]! ``CC.Stmt.Sloop 2
    let firstPair ← peel firstLoop[0]! ``CC.Stmt.Ssequence 2
    let secondLoop ← peel second[1]! ``CC.Stmt.Sloop 2
    let secondPair ← peel secondLoop[0]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_xdp_field_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[source[0]!,guarded[0]!,start[0]!,start[1]!,guarded[1]!,branch[1]!,fieldBody[1]!,source[1]!,choice[1]!,second[1]!,firstPair[0]!,secondPair[0]!,firstPair[1]!,secondPair[1]!])

private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_xdp_field_part
    (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))

private noncomputable def guarded : CC.Stmt := by run_tac cache (← `(parts.guarded))
private noncomputable def guardStart : CC.Stmt := by run_tac cache (← `(parts.guardStart))
private noncomputable def first : CC.Stmt := by run_tac cache (← `(parts.first))
private noncomputable def firstBranch : CC.Stmt := by run_tac cache (← `(parts.firstBranch))
private noncomputable def finalGuard : CC.Stmt := by run_tac cache (← `(parts.finalGuard))
private noncomputable def fieldBody : CC.Stmt := by run_tac cache (← `(parts.fieldBody))
private noncomputable def widthGuard : CC.Stmt := by run_tac cache (← `(parts.widthGuard))
private noncomputable def copyMemory : CC.Stmt := by run_tac cache (← `(parts.copyMemory))
private noncomputable def firstLoop : CC.Stmt := by run_tac cache (← `(parts.firstLoop))
private noncomputable def secondLoop : CC.Stmt := by run_tac cache (← `(parts.secondLoop))
private noncomputable def firstCall : CC.Stmt := by run_tac cache (← `(parts.firstCall))
private noncomputable def secondCall : CC.Stmt := by run_tac cache (← `(parts.secondCall))
private noncomputable def firstCopy : CC.Stmt := by run_tac cache (← `(parts.firstCopy))
private noncomputable def secondCopy : CC.Stmt := by run_tac cache (← `(parts.secondCopy))

private theorem source : Arm64CiliumCallerXDPContext.afterContext = .Ssequence guarded copyMemory := rfl
private theorem guarded_source : guarded = .Ssequence guardStart finalGuard := rfl
private theorem start_source : guardStart = .Ssequence first firstBranch := rfl

noncomputable def call (which : Bool) : CC.Stmt := if which then secondCall else firstCall
private noncomputable def copy (which : Bool) : CC.Stmt := if which then secondCopy else firstCopy
private noncomputable def temp (which : Bool) : CC.Ident := if which then Arm64Program._t'18 else Arm64Program._t'17
private noncomputable def guardedTemps (le : CC.TempEnv) : CC.TempEnv :=
  (le.set Arm64Program._t'22 (.Vint 1)).set Arm64Program._t'23 (.Vint 1)
private noncomputable def fieldCont (which : Bool) (k : CC.Cont) : CC.Cont :=
  .Kseq (copy which) (.Kloop1 (.Ssequence (call which) (copy which)) .Sbreak
    (.Kseq widthGuard (.Kseq copyMemory k)))

noncomputable def callContinuation (which : Bool) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some (temp which)) reader e (guardedTemps le) (fieldCont which k)

/-- Actual same-origin pointer subtraction yields the requested offset;
no cast from an undefined pointer or guessed native address is used. -/
theorem displacement_self (origin : CC.Integers.Ptrofs) (extra : BitVec 64) :
    Arm64CiliumCallerXDPContext.displacement origin origin extra = extra := by
  unfold Arm64CiliumCallerXDPContext.displacement
  rw [show CC.Integers.Ptrofs.sub origin origin = (0 : CC.Integers.Ptrofs) from BitVec.sub_self origin]
  simp [CC.Integers.Ptrofs.to_int64]

/-- Both original 64-bit context field guards, their actual short-circuit
assignments and the appropriate field loop reach the real adapter call. -/
private theorem guards (which : Bool) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (hoff : le.get Arm64Program.___a64_xdp_off =
      some (.Vlong (CC.Integers.Int64.repr (offset which))))
    (hwidth : le.get Arm64Program._width = some (.Vint 8)) :
    InternalRun ge (if which then 15 else 14)
      (.State reader Arm64CiliumCallerXDPContext.afterContext k e le m)
      (.State reader (call which) (fieldCont which k) e (guardedTemps le) m) := by
  cases which <;> apply internalRun_of_steps
  all_goals simp +decide [InternalPath,InternalState,steps,source,guarded_source,start_source,
    guarded,guardStart,first,firstBranch,finalGuard,fieldBody,widthGuard,copyMemory,firstLoop,secondLoop,
    Arm64Program.s_kprog_arm64_program_memory_read_19,Arm64Program.s_kprog_arm64_program_memory_read_20,
    Arm64Program.s_kprog_arm64_program_memory_read_21,call,copy,fieldCont,guardedTemps,offset,
    CC.doStep,CC.doEvalExpr,hoff,hwidth,CC.PTree.gss,CC.PTree.gso,
    CC.Cop.semBinaryOperation,CC.Cop.semCmp,CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semAnd,
    CC.Cop.semBinarith,CC.Cop.classifyCmp,CC.Cop.classifyBinarith,CC.Cop.binarithType,
    CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntLong,CC.Cop.castIntInt,
    CC.Cop.classifyBool,CC.Cop.boolVal,CC.Val.ofBool,CC.Val.Vtrue,CC.Val.Vfalse,
    CC.typeof,CC.typeconv,CC.removeAttributes,CC.tuchar,CC.tuint,CC.tint,CC.tbool,CC.tlong,CC.tulong,CC.tattr,CC.Archi.ptr64,
    CC.Integers.Int.cmpu,CC.Integers.Int.cmp,CC.Integers.MI.cmpu,CC.Integers.MI.cmp,
    CC.Integers.Int64.cmpu,CC.Integers.Int64.cmp,CC.Integers.Int.repr,CC.Integers.Int64.repr,
    CC.Integers.MI.repr,CC.Integers.Int.unsigned,CC.Integers.Int64.unsigned,CC.Integers.MI.unsigned,
    CC.Integers.Int.signed,CC.Integers.Int64.signed,CC.Integers.MI.signed,
    CC.Integers.Int64.and,CC.Integers.MI.and,CC.Integers.Int.eq,CC.Integers.MI.eq,
    CC.Integers.Int.zero,CC.Integers.MI.zero,CC.E0,CC.Eapp,List.nil_append]
  all_goals repeat' apply And.intro
  all_goals first | rfl | trivial

private theorem callee_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv Arm64Program._kprog_c_context_pointer = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some callee :=
  Arm64CiliumCallerLinkedContext.callee_lookup

/-- Reach the original dynamic adapter call for data or data_end, with its
actual input casts and complete continuation. No call outcome is supplied. -/
theorem call_ready (which : Bool) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (unshadowed : e.get Arm64Program._kprog_c_context_pointer = none)
    (context : le.get Arm64Program.___a64_xdp_ctx = some (.Vptr ctx ctxOfs))
    (hoff : le.get Arm64Program.___a64_xdp_off = some (.Vlong (CC.Integers.Int64.repr (offset which))))
    (hwidth : le.get Arm64Program._width = some (.Vint 8)) :
    InternalRun ge ((if which then 15 else 14)+1)
      (.State reader Arm64CiliumCallerXDPContext.afterContext k e le m)
      (.Callstate callee [.Vptr ctx ctxOfs,.Vint (0#32),
        .Vint (CC.Integers.Int.repr (inputOffset which))] (callContinuation which e le k) m) := by
  obtain ⟨b,symbol,found⟩ := callee_lookup
  have currentContext : (guardedTemps le).get Arm64Program.___a64_xdp_ctx = some (.Vptr ctx ctxOfs) := by
    simpa +decide only [guardedTemps,CC.PTree.gso] using context
  have fn : CC.doEvalExpr ge e (guardedTemps le) m
      (.Evar Arm64Program._kprog_c_context_pointer functionType) = some (.Vptr b 0) := by
    simp only [CC.doEvalExpr,CC.lvalOfVar,unshadowed,symbol]
    rfl
  have args : CC.doEvalExprlist ge e (guardedTemps le) m
      [.Etempvar Arm64Program.___a64_xdp_ctx (CC.tptr (.Tstruct Arm64Program._xdp_md CC.noattr)),
        .Econst_int (CC.Integers.Int.repr 0) CC.tuint,
        .Econst_long (CC.Integers.Int64.repr (inputOffset which)) CC.tulong]
      argTypes = some [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (CC.Integers.Int.repr (inputOffset which))] := by
    simp only [CC.doEvalExprlist,CC.doEvalExpr,currentContext,argTypes]
    cases which <;> rfl
  have callable : CC.Genv.findFunct ge.genv_genv (.Vptr b 0) = some callee := by
    simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
  have actual : InternalRun ge 1
      (.State reader (call which) (fieldCont which k) e (guardedTemps le) m)
      (.Callstate callee [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (CC.Integers.Int.repr (inputOffset which))]
        (callContinuation which e le k) m) := by
    cases which
    all_goals
      refine .step (by trivial) ?_ (.refl _)
      apply CC.Step.call
      · rfl
      · exact CC.doEvalExpr_sound _ _ _ _ _ _ fn
      · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ args
      · exact callable
      · rfl
  exact (guards which e le m k hoff hwidth).trans actual

/-- Keep the SAME actual external-call trace and supplied heap. The body
has not yet returned from this dynamic call; no provider purity is inferred. -/
theorem adapter (which : Bool) (e : CC.Env) (le : CC.TempEnv) (m supplied : CC.Mem) (k : CC.Cont)
    (ctx result : CC.Block) (ctxOfs resultOfs : CC.Integers.Ptrofs) (trace : CC.Trace)
    (unshadowed : e.get Arm64Program._kprog_c_context_pointer = none)
    (context : le.get Arm64Program.___a64_xdp_ctx = some (.Vptr ctx ctxOfs))
    (hoff : le.get Arm64Program.___a64_xdp_off = some (.Vlong (CC.Integers.Int64.repr (offset which))))
    (hwidth : le.get Arm64Program._width = some (.Vint 8))
    (outcome : CC.externalCall effect ge.genv_genv.toSenv
      [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (CC.Integers.Int.repr (inputOffset which))]
      m trace (.Vptr result resultOfs) supplied) :
    CC.Star (CC.Step2 ge)
      (.State reader Arm64CiliumCallerXDPContext.afterContext k e le m) trace
      (.Returnstate (.Vptr result resultOfs) (callContinuation which e le k) supplied) := by
  have externalStep : CC.Star (CC.Step2 ge)
      (.Callstate callee [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (CC.Integers.Int.repr (inputOffset which))]
        (callContinuation which e le k) m) trace
      (.Returnstate (.Vptr result resultOfs) (callContinuation which e le k) supplied) :=
    .step _ _ _ _ _ _ (.external_function _ _ _ _ _ _ _ _ _ _ outcome) (.refl _) (by simp [CC.E0,CC.Eapp])
  simpa only [CC.E0,CC.Eapp,List.nil_append] using
    star_trans (call_ready which e le m k ctx ctxOfs unshadowed context hoff hwidth).sound externalStep

noncomputable def resultTemps (which : Bool) (le : CC.TempEnv) (result : CC.Block)
    (resultOfs : CC.Integers.Ptrofs) : CC.TempEnv :=
  (((guardedTemps le).set (temp which) (.Vptr result resultOfs)).set
    Arm64Program.___a64_xdp_value (.Vptr result resultOfs)).set
    Arm64Program.___a64_memory_value (.Vptr result resultOfs)

/-- The original 64-bit path preserves the imported pointer value through
both casts, skips the numeric-width adapter, and copies the real memory value.
The returned supplied heap is retained, with no before/after purity premise. -/
theorem suffix (which : Bool) (e : CC.Env) (le : CC.TempEnv) (supplied : CC.Mem) (k : CC.Cont)
    (result : CC.Block) (resultOfs : CC.Integers.Ptrofs)
    (hwidth : le.get Arm64Program._width = some (.Vint 8)) :
    InternalRun ge 9
      (.Returnstate (.Vptr result resultOfs) (callContinuation which e le k) supplied)
      (.State reader .Sskip k e (resultTemps which le result resultOfs) supplied) := by
  cases which <;> apply internalRun_of_steps
  all_goals simp +decide [InternalPath,InternalState,steps,callContinuation,fieldCont,call,copy,temp,
    firstCall,secondCall,firstCopy,secondCopy,widthGuard,copyMemory,guardedTemps,resultTemps,
    CC.doStep,CC.setOpttemp,CC.doEvalExpr,hwidth,CC.PTree.gss,CC.PTree.gso,
    CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.semBinaryOperation,CC.Cop.semCmp,CC.Cop.classifyCmp,
    CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,CC.Cop.classifyBool,CC.Cop.boolVal,
    CC.Val.ofBool,CC.Val.Vtrue,CC.Val.Vfalse,CC.typeof,CC.typeconv,CC.removeAttributes,
    CC.tuchar,CC.tuint,CC.tint,CC.tlong,CC.tulong,CC.tptr,CC.tvoid,CC.tattr,CC.Archi.ptr64,
    CC.Integers.Int.repr,CC.Integers.MI.repr,CC.Integers.Int.cmpu,CC.Integers.MI.cmpu,
    CC.Integers.Int.eq,CC.Integers.MI.eq,CC.Integers.Int.unsigned,CC.Integers.MI.unsigned,
    CC.Integers.Int.zero,CC.Integers.MI.zero,CC.E0,CC.Eapp,List.nil_append]
  all_goals repeat' apply And.intro
  all_goals first | rfl | trivial

/-- Execute the actual guarded data/data_end 64-bit source read with the
SAME dynamic adapter outcome, trace, pointer provenance and supplied heap.
No equality with the earlier entry adapter results is asserted. -/
theorem execute (which : Bool) (e : CC.Env) (le : CC.TempEnv) (m supplied : CC.Mem) (k : CC.Cont)
    (ctx result : CC.Block) (ctxOfs resultOfs : CC.Integers.Ptrofs) (trace : CC.Trace)
    (unshadowed : e.get Arm64Program._kprog_c_context_pointer = none)
    (context : le.get Arm64Program.___a64_xdp_ctx = some (.Vptr ctx ctxOfs))
    (hoff : le.get Arm64Program.___a64_xdp_off = some (.Vlong (CC.Integers.Int64.repr (offset which))))
    (hwidth : le.get Arm64Program._width = some (.Vint 8))
    (outcome : CC.externalCall effect ge.genv_genv.toSenv
      [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (CC.Integers.Int.repr (inputOffset which))]
      m trace (.Vptr result resultOfs) supplied) :
    CC.Star (CC.Step2 ge)
      (.State reader Arm64CiliumCallerXDPContext.afterContext k e le m) trace
      (.State reader .Sskip k e (resultTemps which le result resultOfs) supplied) := by
  simpa only [CC.E0,CC.Eapp,List.append_nil] using
    star_trans (adapter which e le m supplied k ctx result ctxOfs resultOfs trace
      unshadowed context hoff hwidth outcome)
      (suffix which e le supplied k result resultOfs hwidth).sound

end KProgFormal.ClightRefinement.Arm64CiliumCallerXDPField
