import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeEntryContext
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigFlow

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeEntryFlow

def entry := Arm64CiliumCallerNativeEntryContext.after
def currentProfile := Arm64CiliumCallerNativeSpills.finalProfile

def address (s : Reference.AArch64.State) (profile : MemoryProfile) (hi : BitVec 19) (lo : BitVec 2) (slot : BitVec 64) :=
  Arm64CiliumCallerNativeConfigFlow.address (entry s profile hi lo) slot
def byte (s : Reference.AArch64.State) (profile : MemoryProfile) (hi : BitVec 19) (lo : BitVec 2) (slot : BitVec 64) :=
  Arm64CiliumCallerNativeConfigFlow.byte (entry s profile hi lo) slot

/-- Initial code/state and loaded relocation bindings. Read permissions refer
explicitly to the real post-spill profile and raw post-spill GOT address;
no unchanged GOT/config bytes or disjointness from the spills is assumed. -/
structure Inputs (origin : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (adrp ldr : Reference.AArch64.Instruction) (hi : BitVec 19) (lo : BitVec 2) (imm : BitVec 12) (slot : BitVec 64) : Prop where
  pc : Reference.AArch64.pc s = origin
  code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine
  profileRead : read_memory_profile s.machine = some profile
  writable : MemoryMode.permitted profile.writable (Arm64CiliumCallerNativeFirstSTR.address s) 32 = true
  aligned : MemoryMode.spAligned .checked s.machine
  noError : read_err s.machine = .None
  adrpShape : adrp.decoded = .DPI (.PC_rel_addressing (Arm64CiliumCallerNativeConfigADRP.fields hi lo))
  adrpBinding : fetch_inst (origin+8#64) s.machine = some adrp.encoding
  ldrShape : ldr.decoded = .LDST (.Reg_unsigned_imm (Arm64CiliumCallerNativeConfigGOT.fields imm))
  ldrBinding : fetch_inst (origin+16#64) s.machine = some ldr.encoding
  slotBinding : Arm64CiliumCallerNativeConfigADRP.result (origin+8#64) hi lo + Arm64CiliumCallerNativeConfigGOT.offset imm = slot
  gotReadable : MemoryMode.permitted (currentProfile s profile).readable slot 8 = true
  byteReadable : MemoryMode.permitted (currentProfile s profile).readable (address s profile hi lo slot) 1 = true

variable {origin : BitVec 64} {s : Reference.AArch64.State} {profile : MemoryProfile}
  {adrp ldr : Reference.AArch64.Instruction} {hi : BitVec 19} {lo : BitVec 2} {imm : BitVec 12} {slot : BitVec 64}

/-- Every condition at the configuration load follows the actual four entry
instructions. Keep their changed memory/profile; transport only code/fields. -/
theorem conditions (h : Inputs origin s profile adrp ldr hi lo imm slot) :
    Arm64CiliumCallerNativeConfigFlow.Inputs origin (entry s profile hi lo) (currentProfile s profile) slot ldr imm := by
  rcases Arm64CiliumCallerNativeSpills.frame origin s profile h.pc h.code h.profileRead h.writable h.aligned h.noError with
    ⟨spillPC,spillSP,spillFields,spillExtra,spillProfile,spillProgram,spillCode⟩
  rcases Arm64CiliumCallerNativeContextPrefix.frame (Arm64CiliumCallerNativeSpills.after s profile) hi lo with
    ⟨fields,extra,memory,profileSame,history,program,exclusive,atomic,thread⟩
  obtain ⟨pc16,r19,page⟩ := Arm64CiliumCallerNativeEntryContext.values origin
    (Arm64CiliumCallerNativeConfigADRP.result (origin+8#64) hi lo) s profile
    h.pc h.code h.profileRead h.writable h.aligned h.noError hi lo rfl
  have actualProgram : (entry s profile hi lo).machine.program = s.machine.program := program.trans spillProgram
  refine {
    pc := pc16
    code := ?_
    shape := h.ldrShape
    binding := ?_
    base := (congrArg (fun value => value+Arm64CiliumCallerNativeConfigGOT.offset imm) page).trans h.slotBinding
    profileRead := profileSame.trans spillProfile
    gotReadable := h.gotReadable
    byteReadable := h.byteReadable
    noError := (fields .ERR (by decide) (by decide) (by decide)).trans
      ((spillFields .ERR (by decide) (by decide)).trans h.noError) }
  · intro i unchanged
    unfold fetch_inst
    rw [actualProgram]
    simpa only [fetch_inst] using h.code i unchanged
  · unfold fetch_inst
    rw [actualProgram]
    simpa only [fetch_inst] using h.ldrBinding

/-- Actual entry trace as four consecutive checked transitions, followed by
three consecutive configuration transitions and the actual branch outcome. -/
theorem steps (h : Inputs origin s profile adrp ldr hi lo imm slot) :
    (Reference.AArch64.step s =
        ⟨Arm64CiliumCallerNativeSpills.first s profile,[Arm64CiliumCallerNativeFirstSTR.observation s],none⟩ ∧
    Reference.AArch64.step (Arm64CiliumCallerNativeSpills.first s profile) =
        ⟨Arm64CiliumCallerNativeSpills.after s profile,
          Arm64CiliumCallerNativeSTP.events (Arm64CiliumCallerNativeSpills.first s profile)
            (Arm64CiliumCallerNativeSpills.firstProfile s profile)
            (Arm64CiliumCallerNativeSTP.address (Arm64CiliumCallerNativeSpills.first s profile)),none⟩ ∧
    Reference.AArch64.step (Arm64CiliumCallerNativeSpills.after s profile) =
        ⟨Arm64CiliumCallerNativeConfigADRP.after (Arm64CiliumCallerNativeSpills.after s profile) hi lo,[],none⟩ ∧
    Reference.AArch64.step (Arm64CiliumCallerNativeConfigADRP.after (Arm64CiliumCallerNativeSpills.after s profile) hi lo) =
        ⟨entry s profile hi lo,[],none⟩) ∧
    Arm64CiliumCallerNativeConfigFlow.Prefix origin (entry s profile hi lo) (currentProfile s profile) slot :=
  ⟨Arm64CiliumCallerNativeEntryContext.steps origin s profile h.pc h.code h.profileRead h.writable h.aligned h.noError
    adrp hi lo h.adrpShape h.adrpBinding, Arm64CiliumCallerNativeConfigFlow.execute (conditions h)⟩

/-- The eighth checked transition is derived only for an actual nonzero byte
read after the spills, with the exact current profile and repeated read event. -/
theorem fallthrough (h : Inputs origin s profile adrp ldr hi lo imm slot)
    (nonzero : byte s profile hi lo slot ≠ 0#8) :
    Arm64CiliumCallerNativeConfigFlow.Tail origin (entry s profile hi lo) (currentProfile s profile) slot :=
  Arm64CiliumCallerNativeConfigFlow.fallthrough (conditions h) nonzero

/-- Complete initial X0 pointer provenance reaches the same final R19 on
both branch outcomes and, conditionally, through the second real byte read. -/
theorem context (h : Inputs origin s profile adrp ldr hi lo imm slot)
    (addresses : Arm64Registers.PointerOrigins) (block : CC.Block) (ofs : CC.Integers.Ptrofs)
    (input : Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr s 0)) :
    Arm64Registers.ValueRep addresses (.Vptr block ofs)
      (Reference.AArch64.gpr (Arm64CiliumCallerNativeConfigFlow.branched (entry s profile hi lo) (currentProfile s profile) slot) 19) ∧
    (byte s profile hi lo slot ≠ 0#8 →
      Arm64Registers.ValueRep addresses (.Vptr block ofs)
        (Reference.AArch64.gpr (Arm64CiliumCallerNativeConfigFlow.second (entry s profile hi lo) (currentProfile s profile) slot) 19)) := by
  have initial := Arm64CiliumCallerNativeEntryContext.context origin addresses block ofs s profile
    h.pc h.code h.profileRead h.writable h.aligned h.noError hi lo input
  exact ⟨Arm64CiliumCallerNativeConfigFlow.context (conditions h) addresses block ofs initial,
    fun nonzero => (Arm64CiliumCallerNativeConfigFlow.fallthrough_context (conditions h) nonzero addresses block ofs initial).2⟩

/-- Config reads retain the actual changed spill memory/profile. Their event
history extends the actual entry output, never a fabricated initial heap. -/
theorem memory (h : Inputs origin s profile adrp ldr hi lo imm slot) :
    (Arm64CiliumCallerNativeConfigFlow.branched (entry s profile hi lo) (currentProfile s profile) slot).machine.mem =
      (Arm64CiliumCallerNativeSpills.after s profile).machine.mem ∧
    (Arm64CiliumCallerNativeConfigFlow.branched (entry s profile hi lo) (currentProfile s profile) slot).machine.memoryProfile =
      (Arm64CiliumCallerNativeSpills.after s profile).machine.memoryProfile ∧
    read_memory_accesses (Arm64CiliumCallerNativeConfigFlow.branched (entry s profile hi lo) (currentProfile s profile) slot).machine =
      read_memory_accesses (Arm64CiliumCallerNativeSpills.after s profile).machine ++
        [Arm64CiliumCallerNativeConfigFlow.gotEvent (entry s profile hi lo) (currentProfile s profile) slot,
         Arm64CiliumCallerNativeConfigFlow.byteEvent (entry s profile hi lo) (currentProfile s profile) slot] := by
  have cfg := Arm64CiliumCallerNativeConfigFlow.execute (conditions h)
  obtain ⟨mem,prof,history,program⟩ := Arm64CiliumCallerNativeEntryContext.memory s profile hi lo
  exact ⟨cfg.memory.trans mem,cfg.profileSame.trans prof,
    cfg.history.trans (congrArg (fun events => events ++
      [Arm64CiliumCallerNativeConfigFlow.gotEvent (entry s profile hi lo) (currentProfile s profile) slot,
       Arm64CiliumCallerNativeConfigFlow.byteEvent (entry s profile hi lo) (currentProfile s profile) slot]) history)⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeEntryFlow
