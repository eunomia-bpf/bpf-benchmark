import KProgFormal.ClightRefinement.X86CallFrameEntry
import Std.Tactic.BVDecide
open KProgFormal.ClightRefinement
theorem cells_bound (sp : BitVec 64) : ((if CC.Integers.Int64.cmp .Cle sp (18446744073709551568#64) then (0#64) else if CC.Integers.Int64.cmp .Cge sp (0#64) then (6#64) else CC.Integers.Int64.divu (sp + 48 + 7) 8)).ult (7#64) = true := by
  simp only [CC.Integers.Int64.cmp, CC.Integers.MI.cmp,
    CC.Integers.MI.lt, CC.Integers.Int64.divu, CC.Integers.MI.divu]
  by_cases low : (!(18446744073709551568#64).slt sp) = true <;>
    by_cases high : (!sp.slt (0#64)) = true
  all_goals simp [low, high]
  all_goals try decide +kernel
  all_goals simp [BitVec.slt, BitVec.toInt] at low high
  all_goals simp [BitVec.ult, BitVec.toNat_udiv, BitVec.toNat_add]
  all_goals omega

#print axioms cells_bound
