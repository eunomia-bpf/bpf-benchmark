import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWordBytes
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeSTP
import KProgFormal.ClightRefinement.Arm64KernelMemcpyPairMemory

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPNativeBytes
open Arm64CiliumCallerNativeSTP
open Arm64CiliumCallerNativeSTRBytes (view)

theorem memory (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) :
    (Arm64CiliumCallerNativeSTP.after s profile address).machine.mem =
      if profile.pairSingleAccess then
        (write_mem_bytes 16 address (Arm64CiliumCallerNativeSTP.high s ++ Arm64CiliumCallerNativeSTP.low s) s.machine).mem
      else (write_mem_bytes 8 (address+8#64) (Arm64CiliumCallerNativeSTP.high s)
        (write_mem_bytes 8 address (Arm64CiliumCallerNativeSTP.low s) s.machine)).mem := by
  cases mode : profile.pairSingleAccess <;>
    simp only [Arm64CiliumCallerNativeSTP.after,Arm64CiliumCallerNativeSTP.advance,
      Arm64CiliumCallerNativeSTP.written,mode,Bool.false_eq_true,ite_false,ite_true,
      Arm64CiliumCallerNativeSTP.singleWritten,Arm64CiliumCallerNativeSTP.splitWritten,
      Arm64CiliumCallerNativeSTP.middle,Arm64CiliumCallerNativeSTP.Write,
      Arm64KernelMemcpyWriteMemory.after,record_memory_access,write_memory_profile,
      write_pc,w,write_base_pc,Memory.write_mem_bytes_eq_mem_write_bytes]

private theorem byte_separate (address other last : BitVec 64) (bound : last < other-address) :
    mem_separate other other address (address+last) = true := by
  have endDistance : address+last-address = last := by bv_omega
  have baseNe : address ≠ other := by
    intro same
    subst other
    simpa only [BitVec.sub_self,BitVec.not_lt_zero] using bound
  have endNe : address+last ≠ other := by
    intro same
    have distance : other-address = last := same ▸ endDistance
    rw [distance] at bound
    exact (BitVec.lt_irrefl last) bound
  have baseOutside : ¬ address-other ≤ 0#64 := by
    simpa only [BitVec.le_zero_iff,BitVec.sub_eq_iff_eq_add,BitVec.zero_add] using baseNe
  have endOutside : ¬ address+last-other ≤ 0#64 := by
    simpa only [BitVec.le_zero_iff,BitVec.sub_eq_iff_eq_add,BitVec.zero_add] using endNe
  have tooFar : ¬ other-address ≤ last := BitVec.not_le.mpr bound
  simp only [mem_separate,mem_overlap,BitVec.sub_self,endDistance,baseOutside,endOutside,tooFar,
    decide_false,Bool.false_or,Bool.not_false]

private theorem raw_byte (n : Nat) (bound : n ≤ 16) (s : ArmState) (address : BitVec 64)
    (value : BitVec (n*8)) (j : Fin n) :
    read_mem (address+BitVec.ofNat 64 j.val) (write_mem_bytes n address value s) =
      value.extractLsb' (j.val*8) 8 := by
  revert bound s address value j
  induction n with
  | zero => intro bound s address value j;exact Fin.elim0 j
  | succ n ih =>
    intro bound s address value j
    rcases j with ⟨j,hj⟩
    cases j with
    | zero =>
      have last : BitVec.ofNat 64 (n-1) < address-(address+1#64) := by
        rw [show address-(address+1#64) = (-1#64) by bv_omega]
        change (n-1)%2^64 < 2^64-1
        rw [Nat.mod_eq_of_lt (by omega)]
        omega
      have sep := byte_separate (address+1#64) address (BitVec.ofNat 64 (n-1)) last
      have kept := read_mem_of_write_mem_bytes_different (n := n) (addr1 := address)
        (addr2 := address+1#64) (v := (value >>> 8).setWidth (n*8))
        (s := write_mem address (value.extractLsb' 0 8) s) (by omega) sep
      simpa only [write_mem_bytes,show BitVec.ofNat 64 0 = (0#64) by rfl,BitVec.add_zero,Nat.zero_mul,
        read_mem,write_mem,store_read_over_write_same] using kept
    | succ j =>
      have coordinate : address+BitVec.ofNat 64 (j+1) = (address+1#64)+BitVec.ofNat 64 j := by
        rw [BitVec.ofNat_add]
        bv_omega
      change read_mem (address+BitVec.ofNat 64 (j+1)) (write_mem_bytes (n+1) address value s) = _
      rw [write_mem_bytes,coordinate]
      have next := ih (by omega) (write_mem address (value.extractLsb' 0 8) s)
        (address+1#64) ((value >>> 8).setWidth (n*8)) ⟨j,by omega⟩
      refine next.trans ?_
      change ((value >>> 8).setWidth (n*8)).extractLsb' (j*8) 8 = value.extractLsb' ((j+1)*8) 8
      rw [BitVec.extractLsb'_setWidth_of_le (by omega)]
      rw [← BitVec.setWidth_ushiftRight_eq_extractLsb,← BitVec.setWidth_ushiftRight_eq_extractLsb,
        ← BitVec.shiftRight_add]
      congr 2
      omega

private theorem checked_byte (s : Reference.AArch64.State) (profile : MemoryProfile)
    (address : BitVec 64) (j : Fin 16) :
    read_mem (address+BitVec.ofNat 64 j.val) (after s profile address).machine =
      (high s ++ low s).extractLsb' (j.val*8) 8 := by
  rw [read_mem,memory]
  cases mode : profile.pairSingleAccess with
  | true =>
    simp only [mode,ite_true]
    exact raw_byte 16 (by decide) s.machine address (high s ++ low s) j
  | false =>
    simp only [mode,Bool.false_eq_true,ite_false]
    change read_mem (address+BitVec.ofNat 64 j.val)
      (write_mem_bytes 8 (address+8#64) (high s) (write_mem_bytes 8 address (low s) s.machine)) = _
    by_cases small : j.val < 8
    · have far : (7#64) < (address+BitVec.ofNat 64 j.val)-(address+8#64) := by
        rw [show (address+BitVec.ofNat 64 j.val)-(address+8#64) = BitVec.ofNat 64 j.val-8#64 by bv_omega]
        exact (by decide +kernel : ∀ i : Fin 8,(7#64) < BitVec.ofNat 64 i.val-8#64) ⟨j.val,small⟩
      have sep := byte_separate (address+8#64) (address+BitVec.ofNat 64 j.val) (7#64) far
      have kept : read_mem (address+BitVec.ofNat 64 j.val)
          (write_mem_bytes 8 (address+8#64) (high s) (write_mem_bytes 8 address (low s) s.machine)) =
          read_mem (address+BitVec.ofNat 64 j.val) (write_mem_bytes 8 address (low s) s.machine) :=
        read_mem_of_write_mem_bytes_different (n := 8) (addr1 := address+BitVec.ofNat 64 j.val)
          (addr2 := address+8#64) (v := high s) (s := write_mem_bytes 8 address (low s) s.machine)
          (by decide) sep
      rw [kept]
      have byte := raw_byte 8 (by decide) s.machine address (low s) ⟨j.val,small⟩
      change read_mem (address+BitVec.ofNat 64 j.val) (write_mem_bytes 8 address (low s) s.machine) =
        (low s).extractLsb' (j.val*8) 8 at byte
      rw [byte,BitVec.extractLsb'_append_eq_of_add_le (by omega)]
    · let i : Fin 8 := ⟨j.val-8,by have := j.isLt;omega⟩
      have index : j.val = 8+i.val := by dsimp only [i];omega
      have coordinate : address+BitVec.ofNat 64 j.val = (address+8#64)+BitVec.ofNat 64 i.val := by
        rw [index,BitVec.ofNat_add,BitVec.add_assoc]
      rw [coordinate,raw_byte 8 (by decide),BitVec.extractLsb'_append_eq_of_le (by omega)]
      congr 1
      dsimp only [i]
      congr 1
      omega

/-- Kernelchecked raw byte induction reconstructs the actual16byte read. -/
theorem readback (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) :
    read_mem_bytes 16 address (after s profile address).machine = high s ++ low s := by
  apply BitVec.eq_of_getLsbD_eq
  intro bit bound
  rw [Memory.State.read_mem_bytes_eq_mem_read_bytes,Memory.getLsbD_read_bytes (by decide)]
  simp only [bound,decide_true,Bool.true_and]
  change (read_mem (address+BitVec.ofNat 64 (bit/8)) (after s profile address).machine).getLsbD (bit%8) = _
  rw [checked_byte s profile address ⟨bit/8,by omega⟩,BitVec.getLsbD_extractLsb']
  simp only [show bit%8 < 8 by omega,decide_true,Bool.true_and]
  congr 1
  omega

/-- A byte outside the real wrapping store interval is physically retained
in either native pair mode. -/
theorem outside (s : Reference.AArch64.State) (profile : MemoryProfile) (address other : BitVec 64)
    (notWritten : 16 ≤ (other-address).toNat) :
    read_mem other (Arm64CiliumCallerNativeSTP.after s profile address).machine = read_mem other s.machine := by
  have sep16 : mem_separate other other address (address+15#64) = true :=
    byte_separate address other (15#64) (show (15#64) < other-address from by change 15 < (other-address).toNat; omega)
  have sepLow : mem_separate other other address (address+7#64) = true :=
    byte_separate address other (7#64) (show (7#64) < other-address from by change 7 < (other-address).toNat; omega)
  have delta : other-(address+8#64) = (other-address)-8#64 := by bv_omega
  have enough : (8#64) ≤ other-address := by change 8 ≤ (other-address).toNat; omega
  have highDistance : 8 ≤ (other-(address+8#64)).toNat := by
    rw [delta,BitVec.toNat_sub_of_le enough]
    change 8 ≤ (other-address).toNat-8
    omega
  have sepHigh : mem_separate other other (address+8#64) (address+15#64) = true := by
    simpa only [BitVec.add_assoc,show (8#64)+(7#64) = 15#64 by decide] using
      byte_separate (address+8#64) other (7#64) (show (7#64) < other-(address+8#64) from by change 7 < (other-(address+8#64)).toNat; omega)
  cases mode : profile.pairSingleAccess with
  | false =>
    have same : (Arm64CiliumCallerNativeSTP.after s profile address).machine.mem =
        (write_mem_bytes 8 (address+8#64) (Arm64CiliumCallerNativeSTP.high s)
          (write_mem_bytes 8 address (Arm64CiliumCallerNativeSTP.low s) s.machine)).mem := by
      simpa only [mode,Bool.false_eq_true,ite_false] using memory s profile address
    have raw : read_mem other (write_mem_bytes 8 (address+8#64) (Arm64CiliumCallerNativeSTP.high s)
        (write_mem_bytes 8 address (Arm64CiliumCallerNativeSTP.low s) s.machine)) = read_mem other s.machine := by
      rw [read_mem_of_write_mem_bytes_different (by decide),read_mem_of_write_mem_bytes_different (by decide)]
      · simpa only [show BitVec.ofNat 64 (8-1) = 7#64 by decide] using sepLow
      · simpa only [show BitVec.ofNat 64 (8-1) = 7#64 by decide,BitVec.add_assoc,
          show (8#64)+(7#64) = 15#64 by decide] using sepHigh
    exact (congrArg (fun mem : Memory => mem other) same).trans raw
  | true =>
    have same : (Arm64CiliumCallerNativeSTP.after s profile address).machine.mem =
        (write_mem_bytes 16 address (Arm64CiliumCallerNativeSTP.high s ++ Arm64CiliumCallerNativeSTP.low s) s.machine).mem := by
      simpa only [mode,ite_true] using memory s profile address
    have raw : read_mem other (write_mem_bytes 16 address
        (Arm64CiliumCallerNativeSTP.high s ++ Arm64CiliumCallerNativeSTP.low s) s.machine) = read_mem other s.machine :=
      read_mem_of_write_mem_bytes_different (by decide) sep16
    exact (congrArg (fun mem : Memory => mem other) same).trans raw

/-- Both actual pair modes produce exactly the same physical memory. -/
theorem mode_memory_eq (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) :
    (Arm64CiliumCallerNativeSTP.after s profile address).machine.mem =
      (Arm64CiliumCallerNativeSTP.after s {profile with pairSingleAccess := true} address).machine.mem := by
  funext other
  by_cases inside : (other-address).toNat < 16
  · let j : Fin 16 := ⟨(other-address).toNat,inside⟩
    have sameAddress : address+BitVec.ofNat 64 j.val = other := by
      change address+BitVec.ofNat 64 (other-address).toNat = other
      simp only [BitVec.ofNat_toNat]
      bv_omega
    have first := Arm64KernelMemcpyPairMemory.byte_at (Arm64CiliumCallerNativeSTP.after s profile address).machine address j
    have second := Arm64KernelMemcpyPairMemory.byte_at (Arm64CiliumCallerNativeSTP.after s {profile with pairSingleAccess := true} address).machine address j
    rw [sameAddress,readback] at first second
    exact first.trans second.symm
  · exact (outside s profile address other (by omega)).trans
      (outside s {profile with pairSingleAccess := true} address other (by omega)).symm

/-- Every byte in the actual native pair is the corresponding operand byte. -/
theorem written_byte (s : Reference.AArch64.State) (profile : MemoryProfile)
    (address : BitVec 64) (j : Fin 16) :
    read_mem (address+BitVec.ofNat 64 j.val) (after s profile address).machine =
      (high s ++ low s).extractLsb' (j.val*8) 8 := by
  have byte := Arm64KernelMemcpyPairMemory.byte_at (after s profile address).machine address j
  rw [readback] at byte
  exact byte

theorem low_byte (s : Reference.AArch64.State) (profile : MemoryProfile)
    (address : BitVec 64) (j : Fin 8) :
    read_mem (address+BitVec.ofNat 64 j.val) (after s profile address).machine =
      (low s).extractLsb' (j.val*8) 8 := by
  have byte := written_byte s profile address ⟨j.val,by have := j.isLt;omega⟩
  change read_mem (address+BitVec.ofNat 64 j.val) (after s profile address).machine =
    (high s ++ low s).extractLsb' (j.val*8) 8 at byte
  rw [BitVec.extractLsb'_append_eq_of_add_le (by have := j.isLt;omega)] at byte
  exact byte

theorem high_byte (s : Reference.AArch64.State) (profile : MemoryProfile)
    (address : BitVec 64) (j : Fin 8) :
    read_mem ((address+8#64)+BitVec.ofNat 64 j.val) (after s profile address).machine =
      (high s).extractLsb' (j.val*8) 8 := by
  have byte := written_byte s profile address ⟨8+j.val,by have := j.isLt;omega⟩
  change read_mem (address+BitVec.ofNat 64 (8+j.val)) (after s profile address).machine =
    (high s ++ low s).extractLsb' ((8+j.val)*8) 8 at byte
  have coordinate : address+BitVec.ofNat 64 (8+j.val) = (address+8#64)+BitVec.ofNat 64 j.val := by
    rw [BitVec.ofNat_add,BitVec.add_assoc]
  rw [coordinate,BitVec.extractLsb'_append_eq_of_le (by omega),
    show (8+j.val)*8-64 = j.val*8 by omega] at byte
  exact byte

/-- Both access granularities initialize the same wrapping sixteen bytes. -/
theorem initialized (profile : MemoryProfile) (address other : BitVec 64) :
    (finalProfile profile address).initialized other =
      (if (other-address).toNat < 16 then true else profile.initialized other) := by
  cases mode : profile.pairSingleAccess with
  | true => simp only [finalProfile,mode,ite_true,Updated,Arm64KernelMemcpyWriteMemory.updated]
  | false =>
    have delta : other-(address+8#64) = (other-address)-8#64 := by bv_omega
    by_cases small : (other-address).toNat < 8
    · simp only [finalProfile,mode,Bool.false_eq_true,ite_false,Updated,
        Arm64KernelMemcpyWriteMemory.updated,small,ite_true,ite_self,
        show (other-address).toNat < 16 by omega]
    · have enough : (8#64) ≤ other-address := by change 8 ≤ (other-address).toNat;omega
      have highDistance : (other-(address+8#64)).toNat = (other-address).toNat-8 := by
        rw [delta,BitVec.toNat_sub_of_le enough]
        rfl
      have together : (other-address).toNat-8 < 8 ↔ (other-address).toNat < 16 := by omega
      simp only [finalProfile,mode,Bool.false_eq_true,ite_false,Updated,
        Arm64KernelMemcpyWriteMemory.updated,highDistance,small,ite_false,together]

theorem initialized_inside (profile : MemoryProfile) (address : BitVec 64) (j : Fin 16) :
    (finalProfile profile address).initialized (address+BitVec.ofNat 64 j.val) = true := by
  rw [initialized,Arm64CiliumCallerNativeSTRBytes.distance address ⟨j.val,by have := j.isLt;omega⟩]
  exact ite_eq_left j.isLt

theorem view_outside (s : Reference.AArch64.State) (profile : MemoryProfile) (address other : BitVec 64)
    (far : 16 ≤ (other-address).toNat) :
    (view (after s profile address).machine (finalProfile profile address)).readable other =
      (view s.machine profile).readable other ∧
    (view (after s profile address).machine (finalProfile profile address)).writable other =
      (view s.machine profile).writable other ∧
    (view (after s profile address).machine (finalProfile profile address)).initialized other =
      (view s.machine profile).initialized other ∧
    (view (after s profile address).machine (finalProfile profile address)).value other =
      (view s.machine profile).value other := by
  refine ⟨congrFun (permissions profile address).1 other,
    congrFun (permissions profile address).2.1 other,?_,?_⟩
  · exact (initialized profile address other).trans (ite_eq_right (by omega))
  · simpa only [view,read_mem,read_store] using outside s profile address other far

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPNativeBytes
