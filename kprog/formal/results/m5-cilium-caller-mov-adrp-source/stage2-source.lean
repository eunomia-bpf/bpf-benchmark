import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPPair

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVADRPSource
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  widthCall : CC.Stmt
  setWidth : CC.Stmt
  main : CC.Stmt
  tagLoop : CC.Stmt
  writeCall : CC.Stmt
  rest : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual ADRP_GOT successor changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPPrefix.rest)) none
    let source ← peel original ``CC.Stmt.Ssequence 2
    let label ← peel source[0]! ``CC.Stmt.Slabel 2
    let loop ← peel label[1]! ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let width ← peel body[0]! ``CC.Stmt.Ssequence 2
    let main ← peel body[1]! ``CC.Stmt.Sloop 2
    let inner ← peel main[0]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_adrp_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[width[0]!,width[1]!,body[1]!,inner[0]!,inner[1]!,source[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_adrp_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def widthCall : CC.Stmt := by run_tac cache (← `(parts.widthCall))
private noncomputable def setWidth : CC.Stmt := by run_tac cache (← `(parts.setWidth))
noncomputable def main : CC.Stmt := by run_tac cache (← `(parts.main))
private noncomputable def tagLoop : CC.Stmt := by run_tac cache (← `(parts.tagLoop))
noncomputable def writeCall : CC.Stmt := by run_tac cache (← `(parts.writeCall))
noncomputable def rest : CC.Stmt := by run_tac cache (← `(parts.rest))
private noncomputable def body : CC.Stmt := .Ssequence (.Ssequence widthCall setWidth) main
private noncomputable def mainBody : CC.Stmt := .Ssequence tagLoop writeCall

/-- The original STP successor is label8, before the original MOV at labelc. -/
theorem source : Arm64CiliumCallerMOVSTPPrefix.rest =
    .Ssequence (.Slabel _arm64_l_8 (.Sloop body .Sbreak)) rest := rfl
noncomputable def continuation (k : CC.Cont) : CC.Cont := .Kloop1 body .Sbreak (.Kseq rest k)
noncomputable def writeContinuation (k : CC.Cont) : CC.Cont :=
  .Kloop1 mainBody .Sbreak (continuation k)
private noncomputable def widthCont {m : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'598) procedure (allocation m).1 le (.Kseq setWidth (.Kseq main (continuation k)))
noncomputable def widthEnv (le : CC.TempEnv) : CC.TempEnv :=
  (le.set _t'598 (.Vint (8#32))).set ___a64_l_width__2 (.Vint (8#32))
noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  (((widthEnv le).set ___kprog_a64_adrp_op (.Vint (38#32))).set ___kprog_a64_adrp_tag
    (.Vint (7#32))).set ___a64_adrp_tag (.Vint (7#32))

private theorem width_ready {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 6 (.State procedure Arm64CiliumCallerMOVSTPPrefix.rest k (allocation m).1 le memory)
      (.Callstate (.Internal f_arm64_width_effective) [.Vint (8#32)] (widthCont (m := m) le k) memory) := by
  obtain ⟨block,symbol,function⟩ := Arm64CiliumCallerMOVWidthPrefix.callee_lookup
  apply internalRun_of_steps
  all_goals
    simp [source,body,widthCall,steps,InternalPath,InternalState,CC.doStep,
      CC.doEvalExpr,CC.doEvalExprlist,CC.typeof,CC.Cop.classifyFun,CC.lvalOfVar,
      Arm64CiliumCallerMOVWidthPrefix.unshadowed m,symbol,function,CC.doDerefLoc,CC.accessMode,
      CC.Genv.findFunct,widthCont,continuation,CC.typeOfFundef,CC.typeOfFunction,CC.typeOfParams,
      CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,f_arm64_width_effective,
      CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero,
      CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,CC.tuchar,CC.tuint,CC.E0,CC.Eapp] <;> rfl
private theorem width_leave {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 4 (.Returnstate (.Vint (8#32)) (widthCont (m := m) le k) memory)
      (.State procedure main (continuation k) (allocation m).1 (widthEnv le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp [steps,InternalPath,InternalState,CC.doStep,widthCont,CC.callCont,CC.setOpttemp,
      setWidth,widthEnv,CC.doEvalExpr,CC.typeof,CC.PTree.gss,CC.Cop.semCast,
      CC.Cop.classifyCast,CC.Cop.castIntInt,CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,
      CC.tuchar,CC.tuint,CC.E0,CC.Eapp]
/-- Original width helper executes in the same current heap and linked world. -/
theorem width {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 16 (.State procedure Arm64CiliumCallerMOVSTPPrefix.rest k (allocation m).1 le memory)
      (.State procedure main (continuation k) (allocation m).1 (widthEnv le) memory) := by
  have run := (width_ready (m := m) (memory := memory) le k).trans
    ((Arm64CiliumCallerWidthPrefix.helper_in ge memory (widthCont (m := m) le k)).trans
      (width_leave (m := m) (memory := memory) le k))
  simpa only [CC.callCont] using run

/-- Actual opcode38 switch selects tag7, retaining the complete original switch. -/
theorem tags (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 22 (.State procedure main (continuation k) e (widthEnv le) memory)
      (.State procedure writeCall (writeContinuation k) e (resultEnv le) memory) := by
  run_tac do
    let reduce ← `(tactic|
      simp +decide only [main,tagLoop,mainBody,writeContinuation,resultEnv,widthEnv,
        CC.doStep,CC.doEvalExpr,CC.typeof,CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,
        CC.PTree.gss,CC.PTree.gso,CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,
        CC.tuchar,CC.tuint,CC.tint,CC.Integers.Int.repr,CC.Integers.MI.repr,
        CC.Cop.semSwitchArg,CC.selectSwitch,CC.selectSwitchCase,CC.seqOfLabeledStatement,
        CC.E0,CC.Eapp] <;> rfl)
    for _ in [:22] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic reduce
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

/-- The actual current symbol block, never an assumed native GOT-page address. -/
private theorem symbol_found :
    (CC.Genv.findSymbol ge.genv_genv ___config_tracing_ip_option_type).isSome = true := by
  decide +kernel
noncomputable def symbolBlock : CC.Block :=
  (CC.Genv.findSymbol ge.genv_genv ___config_tracing_ip_option_type).get symbol_found
theorem symbol_lookup : CC.Genv.findSymbol ge.genv_genv ___config_tracing_ip_option_type = some symbolBlock :=
  (Option.some_get symbol_found).symm
private theorem unshadowed (m : CC.Mem) :
    (allocation m).1.get ___config_tracing_ip_option_type = none ∧
    (allocation m).1.get _kprog_arm64_program_write_pointer = none :=
  ⟨Arm64CiliumCallerMOVAllocation.unshadowed m _ (by decide +kernel),
    Arm64CiliumCallerMOVAllocation.unshadowed m _ (by decide +kernel)⟩
noncomputable def callContinuation {m : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall none procedure (allocation m).1 (resultEnv le) (writeContinuation k)

private noncomputable def functionType : CC.Ty := .Tfunction
  [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tptr CC.tvoid,CC.tuchar]
  CC.tvoid CC.cc_default
private noncomputable def arguments : List CC.Expr :=
  [.Eaddrof (.Evar ___a64_entry (.Tstruct _kprog_arm64_entry CC.noattr))
      (CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr)),
    .Econst_int (CC.Integers.Int.repr 8) CC.tuint,
    .Ecast (.Ecast (.Ecast (.Ecast (.Evar ___config_tracing_ip_option_type (CC.tarray CC.tuchar 0))
      CC.tlong) CC.tulong) CC.tlong) (CC.tptr CC.tvoid),
    .Etempvar ___a64_adrp_tag CC.tuchar]
private theorem call_form : writeCall =
    .Scall none (.Evar _kprog_arm64_program_write_pointer functionType) arguments := rfl

/-- Actual pointer writer receives X8, the current global pointer, and tag7. -/
theorem call_ready {m memory : CC.Mem} (entry : CC.Block)
    (binding : (allocation m).1.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 39 (.State procedure Arm64CiliumCallerMOVSTPPrefix.rest k (allocation m).1 le memory)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write_pointer)
        [.Vptr entry 0,.Vlong (8#64),.Vptr symbolBlock 0,.Vint (7#32)]
        (callContinuation (m := m) le k) memory) := by
  obtain ⟨b,symbol,function⟩ := Arm64CiliumCallerLinkedMOVProgram.writer_lookup
  have fn : CC.doEvalExpr ge (allocation m).1 (resultEnv le) memory
      (.Evar _kprog_arm64_program_write_pointer functionType) = some (.Vptr b 0) := by
    simp only [CC.doEvalExpr,CC.lvalOfVar,(unshadowed m).2,symbol]
    rfl
  have args : CC.doEvalExprlist ge (allocation m).1 (resultEnv le) memory arguments
      [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tptr CC.tvoid,CC.tuchar] =
      some [.Vptr entry 0,.Vlong (8#64),.Vptr symbolBlock 0,.Vint (7#32)] := by
    simp only [arguments,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,
      binding,(unshadowed m).1,symbol_lookup,resultEnv,CC.PTree.gss]
    rfl
  have callable : CC.Genv.findFunct ge.genv_genv (.Vptr b 0) =
      some (.Internal Arm64Program.f_kprog_arm64_program_write_pointer) := by
    simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,
      CC.Integers.MI.eq,CC.Integers.MI.zero] using function
  have step : CC.Step2 ge
      (.State procedure writeCall (writeContinuation k) (allocation m).1 (resultEnv le) memory) CC.E0
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write_pointer)
        [.Vptr entry 0,.Vlong (8#64),.Vptr symbolBlock 0,.Vint (7#32)]
        (callContinuation (m := m) le k) memory) := by
    rw [call_form]
    apply CC.Step.call
    · rfl
    · exact CC.doEvalExpr_sound _ _ _ _ _ _ fn
    · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ args
    · exact callable
    · rfl
  exact (width le k).trans ((tags (allocation m).1 le memory k).trans
    (.step trivial step (.refl _)))

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVADRPSource
