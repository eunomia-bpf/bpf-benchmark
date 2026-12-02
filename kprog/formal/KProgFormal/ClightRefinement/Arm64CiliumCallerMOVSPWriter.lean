import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVAllocation
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedSPReturn

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSPWriter
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerEntryScalars (Locals)
open Arm64CiliumCallerSPWriteMemory (Store)
open Arm64CiliumCallerSPWriterCall
  (types calleeExpr arguments call_source)

theorem callee_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv _kprog_arm64_program_write_pointer = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal Arm64Program.f_kprog_arm64_program_write_pointer) :=
  Arm64CiliumCallerLinkedMOVProgram.writer_lookup

theorem unshadowed (m : CC.Mem) :
    (allocation m).1.get _kprog_arm64_program_write_pointer = none :=
  Arm64CiliumCallerMOVAllocation.unshadowed m _kprog_arm64_program_write_pointer
    (by
      rw [Arm64CiliumCallerLink.variable_names_source]
      decide +kernel : _kprog_arm64_program_write_pointer ∉ CC.varNames procedure.fn_vars)

private theorem callee_value_at (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (b : CC.Block)
    (free : e.get _kprog_arm64_program_write_pointer = none)
    (symbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_write_pointer = some b) :
    CC.doEvalExpr world e le memory calleeExpr = some (.Vptr b 0) := by
  simp only [calleeExpr,CC.doEvalExpr,CC.lvalOfVar,free,symbol]
  rfl
private theorem callee_value {m : CC.Mem} (le : CC.TempEnv) (memory : CC.Mem) (b : CC.Block)
    (symbol : CC.Genv.findSymbol ge.genv_genv _kprog_arm64_program_write_pointer = some b) :
    CC.doEvalExpr ge (allocation m).1 le memory calleeExpr = some (.Vptr b 0) :=
  callee_value_at ge (allocation m).1 le memory b (unshadowed m) symbol

private theorem function_class :
    CC.Cop.classifyFun (CC.typeof calleeExpr) = .f types CC.tvoid CC.cc_default := rfl
private theorem callee_type :
    CC.typeOfFundef (.Internal Arm64Program.f_kprog_arm64_program_write_pointer) =
      .Tfunction types CC.tvoid CC.cc_default := rfl

/-- Resolve the original call in the current linked world with actual arguments. -/
theorem call_ready {m : CC.Mem} (header : Header m) (le : CC.TempEnv)
    (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 1
      (.State procedure Arm64CiliumCallerSPPreindex.call k (allocation m).1
        (Arm64CiliumCallerSPPreindex.resultEnv le) memory)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write_pointer) (arguments header.block)
        (.Kcall none procedure (allocation m).1 (Arm64CiliumCallerSPPreindex.resultEnv le) k) memory) := by
  obtain ⟨block,symbol,function⟩ := callee_lookup
  have callable : CC.Genv.findFunct ge.genv_genv (.Vptr block 0) =
      some (.Internal Arm64Program.f_kprog_arm64_program_write_pointer) := by
    simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,
      CC.Integers.MI.eq,CC.Integers.MI.zero] using function
  have target := callee_value (m := m) (Arm64CiliumCallerSPPreindex.resultEnv le) memory block symbol
  have actuals := Arm64CiliumCallerLinkedSPCall.arguments_value ge header le memory
  refine .step trivial ?_ (.refl _)
  rw [call_source]
  apply CC.Step.call (tyargs := types) (tyres := CC.tvoid)
    (cconv := CC.cc_default) (vf := .Vptr block 0)
  · exact function_class
  · exact CC.doEvalExpr_sound _ _ _ _ _ _ target
  · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ actuals
  · exact callable
  · exact callee_type

/-- Check actual field offsets and composite data in the CURRENT linked layouts. -/
theorem layout : Arm64PointerWrite.GprLayout ge := by
  constructor
  all_goals
    run_tac do
      let goal ← Lean.Elab.Tactic.getMainGoal
      let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
      goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
      Lean.Elab.Tactic.replaceMainGoal []

/-- Reuse only the world-independent Store data, deriving the actual store and frames. -/
theorem write {m before : CC.Mem} (header : Header m) (sources : Sources m) (scalars : Locals m)
    (writable : CC.Mem.validAccess before .Mint64 (scalars.block 0) 0 .Writable = true)
    (pointers : Arm64CiliumCallerHeaderSequence.Initialized header sources before 12) :
    Nonempty (Store (before := before) header sources scalars) := by
  obtain ⟨after,stored⟩ : ∃ after,CC.Mem.store .Mint64 before (scalars.block 0) 0
      (.Vlong Arm64CiliumCallerSPPreindex.delta) = some after := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  have different : header.block ≠ scalars.block 0 :=
    (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _ header.binding (scalars.binding 0)
      (by decide +kernel : ___a64_entry ≠ Arm64CiliumCallerEntryScalars.name 0)
  have fresh := ((Arm64CiliumCallerMOVAllocation.storage m).1 _ _ (scalars.binding 0)).1
  refine ⟨⟨after,stored,CC.Mem.load_store_same stored,?_,
    (fun b ne c o => CC.Mem.load_store_other stored c b o (.inl ne)),
    FrameBelow.store fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩⟩
  intro i below
  exact (CC.Mem.load_store_other stored .Mint64 header.block _ (.inl different)).trans (pointers i below)

/-- The genuinely world-polymorphic writer proof executes with current layouts and SAME store. -/
theorem execute {m before : CC.Mem} (header : Header m) (sources : Sources m) (scalars : Locals m)
    (writable : CC.Mem.validAccess before .Mint64 (scalars.block 0) 0 .Writable = true)
    (pointers : Arm64CiliumCallerHeaderSequence.Initialized header sources before 12)
    (oldSP : CC.Mem.load .Mint64 before (scalars.block 0) 0 = some (.Vlong (0#64)))
    (k : CC.Cont) (valid : CC.isCallCont k = true) :
    ∃ result : Store (before := before) header sources scalars,
      InternalRun ge 42
        (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write_pointer)
          (arguments header.block) k before)
        (.Returnstate .Vundef k result.after) ∧
      Arm64EntryMemory.borrowed result.after.nextblock .Mint64 result.after (.Vptr header.block 0)
        Arm64Program._sp = some (.Vlong Arm64CiliumCallerSPPreindex.delta) := by
  obtain ⟨result⟩ := write header sources scalars writable pointers
  have pointerBefore := Arm64CiliumCallerSPWriteMemory.header_pointer header sources scalars pointers
  have pointerAfter := Arm64CiliumCallerSPWriteMemory.header_pointer header sources scalars result.pointers
  have run := Arm64PointerWrite.execute_sp_store_layout ge layout k valid before result.after
    header.block (scalars.block 0) pointerBefore pointerAfter oldSP result.stored
  refine ⟨result,?_,Arm64CiliumCallerSPWriteMemory.borrowed_after header sources scalars result⟩
  simpa only [Arm64PointerWrite.procedure,Arm64CiliumCallerSPWriterCall.arguments,
    Arm64CiliumCallerSPPreindex.delta] using run

/-- Actual call/body/return on the same current caller, with only selected local permission. -/
theorem resume {m before : CC.Mem} (header : Header m) (sources : Sources m) (scalars : Locals m)
    (writable : CC.Mem.validAccess before .Mint64 (scalars.block 0) 0 .Writable = true)
    (pointers : Arm64CiliumCallerHeaderSequence.Initialized header sources before 12)
    (oldSP : CC.Mem.load .Mint64 before (scalars.block 0) 0 = some (.Vlong (0#64)))
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ result : Store (before := before) header sources scalars,
      InternalRun ge 44
        (.State procedure Arm64CiliumCallerSPPreindex.call k (allocation m).1
          (Arm64CiliumCallerSPPreindex.resultEnv le) before)
        (.State procedure .Sskip k (allocation m).1
          (Arm64CiliumCallerSPPreindex.resultEnv le) result.after) ∧
      Arm64EntryMemory.borrowed result.after.nextblock .Mint64 result.after (.Vptr header.block 0)
        Arm64Program._sp = some (.Vlong Arm64CiliumCallerSPPreindex.delta) := by
  let cont := CC.Cont.Kcall none procedure (allocation m).1
    (Arm64CiliumCallerSPPreindex.resultEnv le) k
  obtain ⟨result,run,read⟩ := execute header sources scalars writable pointers oldSP cont rfl
  have returned : InternalRun ge 1 (.Returnstate .Vundef cont result.after)
      (.State procedure .Sskip k (allocation m).1
        (Arm64CiliumCallerSPPreindex.resultEnv le) result.after) :=
    .step trivial (.returnstate _ _ _ _ _ _ _) (.refl _)
  exact ⟨result,(call_ready header le before k).trans (run.trans returned),read⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSPWriter
