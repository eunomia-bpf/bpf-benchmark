import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpOverlap
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteMemory
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContext

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddress

/-- The actual context register X19 (pointer with the context tag 1) and the
current complete input relation derive the physical native X19 as the origin of
the context block plus the pointer offset. Tag 1 is materialized unchanged. -/
theorem base {labels addresses origins frontier memory entry ctx ofs address}
    (s : Reference.AArch64.State)
    (h : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val) frontier memory entry s)
    (read19 : Arm64EntryMemory.gpr frontier memory entry 19 = some (.Vptr ctx ofs,.Vint 1))
    (binding : addresses ctx = some address) :
    Reference.AArch64.gpr s 19 = address + ofs.setWidth 64 := by
  obtain ⟨value,raw,tag,read,bits,coordinate⟩ := h.gpr 19
  have same : (CC.Val.Vptr ctx ofs,CC.Val.Vint 1) = (value,.Vint (tag.setWidth 32)) :=
    Option.some.inj (read19.symm.trans read)
  have valueEq : CC.Val.Vptr ctx ofs = value := congrArg Prod.fst same
  have tagEq := CC.Val.Vint.inj (congrArg Prod.snd same)
  subst value
  have narrow := congrArg (fun word : BitVec 32 => word.setWidth 8) tagEq
  have actualTag : tag = 1#8 := by
    have e := narrow.symm
    simp only [BitVec.setWidth_setWidth_of_le _ (by decide : 8 ≤ 32),BitVec.setWidth_eq] at e
    exact e.trans (by decide)
  have actualValue : Arm64Registers.ValueRep addresses (.Vptr ctx ofs) (address + ofs.setWidth 64) :=
    ⟨address,binding,rfl⟩
  have actualRaw := Arm64Registers.valueRep_unique bits actualValue
  rw [actualTag,actualRaw] at coordinate
  simpa [Arm64CodeRegisters.Coordinate,Reference.Provenance.AArch64.materialize] using coordinate

/-- The invocation Region of the 16 context bytes at the X19 pointer plus read
permission of the source range of both 8-byte reads derives the native 16-byte
read permission the LDP X9,X8,[X19] needs. -/
theorem permitted {before : CC.Mem} {ctx : CC.Block} {ofs : Int}
    (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64)
    (region : Arm64CiliumCallerNativeMemory.Region before (Arm64CiliumCallerConfigByteMemory.view s profile) ctx ofs address 16)
    (low : CC.Mem.validAccess before .Mint64 ctx ofs .Readable = true)
    (high : CC.Mem.validAccess before .Mint64 ctx (ofs+8) .Readable = true) :
    MemoryMode.permitted profile.readable address 16 = true := by
  have lowRange := (by simpa only [CC.Mem.validAccess,Bool.and_eq_true] using low :
    CC.Mem.rangePerm before ctx ofs (ofs+CC.sizeChunk .Mint64) .Cur .Readable = true ∧ _).1
  have highRange := (by simpa only [CC.Mem.validAccess,Bool.and_eq_true] using high :
    CC.Mem.rangePerm before ctx (ofs+8) (ofs+8+CC.sizeChunk .Mint64) .Cur .Readable = true ∧ _).1
  have h8 : CC.sizeChunk .Mint64 = 8 := rfl
  rw [h8] at lowRange highRange
  simp only [MemoryMode.permitted,List.all_eq_true,List.mem_range]
  intro i hi
  have binding := region.readable ⟨i,hi⟩
  change profile.readable (address + BitVec.ofNat 64 i) = _ at binding
  rw [binding]
  by_cases first : i < 8
  · exact CC.Mem.rangePerm_perm before ctx ofs (ofs+8) .Cur .Readable lowRange
      (ofs+(i : Int)) (by omega) (by omega)
  · have := CC.Mem.rangePerm_perm before ctx (ofs+8) (ofs+8+8) .Cur .Readable highRange
      (ofs+(i : Int)) (by omega) (by omega)
    exact this

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddress
