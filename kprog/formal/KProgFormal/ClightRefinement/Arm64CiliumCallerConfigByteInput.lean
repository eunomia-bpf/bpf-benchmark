import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteFault

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteInput
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

noncomputable def resultEnv (le : CC.TempEnv) (cell word target : CC.Block) : CC.TempEnv :=
  (Arm64CiliumCallerConfigByteFault.resultEnv le cell word target).set ___a64_fault_result__1 (CC.Val.Vint 0)

private theorem pointer_not_null (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (target : CC.Block)
    (read : le.get ___a64_fault_pointer__1 = some (CC.Val.Vptr target 0))
    (valid : CC.Val.weakValidPtr (CC.Mem.validPointer memory) target 0 = true) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .Oeq (.Etempvar ___a64_fault_pointer__1 (CC.tptr CC.tvoid))
        (.Ecast (.Econst_int (CC.Integers.Int.repr 0) CC.tint) (CC.tptr CC.tvoid)) CC.tint) =
      some (CC.Val.Vint 0) := by
  simp only [CC.doEvalExpr,read]
  change (if CC.Val.weakValidPtr (CC.Mem.validPointer memory) target 0 then
    some false else none).map CC.Val.ofBool = _
  rw [valid]
  rfl

/-- The resolved register pointer sets the actual null-comparison flag on the same memory. -/
theorem leave (e : CC.Env) (le : CC.TempEnv) (cell word target : CC.Block) (k : CC.Cont)
    (memory : CC.Mem)
    (valid : CC.Val.weakValidPtr (CC.Mem.validPointer memory) target 0 = true) :
    InternalRun ge 1
      (.State procedure Arm64CiliumCallerConfigByteFault.setFault
        (Arm64CiliumCallerConfigByteFault.continuation k) e
        (Arm64CiliumCallerConfigByteFault.resultEnv le cell word target) memory)
      (.State procedure .Sskip (Arm64CiliumCallerConfigBytePrefix.checkContinuation k) e
        (resultEnv le cell word target) memory) := by
  refine InternalRun.step trivial ?_ (.refl _)
  apply CC.doStep_sound
  have observed := pointer_not_null e (Arm64CiliumCallerConfigByteFault.resultEnv le cell word target)
    memory target (CC.PTree.gss _ _ _) valid
  simp only [Arm64CiliumCallerConfigByteFault.setFault,CC.doStep,observed]
  rfl

/-- Compose the actual tag6 pointer resolution and fault-flag assignment. -/
private theorem double_not (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (answer : BitVec 64)
    (read : le.get _t'625 = some (CC.Val.Vlong answer)) :
    CC.doEvalExpr ge e le m
      (.Eunop .Onotbool (.Eunop .Onotbool (.Etempvar _t'625 CC.tulong) CC.tint) CC.tint) =
      some (CC.Val.Vint (if answer = (0#64) then 0 else 1)) := by
  by_cases zero : answer = (0#64)
  all_goals simp [CC.doEvalExpr,read,CC.typeof,CC.typeconv,CC.removeAttributes,CC.tattr,CC.tulong,CC.tint,
    CC.Cop.semUnaryOperation,CC.Cop.semNotbool,CC.Cop.boolVal,CC.Cop.classifyBool,
    CC.Val.ofBool,CC.Val.Vtrue,CC.Val.Vfalse,CC.Integers.Int64.eq,CC.Integers.Int64.zero,
    CC.Integers.Int.eq,CC.Integers.Int.zero,CC.Integers.Int.one,CC.Integers.MI.one,CC.Integers.MI.eq,CC.Integers.MI.zero,zero]

/-- Interpret both zero and nonzero actual scalar outcomes of the kind6 call.
The returned heap is arbitrary and remains the reached heap; the original
callee trace is retained by execute below. -/

theorem execute (e : CC.Env) (memory : CC.Mem) (table cell word target : CC.Block)
    (binding : e.get ___a64_cells = some (table,CC.tarray (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (CC.Val.Vptr word 0))
    (stored : CC.Mem.load .Mint64 memory word 0 = some (CC.Val.Vptr target 0))
    (valid : CC.Val.weakValidPtr (CC.Mem.validPointer memory) target 0 = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 25
      (.State procedure Arm64CiliumCallerConfigBytePrefix.checks
        (Arm64CiliumCallerConfigBytePrefix.checkContinuation k) e
        (Arm64CiliumCallerConfigBytePrefix.resultEnv le cell) memory)
      (.State procedure .Sskip (Arm64CiliumCallerConfigBytePrefix.checkContinuation k) e
        (resultEnv le cell word target) memory) :=
  (Arm64CiliumCallerConfigByteFault.execute e memory table cell word target binding slot stored le k).trans
    (leave e le cell word target k memory valid)

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteInput
