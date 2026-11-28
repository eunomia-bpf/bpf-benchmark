import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeRegisters
import KProgFormal.ClightRefinement.Arm64CodeRegisters

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerCodeRegisters
open Arm64CiliumCallerContextEntry (wordValue)
open Arm64CiliumCallerNativeRegisters (tag rawWord tag_value value_rep)

/-- The original entry writes ABI1/RETURN10 tags; all remaining tags are0.
No initial register contains a CODE9 label requiring a fetched-code premise. -/
theorem tag_not_code : ∀ i : Fin 31,tag i ≠ (9#8) := by decide +kernel

/-- Actual consumer readbacks establish the existing code-register relation
for any partial label map. This supplies no loaded instruction or PC claim. -/
theorem registers {memory : CC.Mem} {entry ctx : CC.Block}
    {ctxOfs : CC.Integers.Ptrofs} {inputs : Fin 30 → BitVec 64}
    {flagInputs : Fin 4 → BitVec 64} {vectorInputs : Fin 64 → BitVec 64}
    (reads : Arm64CiliumCallerReaderEntry.Reads memory entry ctx ctxOfs inputs flagInputs vectorInputs)
    (labels : Arm64CodeRegisters.Labels) (addresses : Arm64Registers.PointerOrigins)
    (origins : Reference.Provenance.AArch64.Origins) (contextAddress : BitVec 64)
    (binding : addresses ctx = some contextAddress) (s : Reference.AArch64.State)
    (gprMatch : ∀ i,Reference.AArch64.gpr s i = Reference.Provenance.AArch64.materialize
      origins (rawWord contextAddress ctxOfs inputs i) (tag i))
    (spMatch : Reference.AArch64.sp s = origins.stack)
    (vectorMatch : ∀ high i,vectorInputs (Arm64CiliumCallerVectorView.inputIndex high i) =
      Arm64ProducerVectorView.vectorHalf s high i)
    (flagMatch : ∀ i,CC.Val.Vint (Arm64Producer.flagWord (flagInputs i)) =
      Arm64ProducerEntryView.flagValues s i) :
    Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      memory.nextblock memory (.Vptr entry 0) s := by
  have numeric := Arm64CiliumCallerNativeRegisters.registers reads addresses origins
    contextAddress binding s gprMatch spMatch vectorMatch flagMatch
  refine ⟨?_,numeric.sp,numeric.vectors,numeric.flags⟩
  intro i
  refine ⟨wordValue ctx ctxOfs inputs i,rawWord contextAddress ctxOfs inputs i,tag i,?_,
    value_rep addresses ctx ctxOfs contextAddress binding inputs i,?_⟩
  · simpa only [tag_value] using reads.gprs i
  · simpa only [Arm64CodeRegisters.Coordinate,if_neg (tag_not_code i)] using gprMatch i

end KProgFormal.ClightRefinement.Arm64CiliumCallerCodeRegisters
