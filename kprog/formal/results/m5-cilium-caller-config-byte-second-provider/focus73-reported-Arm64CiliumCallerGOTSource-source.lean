import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVPendingCaller
import KProgFormal.ClightRefinement.Arm64RegisterReads

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerGOTSource
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerMOVADRPPending (Pending)
open Arm64CiliumCallerMOVADRPSource (symbolBlock)

private structure Parts where
  readCall : CC.Stmt
  writeCall : CC.Stmt
  rest : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual GOT label10 changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVPendingCaller.rest)) none
    let source ← peel original ``CC.Stmt.Ssequence 2
    let label ← peel source[0]! ``CC.Stmt.Slabel 2
    let body ← peel label[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_got_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[body[0]!,body[1]!,source[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_got_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def readCall : CC.Stmt := by run_tac cache (← `(parts.readCall))
noncomputable def writeCall : CC.Stmt := by run_tac cache (← `(parts.writeCall))
noncomputable def rest : CC.Stmt := by run_tac cache (← `(parts.rest))
theorem source : Arm64CiliumCallerMOVPendingCaller.rest =
    .Ssequence (.Slabel _arm64_l_10 (.Ssequence readCall writeCall)) rest := rfl
noncomputable def readContinuation (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'604) procedure e le (.Kseq writeCall (.Kseq rest k))
noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv := le.set _t'604 (.Vptr symbolBlock 0)
noncomputable def writeContinuation (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall none procedure e (resultEnv le) (.Kseq rest k)

private theorem pointer_absent : _kprog_arm64_program_pointer ∉ CC.varNames procedure.fn_vars := by decide +kernel
private theorem writer_absent : _kprog_arm64_program_write_pointer ∉ CC.varNames procedure.fn_vars := by decide +kernel
private theorem unshadowed {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    (id : CC.Ident) (outside : id ∉ CC.varNames procedure.fn_vars) : e.get id = none := by
  cases entered with
  | intro _ _ _ allocated _ =>
    simpa only [CC.emptyEnv,CC.PTree.gempty] using CC.allocVariables_env_other allocated outside

private noncomputable def pointerType : CC.Ty := .Tfunction
  [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong] (CC.tptr CC.tvoid) CC.cc_default
private noncomputable def writerType : CC.Ty := .Tfunction
  [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tptr CC.tvoid,CC.tuchar] CC.tvoid CC.cc_default
private noncomputable def entryExpr : CC.Expr := .Eaddrof
  (.Evar ___a64_entry (.Tstruct _kprog_arm64_entry CC.noattr)) (CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr))
private theorem read_form : readCall = .Scall (some _t'604)
    (.Evar _kprog_arm64_program_pointer pointerType) [entryExpr,.Econst_int (8#32) CC.tuint] := rfl
private theorem write_form : writeCall = .Scall none
    (.Evar _kprog_arm64_program_write_pointer writerType)
    [entryExpr,.Econst_int (8#32) CC.tuint,.Etempvar _t'604 (CC.tptr CC.tvoid),.Econst_int (6#32) CC.tuint] := rfl

/-- Enter the real pointer reader from the original label10, on the same heap. -/
theorem read_ready {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) (entry : CC.Block)
    (binding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 4 (.State procedure Arm64CiliumCallerMOVPendingCaller.rest k e le memory)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_pointer)
        [.Vptr entry 0,.Vlong (8#64)] (readContinuation e le k) memory) := by
  obtain ⟨b,symbol,found⟩ := Arm64CiliumCallerLinkedMOVProgram.pointer_lookup
  have fn : CC.doEvalExpr ge e le memory (.Evar _kprog_arm64_program_pointer pointerType) = some (.Vptr b 0) := by
    simp only [CC.doEvalExpr,CC.lvalOfVar,unshadowed entered _ pointer_absent,symbol]
    rfl
  have args : CC.doEvalExprlist ge e le memory [entryExpr,.Econst_int (8#32) CC.tuint]
      [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong] = some [.Vptr entry 0,.Vlong (8#64)] := by
    simp only [entryExpr,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,binding]
    rfl
  have step : CC.Step2 ge (.State procedure readCall (.Kseq writeCall (.Kseq rest k)) e le memory) CC.E0
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_pointer)
        [.Vptr entry 0,.Vlong (8#64)] (readContinuation e le k) memory) := by
    rw [read_form]
    apply CC.Step.call
    · rfl
    · exact CC.doEvalExpr_sound _ _ _ _ _ _ fn
    · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ args
    · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
    · rfl
  rw [source]
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.step trivial step (.refl _))))

/-- The actual pending X8 observation derives the real current helper return. -/
theorem pointer {labels addresses origins memory entry s configAddress gotPage}
    (h : Pending labels addresses origins memory (.Vptr entry 0) s configAddress gotPage) (k : CC.Cont) :
    InternalRun ge 28
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_pointer) [.Vptr entry 0,.Vlong (8#64)] k memory)
      (.Returnstate (.Vptr symbolBlock 0) (CC.callCont k) memory) := by
  have observed : Arm64EntryMemory.gpr memory.nextblock memory (.Vptr entry 0) (8 : Fin 31).val =
      some (.Vptr symbolBlock 0,.Vint ((7#8).setWidth 32)) := h.source8
  exact (Arm64RegisterReads.gpr_calls_bound ge Arm64CiliumCallerMOVReaders.layout (by decide +kernel)
    addresses memory.nextblock entry 0 8 memory k (.Vptr symbolBlock 0) configAddress (7#8)
    observed (Arm64CiliumCallerMOVADRPPending.source_value h)).2.2

private theorem read_return (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 2 (.Returnstate (.Vptr symbolBlock 0) (readContinuation e le k) memory)
      (.State procedure writeCall (.Kseq rest k) e (resultEnv le) memory) := by
  apply internalRun_of_steps
  all_goals simp only [steps,InternalPath,InternalState,CC.doStep,readContinuation,CC.setOpttemp,resultEnv,CC.E0,CC.Eapp,List.nil_append] <;> trivial

/-- The real writer receives the same pointer with the original MAP_VALUE tag6. -/
theorem writer_ready {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) (entry : CC.Block)
    (binding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 1 (.State procedure writeCall (.Kseq rest k) e (resultEnv le) memory)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write_pointer)
        [.Vptr entry 0,.Vlong (8#64),.Vptr symbolBlock 0,.Vint (6#32)] (writeContinuation e le k) memory) := by
  obtain ⟨b,symbol,found⟩ := Arm64CiliumCallerLinkedMOVProgram.writer_lookup
  have fn : CC.doEvalExpr ge e (resultEnv le) memory
      (.Evar _kprog_arm64_program_write_pointer writerType) = some (.Vptr b 0) := by
    simp only [CC.doEvalExpr,CC.lvalOfVar,unshadowed entered _ writer_absent,symbol]
    rfl
  have args : CC.doEvalExprlist ge e (resultEnv le) memory
      [entryExpr,.Econst_int (8#32) CC.tuint,.Etempvar _t'604 (CC.tptr CC.tvoid),.Econst_int (6#32) CC.tuint]
      [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tptr CC.tvoid,CC.tuchar] =
      some [.Vptr entry 0,.Vlong (8#64),.Vptr symbolBlock 0,.Vint (6#32)] := by
    simp only [entryExpr,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,binding,resultEnv,CC.PTree.gss]
    rfl
  apply InternalRun.step
  · trivial
  · rw [write_form]
    apply CC.Step.call
    · rfl
    · exact CC.doEvalExpr_sound _ _ _ _ _ _ fn
    · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ args
    · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
    · rfl
  · exact .refl _

/-- Original label10 pointer call and current borrowed return derive writer entry. -/
theorem execute {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) (entry : CC.Block)
    (binding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    {labels addresses origins memory s configAddress gotPage}
    (h : Pending labels addresses origins memory (.Vptr entry 0) s configAddress gotPage)
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 35 (.State procedure Arm64CiliumCallerMOVPendingCaller.rest k e le memory)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write_pointer)
        [.Vptr entry 0,.Vlong (8#64),.Vptr symbolBlock 0,.Vint (6#32)] (writeContinuation e le k) memory) := by
  have helper := pointer h (readContinuation e le k)
  simpa only [CC.callCont] using (read_ready entered entry binding le memory k).trans
    (helper.trans ((read_return e le memory k).trans (writer_ready entered entry binding le memory k)))

end KProgFormal.ClightRefinement.Arm64CiliumCallerGOTSource
