import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedReaderEntry
import KProgFormal.ClightRefinement.Arm64Registers

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeRegisters
open Arm64CiliumCallerContextEntry (wordValue tagValue)

/-- Tags reflect the original context-pointer and LR writes, not arbitrary bytes. -/
def tag (i : Fin 31) : BitVec 8 :=
  if i = 0 then 1 else if i = 30 then 10 else 0

theorem tag_value : ∀ i : Fin 31,tagValue i = .Vint ((tag i).setWidth 32) := by
  decide +kernel

/-- Only R0 is pointer-valued; its bits require the actual context block origin. -/
def rawWord (contextAddress : BitVec 64) (ctxOfs : CC.Integers.Ptrofs)
    (inputs : Fin 30 → BitVec 64) (i : Fin 31) : BitVec 64 :=
  if i = 0 then contextAddress + ctxOfs.setWidth 64
  else Arm64CiliumCallerGPRFrames.value inputs i

theorem value_rep (addresses : Arm64Registers.PointerOrigins) (ctx : CC.Block)
    (ctxOfs : CC.Integers.Ptrofs) (contextAddress : BitVec 64)
    (binding : addresses ctx = some contextAddress) (inputs : Fin 30 → BitVec 64)
    (i : Fin 31) :
    Arm64Registers.ValueRep addresses (wordValue ctx ctxOfs inputs i)
      (rawWord contextAddress ctxOfs inputs i) := by
  by_cases zero : i = 0
  · simp only [wordValue,rawWord,zero,ite_true,Arm64Registers.ValueRep]
    exact ⟨contextAddress,binding,rfl⟩
  · simp only [wordValue,rawWord,zero,ite_false,Arm64Registers.ValueRep]

/-- Actual consumer readbacks establish the existing register relation from
precise invocation matching. Native memory, control and history remain separate. -/
theorem registers {memory : CC.Mem} {entry ctx : CC.Block}
    {ctxOfs : CC.Integers.Ptrofs} {inputs : Fin 30 → BitVec 64}
    {flagInputs : Fin 4 → BitVec 64} {vectorInputs : Fin 64 → BitVec 64}
    (reads : Arm64CiliumCallerReaderEntry.Reads memory entry ctx ctxOfs inputs flagInputs vectorInputs)
    (addresses : Arm64Registers.PointerOrigins)
    (origins : Reference.Provenance.AArch64.Origins) (contextAddress : BitVec 64)
    (binding : addresses ctx = some contextAddress) (s : Reference.AArch64.State)
    (gprMatch : ∀ i,Reference.AArch64.gpr s i = Reference.Provenance.AArch64.materialize
      origins (rawWord contextAddress ctxOfs inputs i) (tag i))
    (spMatch : Reference.AArch64.sp s = origins.stack)
    (vectorMatch : ∀ high i,vectorInputs (Arm64CiliumCallerVectorView.inputIndex high i) =
      Arm64ProducerVectorView.vectorHalf s high i)
    (flagMatch : ∀ i,CC.Val.Vint (Arm64Producer.flagWord (flagInputs i)) =
      Arm64ProducerEntryView.flagValues s i) :
    Arm64Registers.Represents addresses origins (fun i => i.val)
      memory.nextblock memory (.Vptr entry 0) s := by
  refine ⟨?_,⟨0#64,reads.sp,?_⟩,?_,?_⟩
  · intro i
    refine ⟨wordValue ctx ctxOfs inputs i,rawWord contextAddress ctxOfs inputs i,tag i,?_,
      value_rep addresses ctx ctxOfs contextAddress binding inputs i,gprMatch i⟩
    simpa only [tag_value] using reads.gprs i
  · simpa only [BitVec.zero_add] using spMatch
  · intro i
    simpa only [vectorMatch false i,vectorMatch true i,Arm64ProducerVectorView.vectorHalf,
      Bool.false_eq_true,ite_false,ite_true] using reads.vectors i
  · change Arm64EntryMemory.flags memory.nextblock memory (.Vptr entry 0) = _
    rw [reads.flags,flagMatch 0,flagMatch 1,flagMatch 2,flagMatch 3]
    rfl

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeRegisters
