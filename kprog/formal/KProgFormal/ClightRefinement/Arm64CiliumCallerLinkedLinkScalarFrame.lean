import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkFrame
import KProgFormal.ClightRefinement.Arm64CiliumCallerScalarView

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkScalarFrame
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (allocation)
open Arm64CiliumCallerHeaderSource (Header Sources declaration)
open Arm64CiliumCallerLinkedLinkView (Result)

variable {m before after : CC.Mem} {header : Header m} {sources : Sources m}
  {words : Arm64CiliumCallerTables.Table false m} {tags : Arm64CiliumCallerTables.Table true m}
  {word : Arm64CiliumCallerTables.Cell false m} {tag : Arm64CiliumCallerTables.Cell true m}
  {le : CC.TempEnv} {k : CC.Cont}

/-- Same frontier and actual allocator-derived local frame preserve checked
loads at arbitrary offsets, including failures, undef and pointer values. -/
theorem checked_bound (result : Result header sources words tags word tag le k before after)
    {id : CC.Ident} {ty : CC.Ty} {block : CC.Block}
    (binding : (allocation m).1.get id = some (block,ty))
    (notLR : id ≠ ___a64_lr)
    (notWord : id ≠ Arm64CiliumCallerTables.cellName false)
    (notTag : id ≠ Arm64CiliumCallerTables.cellName true)
    (c : CC.Chunk) (o : CC.Integers.Ptrofs) :
    Arm64EntryMemory.load after.nextblock c after (.Vptr block o) =
      Arm64EntryMemory.load before.nextblock c before (.Vptr block o) := by
  simp only [Arm64EntryMemory.load,result.frontier]
  split
  · exact Arm64CiliumCallerLinkedLinkFrame.bound_frame result binding notLR notWord notTag c _
  · rfl

private theorem source_names : ∀ i : Fin 12,i ≠ 4 →
    (declaration i).sourceName ≠ ___a64_lr ∧
    (declaration i).sourceName ≠ Arm64CiliumCallerTables.cellName false ∧
    (declaration i).sourceName ≠ Arm64CiliumCallerTables.cellName true := by
  decide +kernel

/-- Actual current header pointer reads expose the original checked pointee
load, without assuming a successful pointee read or a scalar value. -/
theorem borrowed_form {current : CC.Mem} (header : Header m) (sources : Sources m)
    (pointers : Arm64CiliumCallerHeaderSequence.Initialized header sources current 12)
    (i : Fin 12) (c : CC.Chunk) :
    Arm64EntryMemory.borrowed current.nextblock c current (.Vptr header.block 0) (declaration i).field =
      Arm64EntryMemory.load current.nextblock c current (.Vptr (sources.block i) 0) := by
  have field : Arm64EntryMemory.field current.nextblock CC.Mptr current (.Vptr header.block 0)
      (declaration i).field = some (.Vptr (sources.block i) 0) := by
    rw [Arm64CiliumCallerScalarView.field_names i]
    apply Arm64ProducerEntryView.header_field_readback current header.block i
    exact pointers i i.isLt
  simp only [Arm64EntryMemory.borrowed,field,bind,Option.bind_some]

/-- All actual borrowed scalar fields except LR are preserved by the SAME
LINK51 stores. LR is explicitly excluded because it is written to token88. -/
theorem borrowed (result : Result header sources words tags word tag le k before after)
    (i : Fin 12) (different : i ≠ 4) (c : CC.Chunk) :
    Arm64EntryMemory.borrowed after.nextblock c after (.Vptr header.block 0) (declaration i).field =
      Arm64EntryMemory.borrowed before.nextblock c before (.Vptr header.block 0) (declaration i).field := by
  have prior : Arm64CiliumCallerHeaderSequence.Initialized header sources before 12 :=
    fun j below => (result.headerFrame .Mint64 _).symm.trans (result.headerReads j below)
  rw [borrowed_form header sources result.headerReads i c,borrowed_form header sources prior i c]
  obtain ⟨notLR,notWord,notTag⟩ := source_names i different
  exact checked_bound result (sources.binding i) notLR notWord notTag c 0

theorem sp (result : Result header sources words tags word tag le k before after) :
    Arm64EntryMemory.borrowed after.nextblock .Mint64 after (.Vptr header.block 0) Arm64Program._sp =
      Arm64EntryMemory.borrowed before.nextblock .Mint64 before (.Vptr header.block 0) Arm64Program._sp :=
  borrowed result 5 (by decide) .Mint64

/-- Preserve the complete NZCV observation, including failure and arbitrary
input bytes; no one-bit flag interpretation is added. -/
theorem flags (result : Result header sources words tags word tag le k before after) :
    Arm64EntryMemory.flags after.nextblock after (.Vptr header.block 0) =
      Arm64EntryMemory.flags before.nextblock before (.Vptr header.block 0) := by
  have hn := borrowed result 8 (by decide) .Mint8unsigned
  have hz := borrowed result 9 (by decide) .Mint8unsigned
  have hc := borrowed result 10 (by decide) .Mint8unsigned
  have hv := borrowed result 11 (by decide) .Mint8unsigned
  change Arm64EntryMemory.borrowed after.nextblock .Mint8unsigned after (.Vptr header.block 0) Arm64Program._n =
    Arm64EntryMemory.borrowed before.nextblock .Mint8unsigned before (.Vptr header.block 0) Arm64Program._n at hn
  change Arm64EntryMemory.borrowed after.nextblock .Mint8unsigned after (.Vptr header.block 0) Arm64Program._z =
    Arm64EntryMemory.borrowed before.nextblock .Mint8unsigned before (.Vptr header.block 0) Arm64Program._z at hz
  change Arm64EntryMemory.borrowed after.nextblock .Mint8unsigned after (.Vptr header.block 0) Arm64Program._c =
    Arm64EntryMemory.borrowed before.nextblock .Mint8unsigned before (.Vptr header.block 0) Arm64Program._c at hc
  change Arm64EntryMemory.borrowed after.nextblock .Mint8unsigned after (.Vptr header.block 0) Arm64Program._v =
    Arm64EntryMemory.borrowed before.nextblock .Mint8unsigned before (.Vptr header.block 0) Arm64Program._v at hv
  simp only [Arm64EntryMemory.flags,hn,hz,hc,hv]

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkScalarFrame
