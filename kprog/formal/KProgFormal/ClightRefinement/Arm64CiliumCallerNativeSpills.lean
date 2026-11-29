import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeSTP

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeSpills

/-- Checked value certificate for the SAME concrete first output; stop
conversion from expanding its eight-byte write at every second-step use. -/
private opaque firstPacked (s : Reference.AArch64.State) (profile : MemoryProfile) :
    {current : Reference.AArch64.State // current = Arm64CiliumCallerNativeFirstSTR.after s profile} :=
  ⟨Arm64CiliumCallerNativeFirstSTR.after s profile,rfl⟩
def first (s : Reference.AArch64.State) (profile : MemoryProfile) : Reference.AArch64.State :=
  (firstPacked s profile).val
private theorem first_equation (s : Reference.AArch64.State) (profile : MemoryProfile) :
    first s profile = Arm64CiliumCallerNativeFirstSTR.after s profile := (firstPacked s profile).property

/-- The exact initialized profile is shared through a checked certificate,
so client conversion does not expand its byte-initialization function. -/
private opaque profilePacked (s : Reference.AArch64.State) (profile : MemoryProfile) :
    {current : MemoryProfile // current = Arm64CiliumCallerNativeFirstSTR.afterProfile s profile} :=
  ⟨Arm64CiliumCallerNativeFirstSTR.afterProfile s profile,rfl⟩
def firstProfile (s : Reference.AArch64.State) (profile : MemoryProfile) : MemoryProfile :=
  (profilePacked s profile).val
private theorem profile_equation (s : Reference.AArch64.State) (profile : MemoryProfile) :
    firstProfile s profile = Arm64CiliumCallerNativeFirstSTR.afterProfile s profile := (profilePacked s profile).property
private theorem profile_policy (s : Reference.AArch64.State) (profile : MemoryProfile) :
    (firstProfile s profile).spAlignmentCheck = profile.spAlignmentCheck :=
  (congrArg MemoryProfile.spAlignmentCheck (profile_equation s profile)).trans (by cases profile <;> rfl)
private theorem profile_writable (s : Reference.AArch64.State) (profile : MemoryProfile) :
    (firstProfile s profile).writable = profile.writable :=
  (congrArg MemoryProfile.writable (profile_equation s profile)).trans (by cases profile <;> rfl)
private theorem first_extra (s : Reference.AArch64.State) (profile : MemoryProfile) :
    (first s profile).extraFlags = s.extraFlags :=
  (congrArg Reference.AArch64.State.extraFlags (first_equation s profile)).trans (by cases s <;> rfl)

def after (s : Reference.AArch64.State) (profile : MemoryProfile) :=
  Arm64CiliumCallerNativeSTP.after (first s profile) (firstProfile s profile) (Arm64CiliumCallerNativeSTP.address (first s profile))
def finalProfile (s : Reference.AArch64.State) (profile : MemoryProfile) :=
  Arm64CiliumCallerNativeSTP.finalProfile (firstProfile s profile) (Arm64CiliumCallerNativeSTP.address (first s profile))

private theorem first_observations (s : Reference.AArch64.State) (profile : MemoryProfile) :
    Reference.AArch64.sp (first s profile) = Arm64CiliumCallerNativeFirstSTR.address s ∧
    Reference.AArch64.pc (first s profile) = Reference.AArch64.pc s + 4#64 ∧
    (∀ i,Reference.AArch64.gpr (first s profile) i = Reference.AArch64.gpr s i) ∧
    (∀ i,Reference.AArch64.readVector (first s profile) i = Reference.AArch64.readVector s i) ∧
    Reference.AArch64.flags (first s profile) = Reference.AArch64.flags s ∧
    (first s profile).machine.program = s.machine.program ∧
    (first s profile).machine.exclusive = s.machine.exclusive ∧
    (first s profile).machine.atomicAccesses = s.machine.atomicAccesses ∧
    (first s profile).machine.threadPointerInputs = s.machine.threadPointerInputs := by
  rw [first_equation]
  exact Arm64CiliumCallerNativeFirstSTR.observations s profile

private theorem first_profile (s : Reference.AArch64.State) (profile : MemoryProfile) :
    read_memory_profile (first s profile).machine = some (firstProfile s profile) :=
  (congrArg (fun current : Reference.AArch64.State => read_memory_profile current.machine)
    (first_equation s profile)).trans ((Arm64CiliumCallerNativeFirstSTR.memory_profile s profile).trans
      (congrArg some (profile_equation s profile).symm))

private theorem sp_read (s : Reference.AArch64.State) :
    r (.GPR (31#5)) s.machine = Reference.AArch64.sp s :=
  congrArg (fun index : BitVec 5 => r (.GPR index) s.machine)
    (show (31#5) = (31 : BitVec 5) by decide)

private theorem aligned_minus32 (address : BitVec 64) (aligned : Aligned address 4) :
    Aligned (address+(-32#64)) 4 := by
  unfold Aligned at aligned ⊢
  rw [BitVec.extractLsb'_add (by decide),aligned]
  have delta : (-32#64).extractLsb' 0 4 = BitVec.zero 4 := by decide +kernel
  rw [delta]
  exact BitVec.add_zero _

private theorem address_admission (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile)
    (aligned : MemoryMode.spAligned .checked s.machine) :
    profile.spAlignmentCheck = false ∨ Aligned (Arm64CiliumCallerNativeFirstSTR.address s) 4 := by
  simp only [MemoryMode.spAligned,profileRead] at aligned
  rcases aligned with disabled | required
  · exact Or.inl disabled
  · apply Or.inr
    have raw : Aligned (r (.GPR (31#5)) s.machine) 4 := by
      simpa only [CheckSPAlignment,read_gpr,BitVec.setWidth_eq] using required
    rw [sp_read] at raw
    exact aligned_minus32 _ raw

private theorem alignment_at (current : Reference.AArch64.State) (profile : MemoryProfile)
    (address : BitVec 64) (profileRead : read_memory_profile current.machine = some profile)
    (spRead : Reference.AArch64.sp current = address)
    (admission : profile.spAlignmentCheck = false ∨ Aligned address 4) :
    MemoryMode.spAligned .checked current.machine := by
  simp only [MemoryMode.spAligned,profileRead]
  rcases admission with disabled | required
  · exact Or.inl disabled
  · exact Or.inr (CheckSPAlignment_of_r_sp_aligned ((sp_read current).trans spRead) required)

/-- Preserve the current alignment policy. Subtracting32 from SP retains
four-bit alignment when the policy actually requires it. -/
theorem alignment (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile)
    (aligned : MemoryMode.spAligned .checked s.machine) :
    MemoryMode.spAligned .checked (first s profile).machine := by
  have policy := profile_policy s profile
  have admission : (firstProfile s profile).spAlignmentCheck = false ∨
      Aligned (Arm64CiliumCallerNativeFirstSTR.address s) 4 := by
    rw [policy]
    exact address_admission s profile profileRead aligned
  exact alignment_at (first s profile) (firstProfile s profile) (Arm64CiliumCallerNativeFirstSTR.address s)
    (first_profile s profile) (first_observations s profile).1 admission

private theorem str_written (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (Arm64CiliumCallerNativeFirstSTR.address s) 8 = true) :
    Arm64CiliumCallerNativeFirstSTR.written s profile = Arm64KernelMemcpyWriteMemory.after s.machine profile 8
      (Arm64CiliumCallerNativeFirstSTR.address s) (Reference.AArch64.gpr s 30) :=
  Except.ok.inj ((Arm64CiliumCallerNativeFirstSTR.write s profile profileRead writable).symm.trans
    (Arm64KernelMemcpyWriteMemory.execute s.machine profile 8 (Arm64CiliumCallerNativeFirstSTR.address s)
      (Reference.AArch64.gpr s 30) profileRead writable).checked)

private theorem str_fields (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (Arm64CiliumCallerNativeFirstSTR.address s) 8 = true)
    (field : StateField) (notPC : field ≠ .PC) (notSP : field ≠ .GPR 31) :
    r field (first s profile).machine = r field s.machine := by
  rw [first_equation]
  change r field (write_pc _ (write_gpr 64 31 _ (Arm64CiliumCallerNativeFirstSTR.written s profile))) = _
  rw [write_pc,r_of_w_different notPC,write_gpr,r_of_w_different notSP,
    str_written s profile profileRead writable]
  exact (Arm64KernelMemcpyWriteMemory.execute s.machine profile 8 (Arm64CiliumCallerNativeFirstSTR.address s)
    (Reference.AArch64.gpr s 30) profileRead writable).fields field

/-- Initial full32-byte frame permission supplies both actual spill stores;
all conditions for the second instruction are derived from the first effect. -/
theorem effects (origin : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (pc : Reference.AArch64.pc s = origin)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (Arm64CiliumCallerNativeFirstSTR.address s) 32 = true)
    (aligned : MemoryMode.spAligned .checked s.machine) (noError : read_err s.machine = .None) :
    Arm64CiliumCallerNativeSTP.Effects (first s profile) (firstProfile s profile) (Arm64CiliumCallerNativeSTP.address (first s profile)) := by
  have low : MemoryMode.permitted profile.writable (Arm64CiliumCallerNativeFirstSTR.address s) 8 = true := by
    simpa using Arm64KernelMemcpyPairRead.permitted_part profile.writable (Arm64CiliumCallerNativeFirstSTR.address s) 32 0 8 writable (by decide)
  have nextPC : Reference.AArch64.pc (first s profile) = origin+4#64 :=
    (first_observations s profile).2.1.trans (congrArg (fun x => x+4#64) pc)
  have nextCode : Arm64CiliumCallerNativeCode.UnaffectedCode origin (first s profile).machine := by
    intro i unchanged
    unfold fetch_inst
    rw [(first_observations s profile).2.2.2.2.2.1]
    simpa only [fetch_inst] using code i unchanged
  have nextWritable : MemoryMode.permitted (firstProfile s profile).writable
      (Arm64CiliumCallerNativeSTP.address (first s profile)) 16 = true := by
    rw [profile_writable]
    change MemoryMode.permitted profile.writable (Reference.AArch64.sp (first s profile)+16#64) 16 = true
    rw [(first_observations s profile).1]
    exact Arm64KernelMemcpyPairRead.permitted_part profile.writable (Arm64CiliumCallerNativeFirstSTR.address s) 32 16 16 writable (by decide)
  have nextError : read_err (first s profile).machine = .None :=
    (str_fields s profile profileRead low .ERR (by decide) (by decide)).trans noError
  exact Arm64CiliumCallerNativeSTP.effects (first s profile) (firstProfile s profile) (first_profile s profile)
    (Arm64CiliumCallerNativeSTP.address (first s profile)) rfl nextWritable (alignment s profile profileRead aligned) nextError
    (Arm64CiliumCallerNativeSTP.fetched origin (first s profile) nextPC nextCode)

/-- The two real checked transitions share the first instruction's actual
output memory/profile; no intermediate-step or unchanged-memory oracle. -/
theorem steps (origin : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (pc : Reference.AArch64.pc s = origin)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (Arm64CiliumCallerNativeFirstSTR.address s) 32 = true)
    (aligned : MemoryMode.spAligned .checked s.machine) (noError : read_err s.machine = .None) :
    Reference.AArch64.step s = ⟨first s profile,[Arm64CiliumCallerNativeFirstSTR.observation s],none⟩ ∧
    Reference.AArch64.step (first s profile) =
      ⟨after s profile,Arm64CiliumCallerNativeSTP.events (first s profile) (firstProfile s profile) (Arm64CiliumCallerNativeSTP.address (first s profile)),none⟩ := by
  have low : MemoryMode.permitted profile.writable (Arm64CiliumCallerNativeFirstSTR.address s) 8 = true := by
    simpa using Arm64KernelMemcpyPairRead.permitted_part profile.writable (Arm64CiliumCallerNativeFirstSTR.address s) 32 0 8 writable (by decide)
  have nextError : read_err (first s profile).machine = .None :=
    (str_fields s profile profileRead low .ERR (by decide) (by decide)).trans noError
  have firstStep : Reference.AArch64.step s = ⟨first s profile,[Arm64CiliumCallerNativeFirstSTR.observation s],none⟩ := by
    rw [first_equation]
    exact Arm64CiliumCallerNativeFirstSTR.reference_step s profile profileRead low aligned noError
      (Arm64CiliumCallerNativeFirstSTR.fetched origin s pc code)
  exact ⟨firstStep,
    Arm64CiliumCallerNativeSTP.reference_step _ _ _ nextError (effects origin s profile pc code profileRead writable aligned noError)⟩

/-- The state reaching relocated ADRP keeps every non-PC/SP field and actual
loaded code. SP is the first pre-indexed value; both stores update real memory. -/
theorem frame (origin : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (pc : Reference.AArch64.pc s = origin)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (Arm64CiliumCallerNativeFirstSTR.address s) 32 = true)
    (aligned : MemoryMode.spAligned .checked s.machine) (noError : read_err s.machine = .None) :
    Reference.AArch64.pc (after s profile) = origin+8#64 ∧
    Reference.AArch64.sp (after s profile) = Arm64CiliumCallerNativeFirstSTR.address s ∧
    (∀ field,field ≠ .PC → field ≠ .GPR 31 → r field (after s profile).machine = r field s.machine) ∧
    (after s profile).extraFlags = s.extraFlags ∧
    read_memory_profile (after s profile).machine = some (finalProfile s profile) ∧
    (after s profile).machine.program = s.machine.program ∧
    Arm64CiliumCallerNativeCode.UnaffectedCode origin (after s profile).machine := by
  have actual := effects origin s profile pc code profileRead writable aligned noError
  have next := Arm64CiliumCallerNativeSTP.frame _ _ _ actual
  have prior := first_observations s profile
  have low : MemoryMode.permitted profile.writable (Arm64CiliumCallerNativeFirstSTR.address s) 8 = true := by
    simpa using Arm64KernelMemcpyPairRead.permitted_part profile.writable (Arm64CiliumCallerNativeFirstSTR.address s) 32 0 8 writable (by decide)
  have finalPC : Reference.AArch64.pc (after s profile) = origin+8#64 := by
    change read_pc (Arm64CiliumCallerNativeSTP.after (first s profile) (firstProfile s profile)
      (Arm64CiliumCallerNativeSTP.address (first s profile))).machine = _
    rw [next.1]
    change Reference.AArch64.pc (first s profile)+4#64 = _
    rw [prior.2.1,pc]
    rw [BitVec.add_assoc]
    rfl
  have program : (after s profile).machine.program = s.machine.program := next.2.2.2.2.1.trans prior.2.2.2.2.2.1
  refine ⟨finalPC,?_,?_,next.2.1.trans (first_extra s profile),next.2.2.2.1,program,?_⟩
  · exact (next.2.2.1 (.GPR 31) (by decide)).trans prior.1
  · intro field notPC notSP
    exact (next.2.2.1 field notPC).trans (str_fields s profile profileRead low field notPC notSP)
  · intro i unchanged
    unfold fetch_inst
    rw [program]
    simpa only [fetch_inst] using code i unchanged

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeSpills
