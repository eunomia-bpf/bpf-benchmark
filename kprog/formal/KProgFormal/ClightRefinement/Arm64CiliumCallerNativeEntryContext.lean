import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeSpills
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeContextPrefix

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeEntryContext

def after (s : Reference.AArch64.State) (profile : MemoryProfile) (immhi : BitVec 19) (immlo : BitVec 2) :=
  Arm64CiliumCallerNativeContextPrefix.after (Arm64CiliumCallerNativeSpills.after s profile) immhi immlo

/-- All four real checked entry transitions. The two spill effects derive
the current state at relocated ADRP; it derives the following MOV conditions. -/
theorem steps (origin : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (pc : Reference.AArch64.pc s = origin)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (Arm64CiliumCallerNativeFirstSTR.address s) 32 = true)
    (aligned : MemoryMode.spAligned .checked s.machine) (noError : read_err s.machine = .None)
    (loaded : Reference.AArch64.Instruction) (immhi : BitVec 19) (immlo : BitVec 2)
    (shape : loaded.decoded = .DPI (.PC_rel_addressing (Arm64CiliumCallerNativeConfigADRP.fields immhi immlo)))
    (binding : fetch_inst (origin+8#64) s.machine = some loaded.encoding) :
    Reference.AArch64.step s =
        ⟨Arm64CiliumCallerNativeSpills.first s profile,[Arm64CiliumCallerNativeFirstSTR.observation s],none⟩ ∧
    Reference.AArch64.step (Arm64CiliumCallerNativeSpills.first s profile) =
        ⟨Arm64CiliumCallerNativeSpills.after s profile,
          Arm64CiliumCallerNativeSTP.events (Arm64CiliumCallerNativeSpills.first s profile)
            (Arm64CiliumCallerNativeSpills.firstProfile s profile)
            (Arm64CiliumCallerNativeSTP.address (Arm64CiliumCallerNativeSpills.first s profile)),none⟩ ∧
    Reference.AArch64.step (Arm64CiliumCallerNativeSpills.after s profile) =
        ⟨Arm64CiliumCallerNativeConfigADRP.after (Arm64CiliumCallerNativeSpills.after s profile) immhi immlo,[],none⟩ ∧
    Reference.AArch64.step
        (Arm64CiliumCallerNativeConfigADRP.after (Arm64CiliumCallerNativeSpills.after s profile) immhi immlo) =
        ⟨after s profile immhi immlo,[],none⟩ := by
  obtain ⟨firstStep,secondStep⟩ := Arm64CiliumCallerNativeSpills.steps origin s profile pc code profileRead writable aligned noError
  rcases Arm64CiliumCallerNativeSpills.frame origin s profile pc code profileRead writable aligned noError with
    ⟨currentPC,currentSP,currentFields,currentExtra,currentProfile,currentProgram,currentCode⟩
  have currentError : read_err (Arm64CiliumCallerNativeSpills.after s profile).machine = .None :=
    (currentFields .ERR (by decide) (by decide)).trans noError
  have currentBinding : fetch_inst (origin+8#64) (Arm64CiliumCallerNativeSpills.after s profile).machine =
      some loaded.encoding := by
    unfold fetch_inst
    rw [currentProgram]
    simpa only [fetch_inst] using binding
  obtain ⟨thirdStep,fourthStep⟩ := Arm64CiliumCallerNativeContextPrefix.steps origin
    (Arm64CiliumCallerNativeSpills.after s profile) loaded immhi immlo shape currentPC currentBinding currentCode currentError
  exact ⟨firstStep,secondStep,thirdStep,fourthStep⟩

/-- Actual entry X0 reaches R19, with the loaded GOT page in X8 and PC+16.
No intermediate register value or old R19 contents are supplied. -/
theorem values (origin gotPage : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (pc : Reference.AArch64.pc s = origin)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (Arm64CiliumCallerNativeFirstSTR.address s) 32 = true)
    (aligned : MemoryMode.spAligned .checked s.machine) (noError : read_err s.machine = .None)
    (immhi : BitVec 19) (immlo : BitVec 2)
    (relocation : Arm64CiliumCallerNativeConfigADRP.result (origin+8#64) immhi immlo = gotPage) :
    Reference.AArch64.pc (after s profile immhi immlo) = origin+16#64 ∧
    Reference.AArch64.gpr (after s profile immhi immlo) 19 = Reference.AArch64.gpr s 0 ∧
    Reference.AArch64.gpr (after s profile immhi immlo) 8 = gotPage := by
  rcases Arm64CiliumCallerNativeSpills.frame origin s profile pc code profileRead writable aligned noError with
    ⟨currentPC,currentSP,currentFields,currentExtra,currentProfile,currentProgram,currentCode⟩
  obtain ⟨finalPC,context,page⟩ := Arm64CiliumCallerNativeContextPrefix.values origin gotPage
    (Arm64CiliumCallerNativeSpills.after s profile) immhi immlo currentPC relocation
  exact ⟨finalPC,context.trans (currentFields (.GPR 0) (by decide) (by decide)),page⟩

/-- The current entry pointer's complete block origin and offset reach R19
through the same real spills and ADRP/MOV states. -/
theorem context (origin : BitVec 64) (addresses : Arm64Registers.PointerOrigins)
    (block : CC.Block) (ofs : CC.Integers.Ptrofs) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (pc : Reference.AArch64.pc s = origin)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (Arm64CiliumCallerNativeFirstSTR.address s) 32 = true)
    (aligned : MemoryMode.spAligned .checked s.machine) (noError : read_err s.machine = .None)
    (immhi : BitVec 19) (immlo : BitVec 2)
    (input : Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr s 0)) :
    Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr (after s profile immhi immlo) 19) := by
  rcases Arm64CiliumCallerNativeSpills.frame origin s profile pc code profileRead writable aligned noError with
    ⟨currentPC,currentSP,currentFields,currentExtra,currentProfile,currentProgram,currentCode⟩
  have currentInput : Arm64Registers.ValueRep addresses (.Vptr block ofs)
      (Reference.AArch64.gpr (Arm64CiliumCallerNativeSpills.after s profile) 0) := by
    have currentX0 : Reference.AArch64.gpr (Arm64CiliumCallerNativeSpills.after s profile) 0 = Reference.AArch64.gpr s 0 :=
      currentFields (.GPR 0) (by decide) (by decide)
    rw [currentX0]
    exact input
  exact Arm64CiliumCallerNativeContextPrefix.context addresses block ofs _ immhi immlo currentInput

/-- ADRP/MOV retain the real two-spill output, including its changed bytes,
initialized profile, ordered event history and loaded code. -/
theorem memory (s : Reference.AArch64.State) (profile : MemoryProfile) (immhi : BitVec 19) (immlo : BitVec 2) :
    (after s profile immhi immlo).machine.mem = (Arm64CiliumCallerNativeSpills.after s profile).machine.mem ∧
    (after s profile immhi immlo).machine.memoryProfile =
      (Arm64CiliumCallerNativeSpills.after s profile).machine.memoryProfile ∧
    (after s profile immhi immlo).machine.memoryAccesses =
      (Arm64CiliumCallerNativeSpills.after s profile).machine.memoryAccesses ∧
    (after s profile immhi immlo).machine.program = (Arm64CiliumCallerNativeSpills.after s profile).machine.program := by
  rcases Arm64CiliumCallerNativeContextPrefix.frame (Arm64CiliumCallerNativeSpills.after s profile) immhi immlo with
    ⟨fields,extra,mem,profileEq,history,program,exclusive,atomic,thread⟩
  exact ⟨mem,profileEq,history,program⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeEntryContext
