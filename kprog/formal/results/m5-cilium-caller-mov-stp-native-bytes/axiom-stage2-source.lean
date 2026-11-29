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

/-- Both real STP modes read back the original high++low operands. -/
theorem readback (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) :
    read_mem_bytes 16 address (Arm64CiliumCallerNativeSTP.after s profile address).machine =
      Arm64CiliumCallerNativeSTP.high s ++ Arm64CiliumCallerNativeSTP.low s := by
  cases mode : profile.pairSingleAccess with
  | false =>
    have same : (Arm64CiliumCallerNativeSTP.after s profile address).machine.mem =
        (write_mem_bytes 8 (address+8#64) (Arm64CiliumCallerNativeSTP.high s)
          (write_mem_bytes 8 address (Arm64CiliumCallerNativeSTP.low s) s.machine)).mem := by
      simpa only [mode,Bool.false_eq_true,ite_false] using memory s profile address
    exact (Arm64KernelMemcpyReadMemory.bytes_same _ _ same 16 address).trans
      (Arm64KernelMemcpyPairMemory.split_readback s.machine address _ _)
  | true =>
    have same : (Arm64CiliumCallerNativeSTP.after s profile address).machine.mem =
        (write_mem_bytes 16 address (Arm64CiliumCallerNativeSTP.high s ++ Arm64CiliumCallerNativeSTP.low s) s.machine).mem := by
      simpa only [mode,ite_true] using memory s profile address
    exact (Arm64KernelMemcpyReadMemory.bytes_same _ _ same 16 address).trans
      (read_mem_bytes_of_write_mem_bytes_same (by decide))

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
