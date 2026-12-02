import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkSource
import KProgFormal.ClightRefinement.Arm64CodeRegisters

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeCode

/-- Actual request1 cil_xdp_entry object words through its first continuation.
Archive/member/native/source hashes and all relocations accompany this data. -/
def words : Array (BitVec 32) := #[
  0xf81e0ffe#32,
  0xa9014ff4#32,
  0x90000008#32,
  0xaa0003f3#32,
  0xf9400108#32,
  0x39400109#32,
  0x34000249#32,
  0x3940010a#32,
  0xa9402269#32,
  0x9100392c#32,
  0xeb08019f#32,
  0x540000c8#32,
  0x7940192d#32,
  0x9100892b#32,
  0x710021bf#32,
  0xfa480162#32,
  0x54000909#32,
  0xb9000bff#32,
  0x90000000#32,
  0x910023e1#32,
  0xf9400000#32,
  0x94000000#32,
  0xb4000040#32,
  0xf900001f#32]

def word (i : Fin 24) : BitVec 32 := words[i.val]'(by simpa [words] using i.isLt)

theorem decodable : ∀ i : Fin 24,(decode_raw_inst (word i)).isSome = true := by decide +kernel

def instruction (i : Fin 24) : Reference.AArch64.Instruction where
  encoding := word i
  decoded := (decode_raw_inst (word i)).get (decodable i)
  valid := (Option.some_get (decodable i)).symm

/-- The exact five relocation sites inside this prefix are excluded from
raw-word fetch claims. In particular the object's BL0 is not a loaded target. -/
def unaffected (i : Fin 24) : Prop := i.val ≠ 2 ∧ i.val ≠ 4 ∧ i.val ≠ 18 ∧ i.val ≠ 20 ∧ i.val ≠ 21

def UnaffectedCode (origin : BitVec 64) (machine : ArmState) : Prop :=
  ∀ i : Fin 24,unaffected i →
    fetch_inst (origin+BitVec.ofNat 64 (4*i.val)) machine = some (word i)

/-- Source LINK token88 denotes the actual instruction at object offset0x58,
relative to the physical function origin. No identity label map is assumed. -/
def labels (origin : BitVec 64) : Arm64CodeRegisters.Labels :=
  fun token => if token = 88#64 then some (origin+88#64,instruction 22) else none

theorem source_token : Arm64CiliumCallerLink.token = 88#64 := rfl

theorem unresolved_link : (instruction 21).decoded =
    .BR (.Uncond_branch_imm {op := 1,imm26 := 0}) := by decide +kernel

theorem continuation (origin : BitVec 64) (s : Reference.AArch64.State)
    (code : UnaffectedCode origin s.machine) :
    Arm64CodeRegisters.CodeAt (labels origin) s Arm64CiliumCallerLink.token (origin+88#64) := by
  refine ⟨instruction 22,?_,?_⟩
  · simp only [labels,source_token,ite_true]
  · exact code 22 (by unfold unaffected;decide)

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeCode
