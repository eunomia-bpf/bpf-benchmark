import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZEntry

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZRead
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerConfigByteWrite (Stores)

private theorem resolved :
    (CC.Genv.findSymbol ge.genv_genv _kprog_arm64_program_read).bind
      (CC.Genv.findFunctPtr ge.genv_genv) = some (.Internal Arm64Program.f_kprog_arm64_program_read) := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []
theorem callee_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv _kprog_arm64_program_read = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal Arm64Program.f_kprog_arm64_program_read) :=
  Option.bind_eq_some_iff.mp resolved
private theorem absent : _kprog_arm64_program_read ∉ CC.varNames procedure.fn_vars := by decide +kernel
private theorem unshadowed {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) : e.get _kprog_arm64_program_read = none := by
  cases entered with
  | intro _ _ _ allocated _ =>
    simpa only [CC.emptyEnv,CC.PTree.gempty] using CC.allocVariables_env_other allocated absent
private noncomputable def readerType : CC.Ty := .Tfunction
  [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong] CC.tulong CC.cc_default
private noncomputable def entryExpr : CC.Expr := .Eaddrof
  (.Evar ___a64_entry (.Tstruct _kprog_arm64_entry CC.noattr)) (CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr))
private theorem call_source : Arm64CiliumCallerConfigByteCBZEntry.readCall =
    .Scall (some _t'741) (.Evar _kprog_arm64_program_read readerType) [entryExpr,.Econst_int (9#32) CC.tuint] := rfl
private theorem set_source : Arm64CiliumCallerConfigByteCBZEntry.setRead =
    .Sset ___a64_l_value__1 (.Ecast (.Ecast (.Etempvar _t'741 CC.tulong) CC.tuint) CC.tulong) := rfl
noncomputable def continuation (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'741) procedure e le (Arm64CiliumCallerConfigByteCBZEntry.continuation k)
noncomputable def resultEnv (le : CC.TempEnv) (byte : BitVec 8) : CC.TempEnv :=
  (le.set _t'741 (.Vlong (byte.setWidth 64))).set ___a64_l_value__1 (.Vlong (byte.setWidth 64))

private theorem ready {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) (entry : CC.Block)
    (binding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 1
      (.State procedure Arm64CiliumCallerConfigByteCBZEntry.readCall (Arm64CiliumCallerConfigByteCBZEntry.continuation k) e le memory)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_read)
        [.Vptr entry 0,.Vlong (9#64)] (continuation e le k) memory) := by
  obtain ⟨b,symbol,found⟩ := callee_lookup
  have fn : CC.doEvalExpr ge e le memory (.Evar _kprog_arm64_program_read readerType) = some (.Vptr b 0) := by
    simp only [CC.doEvalExpr,CC.lvalOfVar,unshadowed entered,symbol]; rfl
  have arguments : CC.doEvalExprlist ge e le memory [entryExpr,.Econst_int (9#32) CC.tuint]
      [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong] = some [.Vptr entry 0,.Vlong (9#64)] := by
    simp only [entryExpr,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,binding]; rfl
  apply InternalRun.step
  · trivial
  · rw [call_source]
    apply CC.Step.call
    · rfl
    · exact CC.doEvalExpr_sound _ _ _ _ _ _ fn
    · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ arguments
    · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
    · rfl
  · exact .refl _

/-- The scalar tag0 observation is read from the SAME actual W9 stores. The
imported original scalar reader executes all73 steps on the CURRENT world. -/
theorem helper {m before : CC.Mem} {wordCells : Cells false m} {tagCells : Cells true m} {byte : BitVec 8}
    (effect : Stores before wordCells tagCells byte) (entry : Header m) (sources : Sources m)
    (words : Table false m) (tags : Table true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0))
    (k : CC.Cont) :
    InternalRun ge 73
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_read) [.Vptr entry.block 0,.Vlong (9#64)] k effect.after)
      (.Returnstate (.Vlong (byte.setWidth 64)) (CC.callCont k) effect.after) :=
  Arm64RegisterReads.gpr_read_nonrelative_bound ge Arm64CiliumCallerMOVReaders.layout (fun _ => none)
    effect.after.nextblock entry.block 0 (9 : Fin 31) effect.after k (.Vlong (byte.setWidth 64))
    (byte.setWidth 64) (0#8)
    (Arm64CiliumCallerConfigByteFrames.gpr9 effect entry sources words tags headerReads wordSlots tagSlots)
    rfl (by decide +kernel) (by decide +kernel)

private theorem cast_sem : ∀ byte : BitVec 8,
    (CC.Cop.semCast (.Vlong (byte.setWidth 64)) CC.tulong CC.tuint CC.Mem.empty).bind
      (fun v => CC.Cop.semCast v CC.tuint CC.tulong CC.Mem.empty) = some (.Vlong (byte.setWidth 64)) := by decide +kernel
private theorem cast_value (byte : BitVec 8) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get _t'741 = some (.Vlong (byte.setWidth 64))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Ecast (.Etempvar _t'741 CC.tulong) CC.tuint) CC.tulong) =
      some (.Vlong (byte.setWidth 64)) := by
  simp only [CC.doEvalExpr,read]
  exact cast_sem byte
private theorem leave (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (byte : BitVec 8) :
    InternalRun ge 4 (.Returnstate (.Vlong (byte.setWidth 64)) (continuation e le k) memory)
      (.State procedure Arm64CiliumCallerConfigByteCBZEntry.branch
        (.Kloop1 Arm64CiliumCallerConfigByteCBZEntry.body .Sbreak (Arm64CiliumCallerConfigByteCBZEntry.landing (CC.callCont k)))
        e (resultEnv le byte) memory) := by
  run_tac do
    for _ in [:4] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic|
        simp only [CC.doStep,continuation,Arm64CiliumCallerConfigByteCBZEntry.continuation,CC.callCont,CC.setOpttemp,
          set_source,cast_value $(Lean.mkIdent `byte) $(Lean.mkIdent `e),CC.PTree.gss] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

/-- Actual original W9 call, SAME stored byte/tag0, imported73-step scalar reader,
real return and original uint32/uint64 casts reach the actual branch-test body. -/
theorem execute {m before : CC.Mem} {wordCells : Cells false m} {tagCells : Cells true m} {byte : BitVec 8}
    {args : List CC.Val} {initial heap : CC.Mem} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial (allocation m).1 temps heap)
    (effect : Stores before wordCells tagCells byte) (entry : Header m) (sources : Sources m)
    (words : Table false m) (tags : Table true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 78
      (.State procedure Arm64CiliumCallerConfigByteCBZEntry.readCall (Arm64CiliumCallerConfigByteCBZEntry.continuation k)
        (allocation m).1 le effect.after)
      (.State procedure Arm64CiliumCallerConfigByteCBZEntry.branch
        (.Kloop1 Arm64CiliumCallerConfigByteCBZEntry.body .Sbreak (Arm64CiliumCallerConfigByteCBZEntry.landing (CC.callCont k)))
        (allocation m).1 (resultEnv le byte) effect.after) := by
  have call := ready entered entry.block entry.binding le effect.after k
  have read := helper effect entry sources words tags headerReads wordSlots tagSlots (continuation (allocation m).1 le k)
  simpa only [CC.callCont] using call.trans (read.trans (leave (allocation m).1 le effect.after k byte))

theorem value (le : CC.TempEnv) (byte : BitVec 8) :
    (resultEnv le byte).get ___a64_l_value__1 = some (.Vlong (byte.setWidth 64)) := CC.PTree.gss _ _ _

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZRead
