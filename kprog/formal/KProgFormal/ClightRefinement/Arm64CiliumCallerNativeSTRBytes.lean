import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeFirstSTR
import Arm.Memory.MemoryProofs

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeSTRBytes
open Arm64CiliumCallerNativeFirstSTR

/-- The actual native memory and explicit checked profile. -/
def view (machine : ArmState) (profile : MemoryProfile) : Reference.Memory :=
  ⟨machine.mem,profile.readable,profile.writable,profile.initialized⟩

private theorem wrap (a b : BitVec 64) : a+b-a = b := by
  rw [BitVec.add_comm a b,BitVec.add_sub_cancel]

theorem distance (a : BitVec 64) (i : Fin 32) :
    (a+BitVec.ofNat 64 i.val-a).toNat = i.val := by
  rw [wrap,BitVec.toNat_ofNat,Nat.mod_eq_of_lt (by omega)]

private theorem byte_memory (first last : ArmState) (eq : last.mem = first.mem) (a : BitVec 64) :
    read_mem a last = read_mem a first := congrArg (fun mem : Memory => mem a) eq

/-- A byte within the actual wrapping write is its imported extraction. -/
theorem written_byte (s : Reference.AArch64.State) (profile : MemoryProfile) (i : Fin 8) :
    read_mem (address s+BitVec.ofNat 64 i.val) (after s profile).machine =
      (Reference.AArch64.gpr s 30).extractLsb' (i.val*8) 8 := by
  have bound : i.val < 2^64 := Nat.lt_trans i.isLt (by decide)
  have within : BitVec.ofNat 64 i.val ≤ (7#64) := by
    change i.val % 2^64 ≤ 7
    rw [Nat.mod_eq_of_lt bound]
    omega
  have subset : mem_subset (address s+BitVec.ofNat 64 i.val)
      (address s+BitVec.ofNat 64 i.val) (address s) (address s+BitVec.ofNat 64 (8-1)) = true := by
    simp only [mem_subset,wrap,show BitVec.ofNat 64 (8-1) = (7#64) by decide,
      within,BitVec.le_refl,decide_true,Bool.and_true,Bool.or_true]
  have raw := read_mem_of_write_mem_bytes_subset (n := 8) (addr1 := address s)
    (addr2 := address s+BitVec.ofNat 64 i.val) (val := Reference.AArch64.gpr s 30)
    (s := s.machine) (by decide) (by decide) subset
  have bits : read_mem (address s+BitVec.ofNat 64 i.val)
      (write_mem_bytes 8 (address s) (Reference.AArch64.gpr s 30) s.machine) =
      (Reference.AArch64.gpr s 30).extractLsb' (i.val*8) 8 := by
    simpa only [wrap,BitVec.toNat_ofNat,Nat.mod_eq_of_lt bound] using raw
  exact (byte_memory _ _ (memory s profile) _).trans bits

private theorem separate (a other : BitVec 64) (bound : (7#64) < other-a) :
    mem_separate other other a (a+7#64) = true := by
  have endDistance : a+7#64-a = 7#64 := wrap _ _
  have baseNe : a ≠ other := by
    intro same
    subst other
    simpa only [BitVec.sub_self,BitVec.not_lt_zero] using bound
  have endNe : a+7#64 ≠ other := by
    intro same
    have delta : other-a = 7#64 := same ▸ endDistance
    rw [delta] at bound
    exact (BitVec.lt_irrefl _) bound
  have baseOutside : ¬ a-other ≤ 0#64 := by
    simpa only [BitVec.le_zero_iff,BitVec.sub_eq_iff_eq_add,BitVec.zero_add] using baseNe
  have endOutside : ¬ a+7#64-other ≤ 0#64 := by
    simpa only [BitVec.le_zero_iff,BitVec.sub_eq_iff_eq_add,BitVec.zero_add] using endNe
  have tooFar : ¬ other-a ≤ 7#64 := BitVec.not_le.mpr bound
  simp only [mem_separate,mem_overlap,BitVec.sub_self,endDistance,baseOutside,endOutside,tooFar,
    decide_false,Bool.false_or,Bool.not_false]

/-- Every physical byte outside the actual wrapping eight-byte write is
preserved; no nonwrapping address interval is assumed. -/
theorem outside (s : Reference.AArch64.State) (profile : MemoryProfile) (other : BitVec 64)
    (far : 8 ≤ (other-address s).toNat) :
    read_mem other (after s profile).machine = read_mem other s.machine := by
  have bound : (7#64) < other-address s := by
    change 7 < (other-address s).toNat
    omega
  have raw := read_mem_of_write_mem_bytes_different (n := 8)
    (addr1 := other) (addr2 := address s) (v := Reference.AArch64.gpr s 30)
    (s := s.machine) (by decide) (separate _ _ bound)
  exact (byte_memory _ _ (memory s profile) _).trans raw

/-- The actual post-STR view preserves all byte attributes outside its write,
including the initialization bit; undefined bytes are not assigned zero. -/
theorem view_outside (s : Reference.AArch64.State) (profile : MemoryProfile) (other : BitVec 64)
    (far : 8 ≤ (other-address s).toNat) :
    (view (after s profile).machine (afterProfile s profile)).readable other =
      (view s.machine profile).readable other ∧
    (view (after s profile).machine (afterProfile s profile)).writable other =
      (view s.machine profile).writable other ∧
    (view (after s profile).machine (afterProfile s profile)).initialized other =
      (view s.machine profile).initialized other ∧
    (view (after s profile).machine (afterProfile s profile)).value other =
      (view s.machine profile).value other := by
  refine ⟨rfl,rfl,?_,?_⟩
  · change (if (other-address s).toNat < 8 then true else profile.initialized other) = profile.initialized other
    exact ite_eq_right (by omega)
  · simpa only [view,read_mem,read_store] using outside s profile other far

/-- The other24 bytes retain their exact physical contents across wrap64. -/
theorem unwritten_byte (s : Reference.AArch64.State) (profile : MemoryProfile)
    (i : Fin 32) (hi : 8 ≤ i.val) :
    read_mem (address s+BitVec.ofNat 64 i.val) (after s profile).machine =
      read_mem (address s+BitVec.ofNat 64 i.val) s.machine :=
  outside s profile _ (by rw [distance (address s) i];exact hi)

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeSTRBytes
