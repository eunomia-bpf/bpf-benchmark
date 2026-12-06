import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondWriterReady
set_option Elab.async false
namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondWriterCall
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
private structure Parts where
  after : CC.Stmt
  choice : CC.Stmt
  width : CC.Stmt
  branch : CC.Stmt
  pointer : CC.Stmt
  call : CC.Stmt
  post : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual byte scalar call boundary changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteSecondTag.checkContinuation CC.Cont.Kstop)) none
    let copy ← peel original ``CC.Cont.Kseq 2
    let loop ← peel copy[1]! ``CC.Cont.Kloop1 3
    let next ← peel loop[2]! ``CC.Cont.Kseq 2
    let value ← peel next[0]! ``CC.Stmt.Ssequence 2
    let preserve ← peel value[1]! ``CC.Stmt.Ssequence 2
    let tag ← peel preserve[1]! ``CC.Stmt.Ssequence 2
    let body ← peel tag[1]! ``CC.Stmt.Ssequence 2
    let outer := #[body[1]!]
    let after ← peel outer[0]! ``CC.Stmt.Ssequence 2
    let before ← peel after[0]! ``CC.Stmt.Ssequence 2
    let choice ← peel before[0]! ``CC.Stmt.Sifthenelse 3
    let branch ← peel before[1]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_byte_scalar_call_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[outer[0]!,before[0]!,choice[2]!,before[1]!,branch[1]!,branch[2]!,after[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_byte_scalar_call_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def after : CC.Stmt := by run_tac cache (← `(parts.after))
private noncomputable def choice : CC.Stmt := by run_tac cache (← `(parts.choice))
private noncomputable def width : CC.Stmt := by run_tac cache (← `(parts.width))
private noncomputable def branch : CC.Stmt := by run_tac cache (← `(parts.branch))
private noncomputable def pointer : CC.Stmt := by run_tac cache (← `(parts.pointer))
noncomputable def call : CC.Stmt := by run_tac cache (← `(parts.call))
noncomputable def post : CC.Stmt := by run_tac cache (← `(parts.post))
noncomputable def tail (k : CC.Cont) : CC.Cont := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteSecondTag.checkContinuation $(Lean.mkIdent `k))) none
    let copy ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    let loop ← Lean.Meta.withTransparency .all (Lean.Meta.whnf copy.getAppArgs[1]!)
    let next ← Lean.Meta.withTransparency .all (Lean.Meta.whnf loop.getAppArgs[2]!)
    Lean.Elab.Tactic.closeMainGoal `actual_second_byte_outer_tail next.getAppArgs[1]!
noncomputable def startContinuation (k : CC.Cont) : CC.Cont := .Kseq after (tail k)
noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  (Arm64CiliumCallerConfigByteSecondWriterReady.resultEnv le).set _t'929 (.Vint (0#32))
noncomputable def continuation (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall none procedure e (resultEnv le) (.Kseq post (tail k))
private noncomputable def writerType : CC.Ty := .Tfunction
  [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tulong,CC.tuchar] CC.tvoid CC.cc_default
private noncomputable def entryExpr : CC.Expr := .Eaddrof
  (.Evar ___a64_entry (.Tstruct _kprog_arm64_entry CC.noattr)) (CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr))
theorem source (k : CC.Cont) :
    startContinuation k = .Kseq after (tail k) ∧
    after = .Ssequence (.Ssequence choice branch) post ∧
    choice = .Sifthenelse (.Etempvar ___a64_load_preserve__1 CC.tulong)
      (.Sset _t'929 (.Econst_int (CC.Integers.Int.repr 1) CC.tint)) width ∧
    width = .Sset _t'929 (.Ecast (.Ebinop .Oeq (.Etempvar ___a64_l_width__5 CC.tuchar)
      (.Econst_int (CC.Integers.Int.repr 8) CC.tuint) CC.tint) CC.tbool) ∧
    branch = .Sifthenelse (.Etempvar _t'929 CC.tint) pointer call ∧
    call = .Scall none (.Evar _kprog_arm64_program_write writerType)
      [entryExpr,.Econst_int (10#32) CC.tuint,.Etempvar ___a64_load_value__1 CC.tulong,
        .Etempvar ___a64_l_width__5 CC.tuchar] := ⟨rfl,rfl,rfl,rfl,rfl,rfl⟩
private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident) (ty : CC.Ty) :
  CC.doEvalExpr ge e le memory (.Etempvar id ty) = le.get id := rfl
private theorem bools (memory : CC.Mem) :
  CC.Cop.boolVal (.Vint (0#32)) CC.tint memory = some false ∧
  CC.Cop.boolVal (.Vlong (0#64)) CC.tulong memory = some false := ⟨rfl,rfl⟩
theorem frame (le : CC.TempEnv) :
    (resultEnv le).get ___a64_load_value__1 = le.get ___a64_load_value__1 ∧
    (resultEnv le).get ___a64_l_width__5 = le.get ___a64_l_width__5 ∧
    (resultEnv le).get ___a64_load_fault__1 = le.get ___a64_load_fault__1 := by
  refine ⟨?_,?_,?_⟩
  · rw [resultEnv,CC.PTree.gso _ _ _ _ (by decide +kernel)]
    exact (Arm64CiliumCallerConfigByteSecondWriterReady.frame le).1
  · rw [resultEnv,CC.PTree.gso _ _ _ _ (by decide +kernel)]
    exact (Arm64CiliumCallerConfigByteSecondWriterReady.frame le).2.1
  · rw [resultEnv,CC.PTree.gso _ _ _ _ (by decide +kernel)]
    exact (Arm64CiliumCallerConfigByteSecondWriterReady.frame le).2.2
theorem gate_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (liveWidth : le.get ___a64_l_width__5 = some (.Vint (1#32))) :
    InternalRun ge 7
      (.State procedure .Sskip (startContinuation k) e
        (Arm64CiliumCallerConfigByteSecondWriterReady.resultEnv le) memory)
      (.State procedure call (.Kseq post (tail k)) e (resultEnv le) memory) := by
  have widthRead := (Arm64CiliumCallerConfigByteSecondWriterReady.frame le).2.1.trans liveWidth
  have widthEval : CC.doEvalExpr ge e (Arm64CiliumCallerConfigByteSecondWriterReady.resultEnv le) memory
      (.Ecast (.Ebinop .Oeq (.Etempvar ___a64_l_width__5 CC.tuchar)
        (.Econst_int (CC.Integers.Int.repr 8) CC.tuint) CC.tint) CC.tbool) = some (.Vint (0#32)) := by
    simp only [CC.doEvalExpr,widthRead]; rfl
  have preserveRead : (Arm64CiliumCallerConfigByteSecondWriterReady.resultEnv le).get ___a64_load_preserve__1 =
      some (.Vlong (0#64)) := by
    change ((le.set ___kprog_a64_lt_op__1 (.Vlong (31#64))).set ___kprog_a64_lt_tag__1 (.Vlong (0#64)) |>.set
      ___kprog_a64_lt_width__1 (.Vlong (1#64)) |>.set ___kprog_a64_lt_preserve__1 (.Vlong (0#64)) |>.set
      _t'908 (.Vint (0#32)) |>.set ___kprog_a64_lt_preserve__1 (.Vlong (0#64)) |>.set
      ___a64_load_preserve__1 (.Vlong (0#64)) |>.set _t'928 (.Vint (0#32))).get ___a64_load_preserve__1 = _
    rw [CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gss]
  rw [(source k).1]
  run_tac do
    for _ in [:7] do
      let goal ← Lean.Elab.Tactic.getMainGoal
      let target ← Lean.Meta.whnf (← goal.getType)
      let state ← Lean.Meta.withTransparency .all (Lean.Meta.whnf target.getAppArgs[2]!)
      let statement ← Lean.Meta.withTransparency .all (Lean.Meta.whnf state.getAppArgs[1]!)
      let normalizedState := Lean.mkAppN state.getAppFn (state.getAppArgs.set! 1 statement)
      let normalizedType := Lean.mkAppN target.getAppFn (target.getAppArgs.set! 2 normalizedState)
      Lean.Elab.Tactic.liftMetaTactic fun current => do pure [← current.change normalizedType]
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic|
        simp only [CC.doStep,temp_value,CC.typeof,($(Lean.mkIdent `preserveRead)),
          ($(Lean.mkIdent `widthEval)),CC.PTree.gss,
          (bools $(Lean.mkIdent `memory)).1,(bools $(Lean.mkIdent `memory)).2,
          ite_true,ite_false,Bool.false_eq_true] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))
private theorem unshadowed {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) : e.get _kprog_arm64_program_write = none := by
  cases entered with
  | intro _ _ _ allocated _ =>
    simpa only [CC.emptyEnv,CC.PTree.gempty] using
      CC.allocVariables_env_other allocated Arm64CiliumCallerConfigByteWriterReady.absent
theorem execute {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) (entry : CC.Block)
    (binding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (byte : BitVec 8)
    (tag : le.get ___a64_load_tag__1 = some (.Vint (0#32)))
    (width : le.get ___a64_l_width__5 = some (.Vint (1#32)))
    (loaded : le.get ___a64_load_value__1 = some (.Vlong (byte.setWidth 64))) :
    InternalRun ge 44
      (.State procedure Arm64CiliumCallerConfigByteSecondTagPrefix.writer
        (startContinuation k) e le memory)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write)
        [.Vptr entry 0,.Vlong (10#64),.Vlong (byte.setWidth 64),.Vint (1#32)] (continuation e le k) memory) := by
  obtain ⟨b,symbol,found⟩ := Arm64CiliumCallerConfigByteSecondWriterReady.callee_lookup
  have fn : CC.doEvalExpr ge e (resultEnv le) memory (.Evar _kprog_arm64_program_write writerType) = some (.Vptr b 0) := by
    simp only [CC.doEvalExpr,CC.lvalOfVar,unshadowed entered,symbol]; rfl
  have arguments : CC.doEvalExprlist ge e (resultEnv le) memory
      [entryExpr,.Econst_int (10#32) CC.tuint,.Etempvar ___a64_load_value__1 CC.tulong,.Etempvar ___a64_l_width__5 CC.tuchar]
      [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tulong,CC.tuchar] =
      some [.Vptr entry 0,.Vlong (10#64),.Vlong (byte.setWidth 64),.Vint (1#32)] := by
    simp only [entryExpr,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,binding,
      (frame le).1,(frame le).2.1,loaded,width]
    rfl
  have ready : InternalRun ge 1 (.State procedure call (.Kseq post (tail k)) e (resultEnv le) memory)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write)
        [.Vptr entry 0,.Vlong (10#64),.Vlong (byte.setWidth 64),.Vint (1#32)] (continuation e le k) memory) := by
    apply InternalRun.step
    · trivial
    · rw [(source k).2.2.2.2.2]
      apply CC.Step.call
      · rfl
      · exact CC.doEvalExpr_sound _ _ _ _ _ _ fn
      · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ arguments
      · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
      · rfl
    · exact .refl _
  exact (Arm64CiliumCallerConfigByteSecondWriterReady.execute entered entry binding le memory _ byte tag width loaded).trans
    ((gate_run e le memory k width).trans ready)
end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondWriterCall
