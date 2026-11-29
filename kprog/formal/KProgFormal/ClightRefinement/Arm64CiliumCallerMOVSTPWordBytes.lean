import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPSource
import KProgFormal.ClightRefinement.Arm64CiliumCallerWordBytes

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWordBytes
open Arm64CiliumCallerHeaderTailValues (Storage)

private theorem cell {before after : CC.Mem} {block : CC.Block} {offset : Int} {value : BitVec 64}
    (stored : CC.Mem.store .Mint64 before block offset (.Vlong value) = some after) (i : Fin 8) :
    CC.ZMap.get (offset+(i.val : Int)) (CC.PMap.get block after.contents) =
      .Byte (BitVec.extractLsb' (i.val*8) 8 value) := by
  rw [CC.Mem.store_contents stored,CC.PMap.gss]
  have h := CC.Mem.setN_inside (CC.encodeVal .Mint64 (.Vlong value)) offset
    (CC.PMap.get block before.contents) i.val (by rw [CC.length_encodeVal,show CC.sizeChunkNat .Mint64 = 8 by decide];exact i.isLt)
  simpa only [Int.zero_add] using h.trans (Arm64CiliumCallerWordBytes.encoded_byte value i)

private theorem byte_valid {before after : CC.Mem} {block : CC.Block} {offset : Int} {value : BitVec 64}
    (stored : CC.Mem.store .Mint64 before block offset (.Vlong value) = some after) (i : Fin 8) :
    CC.Mem.validAccess after .Mint8unsigned block (offset+(i.val : Int)) .Readable = true := by
  have valid := CC.Mem.store_valid_access stored
  have range : CC.Mem.rangePerm before block offset (offset+8) .Cur .Writable = true := by
    simpa only [CC.Mem.validAccess,CC.sizeChunk,Int.zero_add,Bool.and_eq_true] using (Bool.and_eq_true_iff.mp valid).1
  have readable := CC.Mem.rangePerm_store stored block offset (offset+8) .Cur .Readable
    (CC.Mem.rangePerm_implies range (by decide : CC.permOrder .Writable .Readable = true))
  have one : CC.Mem.rangePerm after block (offset+(i.val : Int)) ((offset+(i.val : Int))+1) .Cur .Readable = true := by
    apply CC.Mem.rangePerm_intro
    intro o lo hi
    apply CC.Mem.rangePerm_perm after block offset (offset+8) .Cur .Readable readable o <;> omega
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
theorem load {before after : CC.Mem} {block : CC.Block} {offset : Int} {value : BitVec 64}
    (stored : CC.Mem.store .Mint64 before block offset (.Vlong value) = some after) (i : Fin 8) :
    CC.Mem.load .Mint8unsigned after block (offset+(i.val : Int)) =
      some (.Vint ((BitVec.extractLsb' (i.val*8) 8 value).setWidth 32)) := by
  unfold CC.Mem.load
  rw [byte_valid stored i,ite_eq_left rfl]
  change some (CC.decodeVal .Mint8unsigned [CC.ZMap.get (offset+(i.val : Int)) (CC.PMap.get block after.contents)]) = _
  rw [cell stored i,decode_byte]

/-- Derive the bytes of both actual STP stores, with the intervening tag
RMWs and the disjoint write to the same stack block explicitly framed. -/
theorem bytes {m before : CC.Mem} {header : Storage m} {low high original : BitVec 64}
    (firstWord : Arm64CiliumCallerMOVSTPWriterWord20.Store (before := before) header low)
    (firstTag : Arm64CiliumCallerMOVSTPWriterTag20.Store (before := firstWord.after) header original)
    (secondWord : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := firstTag.after) header high)
    (secondTag : Arm64CiliumCallerMOVSTPWriterTag19.Store (before := secondWord.after) header
      (Arm64CiliumCallerMOVSTPWriterTag20.updated original)) (i : Fin 8) :
    CC.Mem.load .Mint8unsigned secondTag.after (header.block 0) (16+(i.val : Int)) =
      some (.Vint ((low.extractLsb' (i.val*8) 8).setWidth 32)) ∧
    CC.Mem.load .Mint8unsigned secondTag.after (header.block 0) (24+(i.val : Int)) =
      some (.Vint ((high.extractLsb' (i.val*8) 8).setWidth 32)) := by
  constructor
  · rw [Arm64CiliumCallerMOVSTPWriterTag19.bound_frame secondTag (header.binding 0)
      (by decide +kernel) .Mint8unsigned (16+(i.val : Int)),
      Arm64CiliumCallerMOVSTPWriterWord19.disjoint_frame secondWord .Mint8unsigned (16+(i.val : Int))
        (.inl (by have := i.isLt;change 16+(i.val : Int)+1 ≤ 24;omega)),
      Arm64CiliumCallerMOVSTPWriterTag20.bound_frame firstTag (header.binding 0)
        (by decide +kernel) .Mint8unsigned (16+(i.val : Int))]
    exact load firstWord.stored i
  · rw [Arm64CiliumCallerMOVSTPWriterTag19.bound_frame secondTag (header.binding 0)
      (by decide +kernel) .Mint8unsigned (24+(i.val : Int))]
    exact load secondWord.stored i

/-- The first sixteen stack bytes retain even undefined or refused loads. -/
theorem outside {m before : CC.Mem} {header : Storage m} {low high original : BitVec 64}
    (firstWord : Arm64CiliumCallerMOVSTPWriterWord20.Store (before := before) header low)
    (firstTag : Arm64CiliumCallerMOVSTPWriterTag20.Store (before := firstWord.after) header original)
    (secondWord : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := firstTag.after) header high)
    (secondTag : Arm64CiliumCallerMOVSTPWriterTag19.Store (before := secondWord.after) header
      (Arm64CiliumCallerMOVSTPWriterTag20.updated original)) (i : Fin 16) :
    CC.Mem.load .Mint8unsigned secondTag.after (header.block 0) (i.val : Int) =
      CC.Mem.load .Mint8unsigned before (header.block 0) (i.val : Int) := by
  rw [Arm64CiliumCallerMOVSTPWriterTag19.bound_frame secondTag (header.binding 0)
      (by decide +kernel) .Mint8unsigned (i.val : Int),
    Arm64CiliumCallerMOVSTPWriterWord19.disjoint_frame secondWord .Mint8unsigned (i.val : Int)
      (.inl (by have := i.isLt;change (i.val : Int)+1 ≤ 24;omega)),
    Arm64CiliumCallerMOVSTPWriterTag20.bound_frame firstTag (header.binding 0)
      (by decide +kernel) .Mint8unsigned (i.val : Int)]
  exact Arm64CiliumCallerMOVSTPWriterWord20.disjoint_frame firstWord .Mint8unsigned (i.val : Int)
    (.inl (by have := i.isLt;change (i.val : Int)+1 ≤ 16;omega))

theorem access {m before : CC.Mem} {header : Storage m} {low high original : BitVec 64}
    (firstWord : Arm64CiliumCallerMOVSTPWriterWord20.Store (before := before) header low)
    (firstTag : Arm64CiliumCallerMOVSTPWriterTag20.Store (before := firstWord.after) header original)
    (secondWord : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := firstTag.after) header high)
    (secondTag : Arm64CiliumCallerMOVSTPWriterTag19.Store (before := secondWord.after) header
      (Arm64CiliumCallerMOVSTPWriterTag20.updated original)) :
    secondTag.after.access = before.access :=
  secondTag.access.trans (secondWord.access.trans (firstTag.access.trans firstWord.access))

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWordBytes
