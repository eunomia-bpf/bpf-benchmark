import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkScalarFrame
import KProgFormal.ClightRefinement.Arm64CiliumCallerVectorView

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkVectorFrame
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerVectorSource (Storage)
open Arm64CiliumCallerVectorPointerLoopValues (vectorPointerOffset)
open Arm64CiliumCallerLinkedLinkView (Result)

/-- The original embedded-array reader exposes the two actual vector-local
checked loads. Current pointer slots are resources; no data read is assumed. -/
theorem form {m memory : CC.Mem} (header : Header m) (vectors : Storage m)
    (pointers : Arm64CiliumCallerVectorPointerLoopSequence.Initialized header vectors memory 32)
    (i : Fin 32) :
    Arm64EntryMemory.vector memory.nextblock memory (.Vptr header.block 0) i = (do
      let low ← Arm64EntryMemory.load memory.nextblock .Mint64 memory
        (.Vptr vectors.block (vectorPointerOffset false i))
      let high ← Arm64EntryMemory.load memory.nextblock .Mint64 memory
        (.Vptr vectors.block (vectorPointerOffset true i))
      pure (low,high)) := by
  have loArray : Arm64EntryMemory.fieldAddress (.Vptr header.block 0) Arm64Program._vector_lo =
      some (.Vptr header.block (CC.Integers.Ptrofs.repr 96)) :=
    Arm64ProducerVectorView.array_address header.block false
  have hiArray : Arm64EntryMemory.fieldAddress (.Vptr header.block 0) Arm64Program._vector_hi =
      some (.Vptr header.block (CC.Integers.Ptrofs.repr 352)) :=
    Arm64ProducerVectorView.array_address header.block true
  have loSlot := Arm64ProducerVectorView.slot_readback memory header.block false i _
    (pointers false i i.isLt)
  have hiSlot := Arm64ProducerVectorView.slot_readback memory header.block true i _
    (pointers true i i.isLt)
  change Arm64EntryMemory.load memory.nextblock CC.Mptr memory
    (CC.Val.offsetPtr (.Vptr header.block (CC.Integers.Ptrofs.repr 96)) (CC.Integers.Ptrofs.repr
      (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * (i.val : Int)))) =
    some (.Vptr vectors.block (vectorPointerOffset false i)) at loSlot
  change Arm64EntryMemory.load memory.nextblock CC.Mptr memory
    (CC.Val.offsetPtr (.Vptr header.block (CC.Integers.Ptrofs.repr 352)) (CC.Integers.Ptrofs.repr
      (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * (i.val : Int)))) =
    some (.Vptr vectors.block (vectorPointerOffset true i)) at hiSlot
  simp only [Arm64EntryMemory.vector,loArray,hiArray,bind,pure,Option.bind_some]
  change ((Arm64EntryMemory.load memory.nextblock CC.Mptr memory
      (CC.Val.offsetPtr (.Vptr header.block (CC.Integers.Ptrofs.repr 96)) (CC.Integers.Ptrofs.repr
        (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * (i.val : Int))))).bind fun low =>
    (Arm64EntryMemory.load memory.nextblock CC.Mptr memory
      (CC.Val.offsetPtr (.Vptr header.block (CC.Integers.Ptrofs.repr 352)) (CC.Integers.Ptrofs.repr
        (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * (i.val : Int))))).bind fun high =>
    (Arm64EntryMemory.load memory.nextblock .Mint64 memory low).bind fun lowValue =>
    (Arm64EntryMemory.load memory.nextblock .Mint64 memory high).bind fun highValue =>
    some (lowValue,highValue)) = _
  rw [loSlot,hiSlot]
  rfl

variable {m before after : CC.Mem} {header : Header m} {sources : Sources m}
  {words : Arm64CiliumCallerTables.Table false m} {tags : Arm64CiliumCallerTables.Table true m}
  {word : Arm64CiliumCallerTables.Cell false m} {tag : Arm64CiliumCallerTables.Cell true m}
  {le : CC.TempEnv} {k : CC.Cont}

/-- The same header frame covers both embedded arrays, not just12 fields. -/
theorem pointers (result : Result header sources words tags word tag le k before after)
    (vectors : Storage m)
    (prior : Arm64CiliumCallerVectorPointerLoopSequence.Initialized header vectors before 32) :
    Arm64CiliumCallerVectorPointerLoopSequence.Initialized header vectors after 32 :=
  fun high i below => (result.headerFrame .Mint64 _).trans (prior high i below)

/-- Actual vector-local binding derives separation from all three stores. -/
theorem checked_data (result : Result header sources words tags word tag le k before after)
    (vectors : Storage m) (o : CC.Integers.Ptrofs) :
    Arm64EntryMemory.load after.nextblock .Mint64 after (.Vptr vectors.block o) =
      Arm64EntryMemory.load before.nextblock .Mint64 before (.Vptr vectors.block o) := by
  apply Arm64CiliumCallerLinkedLinkScalarFrame.checked_bound result vectors.binding
  all_goals decide +kernel

/-- All32 complete vector observations are preserved, including failure,
undef and pointer-valued imported loads. No final vector relation is assumed. -/
theorem vectors (result : Result header sources words tags word tag le k before after)
    (storage : Storage m)
    (prior : Arm64CiliumCallerVectorPointerLoopSequence.Initialized header storage before 32)
    (i : Fin 32) :
    Arm64EntryMemory.vector after.nextblock after (.Vptr header.block 0) i =
      Arm64EntryMemory.vector before.nextblock before (.Vptr header.block 0) i := by
  rw [form header storage (pointers result storage prior) i,form header storage prior i,
    checked_data result storage (vectorPointerOffset false i),
    checked_data result storage (vectorPointerOffset true i)]

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkVectorFrame
