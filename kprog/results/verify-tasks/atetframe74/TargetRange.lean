import Std.Tactic.BVDecide

namespace TetragonTargetRange

-- The percpu coordinate conversion and its inverse preserve the supplied
-- chunk word, including its top byte. This is an arithmetic identity only.
theorem percpu_coordinates (chunk boot static cpu offset : BitVec 64) :
    ((chunk + offset - boot + static) + (boot - static + cpu)) =
      chunk + cpu + offset := by
  bv_decide

-- A target binding in this interval would suffice for the measured branch.
-- No theorem here asserts that a native invocation supplies this binding.
theorem high_bit_from_bound (base offset : BitVec 64)
    (lower : 0x8000000000000000 ≤ base)
    (upper : base ≤ 0xffffffffffff9be0)
    (displacement : offset ≤ 6299) :
    (base + offset).getLsbD 63 = true := by
  bv_decide

-- TTBR1 selection and full-object nonwrapping do not fix bit63 when a
-- software tag is supplied. These words are representation witnesses.
theorem tag_changes_predicate :
    (0x00ff800000000098 : BitVec 64).getLsbD 55 = true ∧
    (0x80ff800000000098 : BitVec 64).getLsbD 55 = true ∧
    (0x00ff800000000098 : BitVec 64).getLsbD 63 = false ∧
    (0x80ff800000000098 : BitVec 64).getLsbD 63 = true := by
  decide

end TetragonTargetRange
