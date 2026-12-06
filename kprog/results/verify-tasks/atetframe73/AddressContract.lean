import KProgFormal.ClightRefinement.Arm64Registers

namespace TetragonAddressContract

open KProgFormal.ClightRefinement

def boundOrigin (base : BitVec 64) : Arm64Registers.PointerOrigins :=
  fun _ => some base

-- The current representation relation permits either numeric block origin.
theorem arbitrary_origin (base : BitVec 64) (block : CC.Block)
    (offset : CC.Integers.Ptrofs) :
    Arm64Registers.ValueRep (boundOrigin base) (.Vptr block offset)
      (base + offset.setWidth 64) := by
  exact ⟨base, rfl, rfl⟩

-- These are witnesses for the representation relation, not kernel allocations.
theorem two_origin_bits (block : CC.Block) :
    Arm64Registers.ValueRep (boundOrigin 0x100000000) (.Vptr block 152)
      (0x100000000 + 152) ∧
    Arm64Registers.ValueRep (boundOrigin 0xffff000000000000) (.Vptr block 152)
      (0xffff000000000000 + 152) ∧
    ((0x100000000 + 152 : BitVec 64).getLsbD 63 = false) ∧
    ((0xffff000000000000 + 152 : BitVec 64).getLsbD 63 = true) := by
  exact ⟨arbitrary_origin _ _ _, arbitrary_origin _ _ _, by decide, by decide⟩

end TetragonAddressContract

namespace TetragonAddressContract

-- MAP_VALUE is tag 6; the native materializer preserves the supplied bits.
theorem map_materialize (origins : KProgFormal.Reference.Provenance.AArch64.Origins)
    (word : BitVec 64) :
    KProgFormal.Reference.Provenance.AArch64.materialize origins word 6 = word := by
  rfl

end TetragonAddressContract
