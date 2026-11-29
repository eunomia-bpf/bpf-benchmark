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
      CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,CC.tuchar,CC.tuint,CC.E0,CC.Eapp]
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
    InternalRun ge 20 (.State procedure main (continuation k) e (widthEnv le) memory)
      (.State procedure writeCall (writeContinuation k) e (resultEnv le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp [main,tagLoop,mainBody,writeContinuation,resultEnv,steps,InternalPath,InternalState,
      CC.doStep,CC.doEvalExpr,CC.typeof,CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,
      CC.PTree.gss,CC.PTree.gso,CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,
      CC.tuchar,CC.tuint,CC.E0,CC.Eapp]

/-- The actual current symbol block, never an assumed native GOT-page address. -/
noncomputable def symbolBlock : CC.Block := by
  run_tac do
    let term ← Lean.Elab.Term.elabTerm (← `(CC.Genv.findSymbol ge.genv_genv ___config_tracing_ip_option_type)) none
    let actual ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
    unless actual.isAppOfArity ``Option.some 2 do throwError "actual ADRP global absent"
    Lean.Elab.Tactic.closeMainGoal `actual_adrp_symbol actual.getAppArgs[1]!
theorem symbol_lookup : CC.Genv.findSymbol ge.genv_genv ___config_tracing_ip_option_type = some symbolBlock := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []
private theorem unshadowed (m : CC.Mem) :
    (allocation m).1.get ___config_tracing_ip_option_type = none ∧
    (allocation m).1.get _kprog_arm64_program_write_pointer = none :=
  ⟨Arm64CiliumCallerMOVAllocation.unshadowed m _ (by decide +kernel),
    Arm64CiliumCallerMOVAllocation.unshadowed m _ (by decide +kernel)⟩
noncomputable def callContinuation {m : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall none procedure (allocation m).1 (resultEnv le) (writeContinuation k)

/-- Actual pointer writer receives X8, the current global pointer, and tag7. -/
theorem call_ready {m memory : CC.Mem} (entry : CC.Block)
    (binding : (allocation m).1.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 37 (.State procedure Arm64CiliumCallerMOVSTPPrefix.rest k (allocation m).1 le memory)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write_pointer)
        [.Vptr entry 0,.Vlong (8#64),.Vptr symbolBlock 0,.Vint (7#32)]
        (callContinuation (m := m) le k) memory) := by
  obtain ⟨b,symbol,function⟩ := Arm64CiliumCallerLinkedMOVProgram.writer_lookup
  have step : InternalRun ge 1
      (.State procedure writeCall (writeContinuation k) (allocation m).1 (resultEnv le) memory)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write_pointer)
        [.Vptr entry 0,.Vlong (8#64),.Vptr symbolBlock 0,.Vint (7#32)]
        (callContinuation (m := m) le k) memory) := by
    apply internalRun_of_steps
    all_goals
      simp [writeCall,steps,InternalPath,InternalState,CC.doStep,CC.doEvalExpr,CC.doEvalExprlist,
        CC.typeof,CC.Cop.classifyFun,CC.lvalOfVar,(unshadowed m).1,(unshadowed m).2,
        symbol_lookup,symbol,function,binding,CC.doDerefLoc,CC.accessMode,CC.Genv.findFunct,
        callContinuation,CC.typeOfFundef,CC.typeOfFunction,CC.typeOfParams,CC.Cop.semCast,
        CC.Cop.classifyCast,CC.Cop.castIntInt,CC.Cop.castIntLong,
        resultEnv,CC.PTree.gss,CC.PTree.gso,CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,
        CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero,
        Arm64Program.f_kprog_arm64_program_write_pointer,CC.tuchar,CC.tuint,CC.E0,CC.Eapp]
  exact (width le k).trans ((tags (allocation m).1 le memory k).trans step)

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVADRPSource
