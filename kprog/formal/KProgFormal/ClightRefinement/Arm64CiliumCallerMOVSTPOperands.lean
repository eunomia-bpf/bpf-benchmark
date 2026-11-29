import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPNativeBytes
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkGPRFrame

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPOperands
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

/-- Walk the actual borrowed header and cell tables, then derive scalar
native bits from the existing complete register relation and actual tag0. -/
theorem scalar_value {m before : CC.Mem} (entry : Header m) (sources : Sources m)
    (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) =
      some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) =
      some (.Vptr (tagCells.block i) 0))
    {labels : Arm64CodeRegisters.Labels} {addresses : Arm64Registers.PointerOrigins}
    {origins : Reference.Provenance.AArch64.Origins} {s : Reference.AArch64.State}
    (rep : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      before.nextblock before (.Vptr entry.block 0) s)
    (i : Fin 31) (value : BitVec 64)
    (word : CC.Mem.load .Mint64 before (wordCells.block i) 0 = some (.Vlong value))
    (tag : CC.Mem.load .Mint8unsigned before (tagCells.block i) 0 = some (.Vint (0#32))) :
    value = Reference.AArch64.gpr s i := by
  have wordLoad := Arm64ProducerEntryView.checked_load .Mint64 before (wordCells.block i) 0 _ word
  have tagLoad := Arm64ProducerEntryView.checked_load .Mint8unsigned before (tagCells.block i) 0 _ tag
  have actual : Arm64EntryMemory.gpr before.nextblock before (.Vptr entry.block 0) i.val =
      some (.Vlong value,.Vint (0#32)) := by
    rw [Arm64CiliumCallerLinkedLinkGPRFrame.form entry sources words tags wordCells tagCells
      headerReads wordSlots tagSlots i,wordLoad,tagLoad]
    rfl
  obtain ⟨v,raw,kind,read,bits,coordinate⟩ := rep.gpr i
  obtain ⟨valueEq,kindEq⟩ := Prod.mk.inj (Option.some.inj (read.symm.trans actual))
  cases valueEq
  have kindSmall : kind = (0#8) := by
    have eq := CC.Val.Vint.inj kindEq
    simpa using congrArg (fun x : BitVec 32 => x.setWidth 8) eq
  subst kind
  change raw = value at bits
  subst raw
  have native : Reference.AArch64.gpr s i = value := by
    simpa [Arm64CodeRegisters.Coordinate,Reference.Provenance.AArch64.materialize] using coordinate
  exact native.symm

/-- The real STP operands follow from the actual current cell reads and
complete incoming relation, without a separate native-agreement premise. -/
theorem operands {m before : CC.Mem} (entry : Header m) (sources : Sources m)
    (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) =
      some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) =
      some (.Vptr (tagCells.block i) 0))
    {labels : Arm64CodeRegisters.Labels} {addresses : Arm64Registers.PointerOrigins}
    {origins : Reference.Provenance.AArch64.Origins} {s : Reference.AArch64.State}
    (rep : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      before.nextblock before (.Vptr entry.block 0) s)
    (low high : BitVec 64)
    (word20 : CC.Mem.load .Mint64 before (wordCells.block 20) 0 = some (.Vlong low))
    (tag20 : CC.Mem.load .Mint8unsigned before (tagCells.block 20) 0 = some (.Vint (0#32)))
    (word19 : CC.Mem.load .Mint64 before (wordCells.block 19) 0 = some (.Vlong high))
    (tag19 : CC.Mem.load .Mint8unsigned before (tagCells.block 19) 0 = some (.Vint (0#32))) :
    low = Arm64CiliumCallerNativeSTP.low s ∧ high = Arm64CiliumCallerNativeSTP.high s :=
  ⟨scalar_value entry sources words tags wordCells tagCells headerReads wordSlots tagSlots rep 20 low word20 tag20,
    scalar_value entry sources words tags wordCells tagCells headerReads wordSlots tagSlots rep 19 high word19 tag19⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPOperands
