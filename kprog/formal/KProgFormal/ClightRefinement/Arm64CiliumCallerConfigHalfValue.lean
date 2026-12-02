import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfCopyRead
import KProgFormal.Reference.AArch64
import CCLib.MemdataLemmas

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfValue

/-- The original unsigned local decode is the little-endian halfword. -/
theorem decoded (lo hi : CC.Byte) :
    Arm64CiliumCallerConfigHalfCopyRead.widened lo hi = (hi ++ lo).setWidth 64 := by
  simp only [Arm64CiliumCallerConfigHalfCopyRead.widened,
    Arm64CiliumCallerConfigHalfCopyRead.word,CC.decodeInt,CC.revIfBe,
    CC.Archi.big_endian,Bool.false_eq_true,ite_false,CC.intOfBytes,Int.zero_mul,Int.add_zero]
  change CC.Cop.castIntLong .Unsigned
    (CC.Integers.MI.zero_ext 16 (BitVec.ofInt 32 ((lo.toNat : Int) + (hi.toNat : Int)*256))) = _
  have lowBound : lo.toNat < 256 := lo.isLt
  have highBound : hi.toNat < 256 := hi.isLt
  have bound : lo.toNat + hi.toNat*256 < 65536 := by omega
  rw [show (lo.toNat : Int) + (hi.toNat : Int)*256 = ((lo.toNat+hi.toNat*256 : Nat) : Int) by omega,
    BitVec.ofInt_natCast]
  apply BitVec.eq_of_toNat_eq
  simp only [CC.Cop.castIntLong,CC.Integers.Int64.repr,CC.Integers.Int.unsigned,
    CC.Integers.MI.repr,CC.Integers.MI.unsigned,BitVec.ofInt_natCast,
    BitVec.toNat_ofNat,CC.toNat_zero_ext_16,BitVec.toNat_setWidth,BitVec.toNat_append]
  rw [← Nat.shiftLeft_add_eq_or_of_lt lowBound hi.toNat,Nat.shiftLeft_eq]
  omega

/-- The width-two writer's real mask preserves that decoded halfword. -/
theorem masked (lo hi : CC.Byte) :
    Arm64CiliumCallerConfigHalfCopyRead.widened lo hi &&& BitVec.ofInt 64 65535 =
      Arm64CiliumCallerConfigHalfCopyRead.widened lo hi := by
  rw [decoded]
  change (hi ++ lo).setWidth 64 &&& (BitVec.allOnes 16).setWidth 64 = _
  rw [← BitVec.setWidth_and,BitVec.and_allOnes]

/-- Both actual native byte observations determine the same widened scalar. -/
theorem native (s : Reference.AArch64.State) (address : BitVec 64) (lo hi : CC.Byte)
    (low : read_mem address s.machine = lo)
    (high : read_mem (address+1#64) s.machine = hi) :
    Arm64CiliumCallerConfigHalfCopyRead.widened lo hi =
      (read_mem_bytes 2 address s.machine).setWidth 64 := by
  rw [decoded]
  simp only [read_mem_bytes,low,high,BitVec.cast_eq]
  congr 1
  apply BitVec.eq_of_toNat_eq
  simp only [BitVec.toNat_append,BitVec.toNat_ofNat,Nat.zero_mod,Nat.zero_shiftLeft,Nat.zero_or]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfValue
