import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpLink
import KProgFormal.ClightRefinement.Arm64EntryMemory

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpTie
open Arm64CiliumCallerUnit

private theorem offsets :
    (Arm64EntryMemory.composites.get Arm64Program._kprog_arm64_entry).map (fun co =>
      (CC.fieldOffset Arm64EntryMemory.composites Arm64Program._cells co.co_members,
       CC.fieldOffset Arm64EntryMemory.composites Arm64Program._tag_cells co.co_members)) =
      some (.OK (0, .Full), .OK (8, .Full)) := by decide +kernel

private theorem fields (b : CC.Block) :
    Arm64EntryMemory.fieldAddress (.Vptr b 0) Arm64Program._cells = some (.Vptr b 0) ∧
    Arm64EntryMemory.fieldAddress (.Vptr b 0) Arm64Program._tag_cells = some (.Vptr b 8) := by
  cases hco : Arm64EntryMemory.composites.get Arm64Program._kprog_arm64_entry with
  | none => have := offsets; simp [hco] at this
  | some co =>
    have off := offsets
    simp only [hco,Option.map_some,Option.some.injEq,Prod.mk.injEq] at off
    simp [Arm64EntryMemory.fieldAddress,hco,off.1,off.2,CC.Val.offsetPtr]
    exact ⟨by rfl,by rfl⟩

private theorem sizeofPtr : CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) = 8 :=
  Arm64EntryMemory.cell_layout.2

private theorem loadPtr {frontier : CC.Block} {chunk : CC.Chunk} {m : CC.Mem} {b : CC.Block} {o : CC.Integers.Ptrofs}
    {v : CC.Val} (below : b.toNat < frontier.toNat) (r : CC.Mem.load chunk m b (CC.Integers.Ptrofs.unsigned o) = some v) :
    Arm64EntryMemory.load frontier chunk m (.Vptr b o) = some v := by
  simp [Arm64EntryMemory.load,below,r]

/-- The Clight facts about the pair access (cells table slot 152 -> register cell ->
context pointer, tag table slot 152 -> tag cell -> tag 1) together with the entry's
`cells` (offset 0) and `tag_cells` (offset 8) fields pointing to those tables give the
native premise on register 19 that `native_step` uses: (context pointer, tag 1). -/
theorem gpr19 {frontier : CC.Block} {memory : CC.Mem}
    {entryBlock tagTable tagCell xdpBlock abiB cellsTable regCell hb ctx : CC.Block} {ofs : CC.Integers.Ptrofs}
    (f : Arm64CiliumCallerConfigLdpBody.Facts memory tagTable tagCell xdpBlock abiB cellsTable regCell hb ctx ofs)
    (cellsRoot : CC.Mem.load .Mint64 memory entryBlock 0 = some (.Vptr cellsTable 0))
    (tagRoot : CC.Mem.load .Mint64 memory entryBlock 8 = some (.Vptr tagTable 0))
    (entryBelow : entryBlock.toNat < frontier.toNat)
    (cellsBelow : cellsTable.toNat < frontier.toNat) (tagsBelow : tagTable.toNat < frontier.toNat)
    (regBelow : regCell.toNat < frontier.toNat) (tagCellBelow : tagCell.toNat < frontier.toNat) :
    Arm64EntryMemory.gpr frontier memory (.Vptr entryBlock 0) 19 = some (.Vptr ctx ofs,.Vint 1) := by
  have cells : Arm64EntryMemory.field frontier CC.Mptr memory (.Vptr entryBlock 0) Arm64Program._cells =
      some (.Vptr cellsTable 0) := by
    simp only [Arm64EntryMemory.field,(fields entryBlock).1,bind,Option.bind_some]
    exact loadPtr entryBelow cellsRoot
  have tags : Arm64EntryMemory.field frontier CC.Mptr memory (.Vptr entryBlock 0) Arm64Program._tag_cells =
      some (.Vptr tagTable 0) := by
    simp only [Arm64EntryMemory.field,(fields entryBlock).2,bind,Option.bind_some]
    exact loadPtr entryBelow tagRoot
  have cell : Arm64EntryMemory.load frontier CC.Mptr memory
      (CC.Val.offsetPtr (.Vptr cellsTable 0) (CC.Integers.Ptrofs.repr (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * 19))) =
      some (.Vptr regCell 0) := by
    rw [sizeofPtr]
    exact loadPtr cellsBelow f.cellsSlot
  have tag : Arm64EntryMemory.load frontier CC.Mptr memory
      (CC.Val.offsetPtr (.Vptr tagTable 0) (CC.Integers.Ptrofs.repr (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * 19))) =
      some (.Vptr tagCell 0) := by
    rw [sizeofPtr]
    exact loadPtr tagsBelow f.tagSlot
  have value : Arm64EntryMemory.load frontier .Mint64 memory (.Vptr regCell 0) = some (.Vptr ctx ofs) :=
    loadPtr regBelow f.stored
  have kind : Arm64EntryMemory.load frontier .Mint8unsigned memory (.Vptr tagCell 0) = some (.Vint 1) :=
    loadPtr tagCellBelow f.tag
  unfold Arm64EntryMemory.gpr
  simp only [cells,tags,bind,Option.bind_some,pure]
  change ((Arm64EntryMemory.load frontier CC.Mptr memory
      (CC.Val.offsetPtr (.Vptr cellsTable 0) (CC.Integers.Ptrofs.repr (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * 19)))).bind
    fun cell => (Arm64EntryMemory.load frontier CC.Mptr memory
      (CC.Val.offsetPtr (.Vptr tagTable 0) (CC.Integers.Ptrofs.repr (CC.sizeof Arm64EntryMemory.composites (CC.tptr CC.tvoid) * 19)))).bind
    fun tag => (Arm64EntryMemory.load frontier CC.Chunk.Mint64 memory cell).bind fun value =>
      (Arm64EntryMemory.load frontier CC.Chunk.Mint8unsigned memory tag).bind fun kind => some (value, kind)) = _
  rw [cell,tag]
  simp only [Option.bind_some,value,kind]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpTie
