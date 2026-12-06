import Std.Tactic.BVDecide

namespace ConfiguredArm64Range

-- Address-space bounds supplied by an untagged 48-bit target binding.
-- The theorem does not infer a target configuration from a request's BTF.
theorem configured_range_predicates (heap displacement : BitVec 64)
    (lower : 0xffff000000000000 ≤ heap)
    (upper : heap ≤ 0xffffffffc0000000)
    (offset : displacement ≤ 6299) :
    (heap + displacement).getLsbD 63 = true ∧
    (heap + displacement).extractLsb' 56 8 = 255 ∧
    heap ≤ heap + displacement := by
  bv_decide

-- The per-CPU inverse coordinate retains the actual allocated unit address.
theorem lookup_unit_address (chunk boot static unit offset : BitVec 64) :
    ((chunk + offset - boot + static) + (boot - static + unit)) =
      chunk + unit + offset := by
  bv_decide

-- ADDS at P0x2fdc adds eight after the preceding bounded displacement.
-- Its full-address N/Z/C/V, PL and TBZ63 are therefore all fixed by this range.
theorem configured_adds_flags (heap displacement : BitVec 64)
    (lower : 0xffff000000000000 ≤ heap)
    (upper : heap ≤ 0xffffffffc0000000)
    (offset : displacement ≤ 6291) :
    let before := heap + displacement
    let after := before + 8
    after.getLsbD 63 = true ∧ after ≠ 0 ∧
    before ≤ before + 8 ∧
    before.getLsbD 63 = true ∧
    after.extractLsb' 63 1 = 1 := by
  dsimp only
  bv_decide

-- An untagged address-space premise is necessary. A software tag replaces it.
theorem tagging_changes_high_predicate :
    (0x00ff000000000098 : BitVec 64).getLsbD 63 = false ∧
    (0xffff000000000098 : BitVec 64).getLsbD 63 = true := by
  decide

-- Allocator-region premise before coordinate conversion: the allocated CPU
-- unit and object offset stay within the configured virtual region.
theorem configured_percpu_result (chunk boot static unit offset : BitVec 64)
    (lower : 0xffff000000000000 ≤ chunk)
    (upper : chunk ≤ 0xffffffffc0000000)
    (unit_fits : unit ≤ 0xffffffffc0000000 - chunk)
    (offset_fits : offset ≤ 0xffffffffc0000000 - (chunk + unit)) :
    let result := (chunk + offset - boot + static) + (boot - static + unit)
    0xffff000000000000 ≤ result ∧ result ≤ 0xffffffffc0000000 ∧
    result.extractLsb' 56 8 = 255 := by
  dsimp only
  bv_decide

-- An unchanged pointer cell transports the full word, rather than its offset.
-- The actual program's write sets must establish the unchanged-cell premise.
theorem exact_spill_reload (memory : Nat → BitVec 64) (slot : Nat)
    (value : BitVec 64) :
    (fun location => if location = slot then value else memory location) slot = value := by
  simp

end ConfiguredArm64Range
