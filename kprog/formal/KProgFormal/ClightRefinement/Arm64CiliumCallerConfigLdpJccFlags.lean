import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpJccRun
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigBhi
import KProgFormal.ClightRefinement.Arm64CompareFlagBytes

set_option Elab.async false
set_option linter.unusedSimpArgs false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpJccFlags
open Arm64CiliumCallerConfigLdpCmpFlags (left right result sign)
open Arm64Compare.Stores (value)
open Arm64Compare.FlagBytes (bits)

private theorem eq_byte (x y : BitVec 64) :
    CC.Val.ofBool (CC.Integers.Int64.cmpu .Ceq x y) =
      .Vint ((if x=y then 1#1 else 0#1).setWidth 32) := by
  change CC.Val.ofBool (x == y) = _
  by_cases same : x=y <;>
    simp [same,CC.Val.ofBool,CC.Val.Vtrue,CC.Val.Vfalse,
      CC.Integers.Int.one,CC.Integers.Int.zero,CC.Integers.MI.one,CC.Integers.MI.zero]

private theorem ne_byte (x : BitVec 64) :
    CC.Val.ofBool (CC.Integers.Int64.cmpu .Cne x 0) =
      .Vint ((if x ≠ 0 then 1#1 else 0#1).setWidth 32) := by
  change CC.Val.ofBool (!(x == 0)) = _
  by_cases same : x=0#64 <;>
    simp [same,CC.Val.ofBool,CC.Val.Vtrue,CC.Val.Vfalse,
      CC.Integers.Int.one,CC.Integers.Int.zero,CC.Integers.MI.one,CC.Integers.MI.zero]

private theorem ge_byte (x y : BitVec 64) :
    CC.Val.ofBool (CC.Integers.Int64.cmpu .Cge x y) =
      .Vint ((if x.toNat < y.toNat then 0#1 else 1#1).setWidth 32) := by
  change CC.Val.ofBool (!decide (x.toNat < y.toNat)) = _
  by_cases less : x.toNat < y.toNat <;>
    simp [less,CC.Val.ofBool,CC.Val.Vtrue,CC.Val.Vfalse,
      CC.Integers.Int.one,CC.Integers.Int.zero,CC.Integers.MI.one,CC.Integers.MI.zero]

private theorem four_cases : ∀ i : Fin 4, i=0 ∨ i=1 ∨ i=2 ∨ i=3 := by decide +kernel

/-- The flag byte values stored by the original flag stores of the compare of `x` and `y` are the one-bit
flags of the imported native subtraction update, zero-extended to the byte value. -/
theorem stored_value (x y : BitVec 64) (i : Fin 4) :
    value (left x) (right y) (result x y) sign i = .Vint ((bits x y i).setWidth 32) := by
  have mask : Arm64CiliumCallerConfigLdpCmpFlags.mask = BitVec.allOnes 64 := by decide +kernel
  have normalized : value (left x) (right y) (result x y) sign i =
      value x y (x-y) (9223372036854775808#64) i := by
    simp only [Arm64CiliumCallerConfigLdpCmpFlags.left,Arm64CiliumCallerConfigLdpCmpFlags.right,
      Arm64CiliumCallerConfigLdpCmpFlags.result,Arm64CiliumCallerConfigLdpCmpFlags.sign,mask,BitVec.and_allOnes]
    rfl
  rw [normalized]
  rcases four_cases i with rfl|rfl|rfl|rfl
  · change CC.Val.ofBool (CC.Integers.Int64.cmpu .Ceq x y) =
      .Vint (((AddWithCarry x (~~~y) (1#1)).snd.z).setWidth 32)
    rw [Arm64Compare.FlagArithmetic.zero]
    exact eq_byte x y
  · change CC.Val.ofBool (CC.Integers.Int64.cmpu .Cne ((x-y) &&& (9223372036854775808#64)) 0) =
      .Vint (((AddWithCarry x (~~~y) (1#1)).snd.n).setWidth 32)
    rw [Arm64Compare.FlagArithmetic.negative_mask]
    exact ne_byte _
  · change CC.Val.ofBool (CC.Integers.Int64.cmpu .Cge x y) =
      .Vint (((AddWithCarry x (~~~y) (1#1)).snd.c).setWidth 32)
    rw [Arm64Compare.FlagArithmetic.carry]
    exact ge_byte x y
  · change CC.Val.ofBool (CC.Integers.Int64.cmpu .Cne
      (((x ^^^ y) &&& (x ^^^ (x-y))) &&& (9223372036854775808#64)) 0) =
      .Vint (((AddWithCarry x (~~~y) (1#1)).snd.v).setWidth 32)
    rw [Arm64Compare.FlagArithmetic.overflow_mask]
    exact ne_byte _

def flag (i : Fin 4) : PFlag := [.Z,.N,.C,.V][i]

/-- The flag bits of the native CMP X12,X8 post state are those of the subtraction of the registers. -/
theorem native_bits (s : Reference.AArch64.State) (i : Fin 4) :
    read_flag (flag i) (Arm64CiliumCallerNativeConfigCmp.after s).machine =
      bits (Reference.AArch64.gpr s 12) (Reference.AArch64.gpr s 8) i := by
  rcases four_cases i with rfl|rfl|rfl|rfl
  · change read_flag .Z (Arm64CiliumCallerNativeConfigCmp.after s).machine =
      (AddWithCarry (Reference.AArch64.gpr s 12) (~~~Reference.AArch64.gpr s 8) (1#1)).snd.z
    simp [Arm64CiliumCallerNativeConfigCmp.after,write_pstate,read_flag,write_pc,r_of_w_same,r_of_w_different]
  · change read_flag .N (Arm64CiliumCallerNativeConfigCmp.after s).machine =
      (AddWithCarry (Reference.AArch64.gpr s 12) (~~~Reference.AArch64.gpr s 8) (1#1)).snd.n
    simp [Arm64CiliumCallerNativeConfigCmp.after,write_pstate,read_flag,write_pc,r_of_w_same,r_of_w_different]
  · change read_flag .C (Arm64CiliumCallerNativeConfigCmp.after s).machine =
      (AddWithCarry (Reference.AArch64.gpr s 12) (~~~Reference.AArch64.gpr s 8) (1#1)).snd.c
    simp [Arm64CiliumCallerNativeConfigCmp.after,write_pstate,read_flag,write_pc,r_of_w_same,r_of_w_different]
  · change read_flag .V (Arm64CiliumCallerNativeConfigCmp.after s).machine =
      (AddWithCarry (Reference.AArch64.gpr s 12) (~~~Reference.AArch64.gpr s 8) (1#1)).snd.v
    simp [Arm64CiliumCallerNativeConfigCmp.after,write_pstate,read_flag,write_pc,r_of_w_same,r_of_w_different]

private theorem bit_byte (b : BitVec 1) :
    CC.Val.loadResult .Mint8unsigned (.Vint (b.setWidth 32)) = .Vint (b.setWidth 32) := by
  rcases (by decide : ∀ b : BitVec 1, b = 0#1 ∨ b = 1#1) b with rfl|rfl <;> rfl

/-- After the four flag stores each flag cell holds the flag byte of its own store. -/
theorem cell_loads {m : CC.Mem} {bz bn bc bv : CC.Block} {x y : BitVec 64}
    (S : Arm64CiliumCallerConfigLdpCmpStores.FlagStores m bz bn bc bv
      (value (left x) (right y) (result x y) sign 0) (value (left x) (right y) (result x y) sign 1)
      (value (left x) (right y) (result x y) sign 2) (value (left x) (right y) (result x y) sign 3))
    (zn : bz ≠ bn) (zc : bz ≠ bc) (zv : bz ≠ bv) (nc : bn ≠ bc) (nv : bn ≠ bv) (cv : bc ≠ bv) :
    CC.Mem.load .Mint8unsigned S.after bz 0 = some (.Vint ((bits x y 0).setWidth 32)) ∧
    CC.Mem.load .Mint8unsigned S.after bn 0 = some (.Vint ((bits x y 1).setWidth 32)) ∧
    CC.Mem.load .Mint8unsigned S.after bc 0 = some (.Vint ((bits x y 2).setWidth 32)) ∧
    CC.Mem.load .Mint8unsigned S.after bv 0 = some (.Vint ((bits x y 3).setWidth 32)) := by
  have conv : ∀ i : Fin 4, CC.Val.loadResult .Mint8unsigned (value (left x) (right y) (result x y) sign i) =
      .Vint ((bits x y i).setWidth 32) := fun i =>
    (congrArg (CC.Val.loadResult .Mint8unsigned) (stored_value x y i)).trans (bit_byte _)
  have l0 : CC.Mem.load .Mint8unsigned S.m1 bz 0 = some (.Vint ((bits x y 0).setWidth 32)) :=
    (CC.Mem.load_store_same S.z).trans (congrArg some (conv 0))
  have l1 : CC.Mem.load .Mint8unsigned S.m2 bn 0 = some (.Vint ((bits x y 1).setWidth 32)) :=
    (CC.Mem.load_store_same S.n).trans (congrArg some (conv 1))
  have l2 : CC.Mem.load .Mint8unsigned S.m3 bc 0 = some (.Vint ((bits x y 2).setWidth 32)) :=
    (CC.Mem.load_store_same S.c).trans (congrArg some (conv 2))
  have l3 : CC.Mem.load .Mint8unsigned S.after bv 0 = some (.Vint ((bits x y 3).setWidth 32)) :=
    (CC.Mem.load_store_same S.v).trans (congrArg some (conv 3))
  refine ⟨?_,?_,?_,?_⟩
  · exact ((CC.Mem.load_store_other S.v .Mint8unsigned bz 0 (.inl zv)).trans
      ((CC.Mem.load_store_other S.c .Mint8unsigned bz 0 (.inl zc)).trans
        (CC.Mem.load_store_other S.n .Mint8unsigned bz 0 (.inl zn)))).trans l0
  · exact ((CC.Mem.load_store_other S.v .Mint8unsigned bn 0 (.inl nv)).trans
      (CC.Mem.load_store_other S.c .Mint8unsigned bn 0 (.inl nc))).trans l1
  · exact (CC.Mem.load_store_other S.v .Mint8unsigned bc 0 (.inl cv)).trans l2
  · exact l3

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpJccFlags
