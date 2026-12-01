import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigLdp

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpValues
open Arm64CiliumCallerNativeConfigLdp

/-- Bit `i` of an `n`-byte little-endian physical read is bit `i % 8` of byte `i / 8`. -/
theorem rmb_bit (s : ArmState) : ∀ (n : Nat) (a : BitVec 64) (i : Nat),
    (read_mem_bytes n a s).getLsbD i =
      (decide (i < 8*n) && (read_mem (a + BitVec.ofNat 64 (i/8)) s).getLsbD (i%8)) := by
  intro n
  induction n with
  | zero => intro a i; simp [read_mem_bytes]
  | succ n ih =>
    intro a i
    simp only [read_mem_bytes,BitVec.getLsbD_cast,BitVec.getLsbD_append]
    by_cases h : i < 8
    · have : i / 8 = 0 := by omega
      simp [h,this,Nat.mod_eq_of_lt h]
      intro _; omega
    · have h8 : ¬ (i < 8) := h
      rw [ih]
      have hd : (i - 8) / 8 + 1 = i / 8 := by omega
      have hm : (i - 8) % 8 = i % 8 := by omega
      have addr : a + 1#64 + BitVec.ofNat 64 ((i - 8) / 8) = a + BitVec.ofNat 64 (i / 8) := by
        rw [BitVec.add_assoc, ← hd, BitVec.ofNat_add]
        congr 1
        rw [BitVec.add_comm]
      simp only [h8,addr,hm]
      have iff : (i - 8 < 8 * n) ↔ i < 8 * (n + 1) := by omega
      simp [iff]

/-- The two 8-byte halves of a 16-byte physical read are the 8-byte reads at `a` and `a+8`. -/
theorem split16 (s : ArmState) (a : BitVec 64) :
    (read_mem_bytes 16 a s).extractLsb' 0 64 = read_mem_bytes 8 a s ∧
    (read_mem_bytes 16 a s).extractLsb' 64 64 = read_mem_bytes 8 (a+8#64) s := by
  constructor
  · apply BitVec.eq_of_getLsbD_eq; intro i hi
    rw [BitVec.getLsbD_extractLsb',rmb_bit,rmb_bit]
    simp [hi,show i < 128 by omega]
  · apply BitVec.eq_of_getLsbD_eq; intro i hi
    rw [BitVec.getLsbD_extractLsb',rmb_bit,rmb_bit]
    have d : (64 + i) / 8 = 8 + i / 8 := by omega
    have m : (64 + i) % 8 = i % 8 := by omega
    have addr : a + BitVec.ofNat 64 (8 + i / 8) = a + 8#64 + BitVec.ofNat 64 (i / 8) := by
      rw [BitVec.add_assoc, BitVec.ofNat_add]
    simp [hi,d,m,addr,show 64 + i < 128 by omega]


/-- In both platform access modes the LDP X9,X8 result registers hold the 8-byte physical
reads at `address` and `address+8` of the pre-state memory. -/
theorem values (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) :
    Reference.AArch64.gpr (after s profile address) 9 = read_mem_bytes 8 address s.machine ∧
    Reference.AArch64.gpr (after s profile address) 8 = read_mem_bytes 8 (address+8#64) s.machine := by
  have lowNZ : (9#5) ≠ 31#5 := by decide
  have highNZ : (8#5) ≠ 31#5 := by decide
  have mem : ∀ bytes address, (Read s.machine profile bytes address).mem = s.machine.mem := fun _ _ => rfl
  have mem2 : (middle s profile address).mem = s.machine.mem := mem _ _
  have g9 : ∀ t : Reference.AArch64.State, Reference.AArch64.gpr t 9 = r (.GPR 9#5) t.machine := fun _ => rfl
  have g8 : ∀ t : Reference.AArch64.State, Reference.AArch64.gpr t 8 = r (.GPR 8#5) t.machine := fun _ => rfl
  have ne : StateField.GPR 9#5 ≠ StateField.GPR 8#5 := by decide
  cases mode : profile.pairSingleAccess
  · simp [after,mode,splitAfter,loaded,g9,g8,write_pc,write_gpr_zr,write_gpr,fields,
      r_of_w_same,r_of_w_different,ne]
    exact Arm64KernelMemcpyReadMemory.bytes_same _ _ mem2 _ _
  · simp [after,mode,singleAfter,loaded,g9,g8,write_pc,write_gpr_zr,write_gpr,fields,
      r_of_w_same,r_of_w_different,ne]
    exact split16 s.machine address

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpValues
