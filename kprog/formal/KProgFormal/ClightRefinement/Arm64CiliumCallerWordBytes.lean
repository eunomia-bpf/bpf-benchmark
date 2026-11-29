import KProgFormal.ClightRefinement.Arm64CiliumCallerFirstSTRPair

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerWordBytes

/-- Little-endian scalar encoding, not a memory or instruction interpreter. -/
def bytes : Nat → BitVec 64 → List (BitVec 8)
  | 0,_ => []
  | n+1,value => value.setWidth 8 :: bytes n (value >>> 8)
private theorem byte_repr (value : BitVec 64) :
    CC.Integers.Byte.repr (CC.Integers.Int64.unsigned value) = value.setWidth 8 := by
  change BitVec.ofInt 8 (value.toNat : Int) = value.setWidth 8
  rw [BitVec.ofInt_natCast]
  apply BitVec.eq_of_toNat_eq
  simp
private theorem unsigned_shift (value : BitVec 64) :
    CC.Integers.Int64.unsigned (value >>> 8) = CC.Integers.Int64.unsigned value / 256 := by
  change (((value >>> 8).toNat : Int)) = (value.toNat : Int) / 256
  rw [BitVec.toNat_ushiftRight,Nat.shiftRight_eq_div_pow]
  rfl
private theorem list_encoding (n : Nat) (value : BitVec 64) :
    CC.bytesOfInt n (CC.Integers.Int64.unsigned value) = bytes n value := by
  induction n generalizing value with
  | zero => rfl
  | succ n ih => rw [CC.bytesOfInt,byte_repr,← unsigned_shift,ih];rfl
private theorem length_bytes (n : Nat) (value : BitVec 64) : (bytes n value).length = n := by
  induction n generalizing value with
  | zero => rfl
  | succ n ih => simp only [bytes,List.length_cons,ih]
private theorem byte_at (n : Nat) (value : BitVec 64) (i : Nat) (hi : i < n) :
    (bytes n value)[i]! = BitVec.extractLsb' (i*8) 8 value := by
  suffices shifted : (bytes n value)[i]! = (value >>> (i*8)).setWidth 8 by
    exact shifted.trans BitVec.setWidth_ushiftRight_eq_extractLsb
  induction n generalizing value i with
  | zero => omega
  | succ n ih =>
    cases i with
    | zero => simp only [bytes,List.getElem!_cons_zero,Nat.zero_mul,BitVec.ushiftRight_zero]
    | succ i =>
      rw [bytes,List.getElem!_cons_succ,ih (value >>> 8) i (by omega)]
      rw [← BitVec.shiftRight_add]
      congr 2
      omega

theorem encoded (value : BitVec 64) :
    CC.encodeVal .Mint64 (.Vlong value) = (bytes 8 value).map CC.MemVal.Byte := by
  change (CC.bytesOfInt 8 (CC.Integers.Int64.unsigned value)).map CC.MemVal.Byte = _
  rw [list_encoding]
theorem encoded_byte (value : BitVec 64) (i : Fin 8) :
    (CC.encodeVal .Mint64 (.Vlong value))[i.val]! =
      .Byte (BitVec.extractLsb' (i.val*8) 8 value) := by
  rw [encoded]
  have hi : i.val < (bytes 8 value).length := by rw [length_bytes];exact i.isLt
  have hm : i.val < ((bytes 8 value).map CC.MemVal.Byte).length := by simpa only [List.length_map] using hi
  rw [getElem!_pos ((bytes 8 value).map CC.MemVal.Byte) i.val hm,List.getElem_map]
  have h := byte_at 8 value i.val i.isLt
  rw [getElem!_pos (bytes 8 value) i.val hi] at h
  exact congrArg CC.MemVal.Byte h

private theorem cell {before after : CC.Mem} {block : CC.Block} {value : BitVec 64}
    (stored : CC.Mem.store .Mint64 before block 0 (.Vlong value) = some after) (i : Fin 8) :
    CC.ZMap.get (i.val : Int) (CC.PMap.get block after.contents) =
      .Byte (BitVec.extractLsb' (i.val*8) 8 value) := by
  rw [CC.Mem.store_contents stored,CC.PMap.gss]
  have h := CC.Mem.setN_inside (CC.encodeVal .Mint64 (.Vlong value)) 0
    (CC.PMap.get block before.contents) i.val (by rw [CC.length_encodeVal,show CC.sizeChunkNat .Mint64 = 8 by decide];exact i.isLt)
  simpa only [Int.zero_add] using h.trans (encoded_byte value i)

private theorem byte_valid {before after : CC.Mem} {block : CC.Block} {value : BitVec 64}
    (stored : CC.Mem.store .Mint64 before block 0 (.Vlong value) = some after) (i : Fin 8) :
    CC.Mem.validAccess after .Mint8unsigned block (i.val : Int) .Readable = true := by
  have valid := CC.Mem.store_valid_access stored
  have range : CC.Mem.rangePerm before block 0 8 .Cur .Writable = true := by
    simpa only [CC.Mem.validAccess,CC.sizeChunk,Int.zero_add,Bool.and_eq_true] using (Bool.and_eq_true_iff.mp valid).1
  have readable := CC.Mem.rangePerm_store stored block 0 8 .Cur .Readable
    (CC.Mem.rangePerm_implies range (by decide : CC.permOrder .Writable .Readable = true))
  have one : CC.Mem.rangePerm after block (i.val : Int) ((i.val : Int)+1) .Cur .Readable = true := by
    apply CC.Mem.rangePerm_intro
    intro o lo hi
    apply CC.Mem.rangePerm_perm after block 0 8 .Cur .Readable readable o <;> omega
  simpa only [CC.Mem.validAccess,CC.sizeChunk,CC.alignChunk,Int.emod_one,beq_self_eq_true,Bool.and_true] using one

private theorem decode_byte (value : BitVec 8) :
    CC.decodeVal .Mint8unsigned [.Byte value] = .Vint (value.setWidth 32) := by
  simp only [CC.decodeVal,CC.projBytes,Option.map,CC.decodeInt,CC.revIfBe,CC.Archi.big_endian,
    Bool.false_eq_true,ite_false,CC.intOfBytes,List.reverse_cons,List.reverse_nil,List.nil_append,
    Int.zero_mul,Int.add_zero]
  change CC.Val.Vint (CC.Integers.MI.zero_ext 8 (BitVec.ofInt 32 (value.toNat : Int))) = _
  rw [BitVec.ofInt_natCast]
  apply congrArg CC.Val.Vint
  apply BitVec.eq_of_toNat_eq
  rw [CC.toNat_zero_ext_8]
  have bound : value.toNat < 256 := value.isLt
  simp only [BitVec.toNat_ofNat,BitVec.toNat_setWidth]
  rw [Nat.mod_eq_of_lt (by omega : value.toNat < 2^32),Nat.mod_eq_of_lt bound]

/-- Every overwritten byte is derived from the actual Mint64 store, including
its permission proof. No successful byte load is supplied as a premise. -/
theorem load {before after : CC.Mem} {block : CC.Block} {value : BitVec 64}
    (stored : CC.Mem.store .Mint64 before block 0 (.Vlong value) = some after) (i : Fin 8) :
    CC.Mem.load .Mint8unsigned after block (i.val : Int) =
      some (.Vint ((BitVec.extractLsb' (i.val*8) 8 value).setWidth 32)) := by
  unfold CC.Mem.load
  rw [byte_valid stored i,ite_eq_left rfl]
  change some (CC.decodeVal .Mint8unsigned [CC.ZMap.get (i.val : Int) (CC.PMap.get block after.contents)]) = _
  rw [cell stored i,decode_byte]

/-- The remaining24 stack bytes retain their exact old observations, including
undefined bytes and refused loads. -/
theorem tail {before after : CC.Mem} {block : CC.Block} {value : BitVec 64}
    (stored : CC.Mem.store .Mint64 before block 0 (.Vlong value) = some after) (i : Fin 24) :
    CC.Mem.load .Mint8unsigned after block (8+(i.val : Int)) =
      CC.Mem.load .Mint8unsigned before block (8+(i.val : Int)) :=
  CC.Mem.load_store_other stored .Mint8unsigned block (8+(i.val : Int)) (.inr (.inr (by
    change (0 : Int)+8 ≤ 8+(i.val : Int)
    omega)))

end KProgFormal.ClightRefinement.Arm64CiliumCallerWordBytes
