import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpLink
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpValues
import KProgFormal.ClightRefinement.Arm64ProducerEntryView

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpResult
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigLdpWrite (Stores)

/-- The entry readers follow the cells and tag tables of the entry header to the cell
of register `i` and its tag cell; successful loads supply the frontier checks. -/
theorem gpr_of_loads {m : CC.Mem} {entry word tags wcell tcell : CC.Block} {i : Nat}
    {value kind : CC.Val}
    (slot : (CC.Integers.Ptrofs.add 0 (CC.Integers.Ptrofs.repr (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * i))).unsigned = 8 * (i : Int))
    (wordRoot : CC.Mem.load .Mint64 m entry 0 = some (.Vptr word 0))
    (tagRoot : CC.Mem.load .Mint64 m entry 8 = some (.Vptr tags 0))
    (wordSlot : CC.Mem.load .Mint64 m word (8 * (i : Int)) = some (.Vptr wcell 0))
    (tagSlot : CC.Mem.load .Mint64 m tags (8 * (i : Int)) = some (.Vptr tcell 0))
    (valueRead : CC.Mem.load .Mint64 m wcell 0 = some value)
    (kindRead : CC.Mem.load .Mint8unsigned m tcell 0 = some kind) :
    Arm64EntryMemory.gpr m.nextblock m (.Vptr entry 0) i = some (value,kind) := by
  have cells : Arm64EntryMemory.field m.nextblock CC.Mptr m (.Vptr entry 0) Arm64Program._cells =
      some (.Vptr word 0) := Arm64ProducerEntryView.header_field_readback m entry 0 _ wordRoot
  have tagged : Arm64EntryMemory.field m.nextblock CC.Mptr m (.Vptr entry 0) Arm64Program._tag_cells =
      some (.Vptr tags 0) := Arm64ProducerEntryView.header_field_readback m entry 1 _ tagRoot
  have wordPointer : Arm64EntryMemory.load m.nextblock CC.Mptr m
      (CC.Val.offsetPtr (.Vptr word 0) (CC.Integers.Ptrofs.repr (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * i))) =
      some (.Vptr wcell 0) :=
    Arm64ProducerEntryView.checked_load _ m word _ _ (by simp only [slot]; exact wordSlot)
  have tagPointer : Arm64EntryMemory.load m.nextblock CC.Mptr m
      (CC.Val.offsetPtr (.Vptr tags 0) (CC.Integers.Ptrofs.repr (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * i))) =
      some (.Vptr tcell 0) :=
    Arm64ProducerEntryView.checked_load _ m tags _ _ (by simp only [slot]; exact tagSlot)
  have value' := Arm64ProducerEntryView.checked_load .Mint64 m wcell 0 value valueRead
  have kind' := Arm64ProducerEntryView.checked_load .Mint8unsigned m tcell 0 kind kindRead
  simp only [Arm64EntryMemory.gpr,cells,tagged,bind,pure,Option.bind_some]
  change ((Arm64EntryMemory.load m.nextblock CC.Mptr m
      (CC.Val.offsetPtr (.Vptr word 0) (CC.Integers.Ptrofs.repr (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * i)))).bind
    fun cell => (Arm64EntryMemory.load m.nextblock CC.Mptr m
      (CC.Val.offsetPtr (.Vptr tags 0) (CC.Integers.Ptrofs.repr (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * i)))).bind
    fun tag => (Arm64EntryMemory.load m.nextblock CC.Chunk.Mint64 m cell).bind fun value =>
      (Arm64EntryMemory.load m.nextblock CC.Chunk.Mint8unsigned m tag).bind fun kind => some (value, kind)) = _
  rw [wordPointer,tagPointer]
  simp only [Option.bind_some,value',kind']

/-- A pointer register write leaves every other block unchanged. -/
theorem frame {before : CC.Mem} {wc tc : CC.Block} {value : CC.Val} {tag : BitVec 8}
    (e : Stores before wc tc value tag) (b : CC.Block) (hw : b ≠ wc) (ht : b ≠ tc)
    (chunk : CC.Chunk) (o : Int) : CC.Mem.load chunk e.after b o = CC.Mem.load chunk before b o :=
  (CC.Mem.load_store_other e.tag chunk b o (.inl ht)).trans
    (CC.Mem.load_store_other e.word chunk b o (.inl hw))

/-- The word cell and the tag cell read back what the write stored. -/
theorem readback {before : CC.Mem} {wc tc : CC.Block} {b : CC.Block} {o : CC.Integers.Ptrofs}
    (e : Stores before wc tc (.Vptr b o) 2) (different : wc ≠ tc) :
    CC.Mem.load .Mint64 e.after wc 0 = some (.Vptr b o) ∧
    CC.Mem.load .Mint8unsigned e.after tc 0 = some (.Vint 2) :=
  ⟨(CC.Mem.load_store_other e.tag .Mint64 wc 0 (.inl different)).trans (CC.Mem.load_store_same e.word),
    CC.Mem.load_store_same e.tag⟩

theorem readback3 {before : CC.Mem} {wc tc : CC.Block} {b : CC.Block} {o : CC.Integers.Ptrofs}
    (e : Stores before wc tc (.Vptr b o) 3) (different : wc ≠ tc) :
    CC.Mem.load .Mint64 e.after wc 0 = some (.Vptr b o) ∧
    CC.Mem.load .Mint8unsigned e.after tc 0 = some (.Vint 3) :=
  ⟨(CC.Mem.load_store_other e.tag .Mint64 wc 0 (.inl different)).trans (CC.Mem.load_store_same e.word),
    CC.Mem.load_store_same e.tag⟩

/-- After the X9 and X8 pointer writes of the pair load, the entry readers return
X9 = (packet-data pointer, tag 2) and X8 = (packet-end pointer, tag 3) from the memory
`effect2.after`, found through the same entry header and tables as before the writes. -/
theorem post_gpr {supplied2 : CC.Mem} {entry wordTable tagTable wc9 tc9 wc8 tc8 result1 result2 : CC.Block}
    {resultOfs1 resultOfs2 : CC.Integers.Ptrofs}
    (effect1 : Stores supplied2 wc9 tc9 (.Vptr result1 resultOfs1) 2)
    (effect2 : Stores effect1.after wc8 tc8 (.Vptr result2 resultOfs2) 3)
    (wordRoot : CC.Mem.load .Mint64 supplied2 entry 0 = some (.Vptr wordTable 0))
    (tagRoot : CC.Mem.load .Mint64 supplied2 entry 8 = some (.Vptr tagTable 0))
    (wordSlot9 : CC.Mem.load .Mint64 supplied2 wordTable 72 = some (.Vptr wc9 0))
    (tagSlot9 : CC.Mem.load .Mint64 supplied2 tagTable 72 = some (.Vptr tc9 0))
    (wordSlot8 : CC.Mem.load .Mint64 supplied2 wordTable 64 = some (.Vptr wc8 0))
    (tagSlot8 : CC.Mem.load .Mint64 supplied2 tagTable 64 = some (.Vptr tc8 0))
    (entry9w : entry ≠ wc9) (entry9t : entry ≠ tc9) (entry8w : entry ≠ wc8) (entry8t : entry ≠ tc8)
    (wt9w : wordTable ≠ wc9) (wt9t : wordTable ≠ tc9) (wt8w : wordTable ≠ wc8) (wt8t : wordTable ≠ tc8)
    (tt9w : tagTable ≠ wc9) (tt9t : tagTable ≠ tc9) (tt8w : tagTable ≠ wc8) (tt8t : tagTable ≠ tc8)
    (w9t9 : wc9 ≠ tc9) (w9w8 : wc9 ≠ wc8) (w9t8 : wc9 ≠ tc8) (t9w8 : tc9 ≠ wc8) (t9t8 : tc9 ≠ tc8)
    (w8t8 : wc8 ≠ tc8) :
    Arm64EntryMemory.gpr effect2.after.nextblock effect2.after (.Vptr entry 0) 9 =
      some (.Vptr result1 resultOfs1,.Vint 2) ∧
    Arm64EntryMemory.gpr effect2.after.nextblock effect2.after (.Vptr entry 0) 8 =
      some (.Vptr result2 resultOfs2,.Vint 3) := by
  have lift : ∀ b chunk o, b ≠ wc9 → b ≠ tc9 → b ≠ wc8 → b ≠ tc8 →
      CC.Mem.load chunk effect2.after b o = CC.Mem.load chunk supplied2 b o :=
    fun b chunk o h1 h2 h3 h4 => (frame effect2 b h3 h4 chunk o).trans (frame effect1 b h1 h2 chunk o)
  have root0 := (lift entry .Mint64 0 entry9w entry9t entry8w entry8t).trans wordRoot
  have root8 := (lift entry .Mint64 8 entry9w entry9t entry8w entry8t).trans tagRoot
  have a9 := (lift wordTable .Mint64 72 wt9w wt9t wt8w wt8t).trans wordSlot9
  have b9 := (lift tagTable .Mint64 72 tt9w tt9t tt8w tt8t).trans tagSlot9
  have a8 := (lift wordTable .Mint64 64 wt9w wt9t wt8w wt8t).trans wordSlot8
  have b8 := (lift tagTable .Mint64 64 tt9w tt9t tt8w tt8t).trans tagSlot8
  have r1 := readback effect1 w9t9
  have r2 := readback3 effect2 w8t8
  have v9 : CC.Mem.load .Mint64 effect2.after wc9 0 = some (.Vptr result1 resultOfs1) :=
    (frame effect2 wc9 w9w8 w9t8 .Mint64 0).trans r1.1
  have k9 : CC.Mem.load .Mint8unsigned effect2.after tc9 0 = some (.Vint 2) :=
    (frame effect2 tc9 t9w8 t9t8 .Mint8unsigned 0).trans r1.2
  exact ⟨gpr_of_loads (by decide) root0 root8 (by simpa using a9) (by simpa using b9) v9 k9,
    gpr_of_loads (by decide) root0 root8 (by simpa using a8) (by simpa using b8) r2.1 r2.2⟩

open Arm64CiliumCallerNativeConfigLdp (after events)

/-- The register clause of X9 and X8 for the post state of the native LDP: the
Clight cells hold (packet-data pointer, tag 2) and (packet-end pointer, tag 3), these
represent the two 8-byte physical words read from the context (the explicit agreement
`dataRep`/`endRep` between the provider results and the context bytes), and tags 2
and 3 materialize unchanged, so the physical registers X9 and X8 are those words. -/
theorem post_register {memory : CC.Mem} {entry : CC.Val} {frontier : CC.Block}
    {result1 result2 : CC.Block} {resultOfs1 resultOfs2 : CC.Integers.Ptrofs}
    (labels : Arm64CodeRegisters.Labels) (addresses : Arm64Registers.PointerOrigins)
    (origins : Reference.Provenance.AArch64.Origins)
    (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64)
    (gpr9 : Arm64EntryMemory.gpr frontier memory entry 9 = some (.Vptr result1 resultOfs1,.Vint 2))
    (gpr8 : Arm64EntryMemory.gpr frontier memory entry 8 = some (.Vptr result2 resultOfs2,.Vint 3))
    (dataRep : Arm64Registers.ValueRep addresses (.Vptr result1 resultOfs1) (read_mem_bytes 8 address s.machine))
    (endRep : Arm64Registers.ValueRep addresses (.Vptr result2 resultOfs2) (read_mem_bytes 8 (address+8#64) s.machine)) :
    (∃ value raw tag, Arm64EntryMemory.gpr frontier memory entry 9 = some (value,.Vint (tag.setWidth 32)) ∧
      Arm64Registers.ValueRep addresses value raw ∧
      Arm64CodeRegisters.Coordinate labels origins (after s profile address) raw tag
        (Reference.AArch64.gpr (after s profile address) 9)) ∧
    (∃ value raw tag, Arm64EntryMemory.gpr frontier memory entry 8 = some (value,.Vint (tag.setWidth 32)) ∧
      Arm64Registers.ValueRep addresses value raw ∧
      Arm64CodeRegisters.Coordinate labels origins (after s profile address) raw tag
        (Reference.AArch64.gpr (after s profile address) 8)) := by
  have physical := Arm64CiliumCallerConfigLdpValues.values s profile address
  refine ⟨⟨_,_,2,gpr9,dataRep,?_⟩,⟨_,_,3,gpr8,endRep,?_⟩⟩
  · simp only [Arm64CodeRegisters.Coordinate,Reference.Provenance.AArch64.materialize]
    exact physical.1
  · simp only [Arm64CodeRegisters.Coordinate,Reference.Provenance.AArch64.materialize]
    exact physical.2

/-- The events of the native pair load are the memory reads of the two 8-byte halves
(two accesses, or one 16-byte access when the platform profile makes the pair a single
access); the Clight run of the same instruction raises the two context-pointer calls. -/
theorem events_shape (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) :
    events s profile address =
      if profile.pairSingleAccess then [Arm64KernelMemcpyPairRead.observation s profile 16 address]
      else [Arm64KernelMemcpyPairRead.observation s profile 8 address,
            Arm64KernelMemcpyPairRead.observation s profile 8 (address+8#64)] := rfl

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpResult
