import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkNative
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkGPRFrame
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkVectorFrame

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkRegisters
open Arm64CiliumCallerLink (token)
open Arm64CiliumCallerTables (Table Cell)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerLinkedInitializers (Initialized)
open Arm64CiliumCallerLinkedLinkView (Result)

private theorem indices : ∀ i : Fin 31,i ≠ 30 → BitVec.ofNat 5 i.val ≠ (30#5) := by
  decide +kernel

theorem native_gpr (s : Reference.AArch64.State) (offset : BitVec 26)
    (i : Fin 31) (different : i ≠ 30) :
    Reference.AArch64.gpr (Arm64ProgramEntryLinkNative.after s offset) i = Reference.AArch64.gpr s i := by
  apply Arm64ProgramEntryLinkNative.field s offset (.GPR (BitVec.ofNat 5 i.val))
  · intro h;cases h
  · intro h
    exact indices i different (StateField.GPR.inj h)

theorem native_sp (s : Reference.AArch64.State) (offset : BitVec 26) :
    Reference.AArch64.sp (Arm64ProgramEntryLinkNative.after s offset) = Reference.AArch64.sp s :=
  Arm64ProgramEntryLinkNative.field s offset (.GPR 31) (by decide) (by decide)

theorem native_vector (s : Reference.AArch64.State) (offset : BitVec 26) (i : Fin 32) :
    Reference.AArch64.readVector (Arm64ProgramEntryLinkNative.after s offset) i =
      Reference.AArch64.readVector s i :=
  Arm64ProgramEntryLinkNative.field s offset (.SFP (BitVec.ofNat 5 i.val))
    (by intro h;cases h) (by intro h;cases h)

theorem native_flag (s : Reference.AArch64.State) (offset : BitVec 26) (flag : PFlag) :
    read_flag flag (Arm64ProgramEntryLinkNative.after s offset).machine = read_flag flag s.machine :=
  Arm64ProgramEntryLinkNative.field s offset (.FLAG flag)
    (by intro h;cases h) (by intro h;cases h)

/-- Construct the COMPLETE existing register relation from the before relation
and SAME actual LINK51 result, not an assumed after-state relation. Actual
current31 table slots/32 vector pointers are entry resources, not alias oracles. -/
theorem transport {m before after : CC.Mem} {header : Header m} {sources : Sources m}
    {words : Table false m} {tags : Table true m} {word : Cell false m} {tag : Cell true m}
    {le : CC.TempEnv} {k : CC.Cont}
    (result : Result header sources words tags word tag le k before after)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) =
      some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) =
      some (.Vptr (tagCells.block i) 0))
    (vectors : Arm64CiliumCallerVectorSource.Storage m)
    (pointers : Arm64CiliumCallerVectorPointerLoopSequence.Initialized header vectors before 32)
    (labels : Arm64CodeRegisters.Labels) (addresses : Arm64Registers.PointerOrigins)
    (origins : Reference.Provenance.AArch64.Origins) (s : Reference.AArch64.State) (offset : BitVec 26)
    (prior : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      before.nextblock before (.Vptr header.block 0) s)
    (linkCoordinate : Arm64CodeRegisters.Coordinate labels origins (Arm64ProgramEntryLinkNative.after s offset)
      token (9#8) (Reference.AArch64.gpr (Arm64ProgramEntryLinkNative.after s offset) 30)) :
    Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      after.nextblock after (.Vptr header.block 0) (Arm64ProgramEntryLinkNative.after s offset) := by
  have program := (Arm64ProgramEntryLinkNative.resources s offset).2.1
  refine ⟨?_,?_,?_,?_⟩
  · intro i
    by_cases same : i = 30
    · subst i
      exact ⟨.Vlong token,token,(9#8),result.gpr,rfl,linkCoordinate⟩
    · obtain ⟨value,raw,kind,read,bits,coordinate⟩ := prior.gpr i
      refine ⟨value,raw,kind,?_,bits,?_⟩
      · rw [Arm64CiliumCallerLinkedLinkGPRFrame.other_gpr result wordCells tagCells wordSlots tagSlots i same]
        exact read
      · rw [native_gpr s offset i same]
        exact Arm64CodeRegisters.coordinate_transport program coordinate
  · obtain ⟨sp,read,matching⟩ := prior.sp
    refine ⟨sp,?_,?_⟩
    · rw [Arm64CiliumCallerLinkedLinkScalarFrame.sp result]
      exact read
    · rw [native_sp]
      exact matching
  · intro i
    rw [Arm64CiliumCallerLinkedLinkVectorFrame.vectors result vectors pointers i,native_vector]
    exact prior.vectors i
  · have old := prior.flags
    unfold Arm64Nop.FlagsRepresent at old ⊢
    rw [Arm64CiliumCallerLinkedLinkScalarFrame.flags result]
    simpa only [native_flag] using old

/-- ONE original actual linked LINK51 run, one real fetched/decoded BL and
complete31GPR/SP/32vector/NZCV correspondence. Physical PC and native resources
remain explicit. Entry reachability/native load and whole-memory binding remain open. -/
theorem paired {m before : CC.Mem} (header : Header m) (sources : Sources m)
    (words : Table false m) (tags : Table true m) (word : Cell false m) (tag : Cell true m)
    (wordEntry : Initialized false m before words word) (tagEntry : Initialized true m before tags tag)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized header sources before 12)
    (access : before.access = (Arm64CiliumCallerLink.allocation m).2.access)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) =
      some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) =
      some (.Vptr (tagCells.block i) 0))
    (vectors : Arm64CiliumCallerVectorSource.Storage m)
    (pointers : Arm64CiliumCallerVectorPointerLoopSequence.Initialized header vectors before 32)
    (le : CC.TempEnv) (k : CC.Cont) (addresses : Arm64Registers.PointerOrigins)
    (origins : Reference.Provenance.AArch64.Origins)
    (s : Reference.AArch64.State) (origin : BitVec 64) (offset : BitVec 26)
    (instruction : Reference.AArch64.Instruction)
    (decoded : instruction.decoded = .BR (.Uncond_branch_imm (Arm64ProgramEntryLinkNative.fields offset)))
    (noError : read_err s.machine = .None) (pc : read_pc s.machine = origin+84#64)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some instruction.encoding)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (prior : Arm64CodeRegisters.Represents (Arm64CiliumCallerNativeCode.labels origin)
      addresses origins (fun i => i.val) before.nextblock before (.Vptr header.block 0) s) :
    ∃ after,∃ result : Result header sources words tags word tag le k before after,
      Reference.AArch64.step s = ⟨Arm64ProgramEntryLinkNative.after s offset,[],none⟩ ∧
      Arm64CodeRegisters.Represents (Arm64CiliumCallerNativeCode.labels origin)
        addresses origins (fun i => i.val) after.nextblock after (.Vptr header.block 0)
        (Arm64ProgramEntryLinkNative.after s offset) ∧
      Reference.AArch64.gpr (Arm64ProgramEntryLinkNative.after s offset) 30 = origin+token ∧
      Arm64CodeRegisters.CodeAt (Arm64CiliumCallerNativeCode.labels origin)
        (Arm64ProgramEntryLinkNative.after s offset) token
        (Reference.AArch64.gpr (Arm64ProgramEntryLinkNative.after s offset) 30) ∧
      Arm64CodeRegisters.Coordinate (Arm64CiliumCallerNativeCode.labels origin) origins
        (Arm64ProgramEntryLinkNative.after s offset) token (9#8)
        (Reference.AArch64.gpr (Arm64ProgramEntryLinkNative.after s offset) 30) ∧
      read_pc (Arm64ProgramEntryLinkNative.after s offset).machine =
        BR.Uncond_branch_imm_inst.branch_taken_pc (Arm64ProgramEntryLinkNative.fields offset) (read_pc s.machine) ∧
      (Arm64ProgramEntryLinkNative.after s offset).machine.mem = s.machine.mem ∧
      (Arm64ProgramEntryLinkNative.after s offset).machine.program = s.machine.program ∧
      (Arm64ProgramEntryLinkNative.after s offset).machine.memoryProfile = s.machine.memoryProfile ∧
      (Arm64ProgramEntryLinkNative.after s offset).machine.memoryAccesses = s.machine.memoryAccesses ∧
      (Arm64ProgramEntryLinkNative.after s offset).machine.atomicAccesses = s.machine.atomicAccesses ∧
      (Arm64ProgramEntryLinkNative.after s offset).machine.exclusive = s.machine.exclusive ∧
      (Arm64ProgramEntryLinkNative.after s offset).machine.threadPointerInputs = s.machine.threadPointerInputs ∧
      (Arm64ProgramEntryLinkNative.after s offset).extraFlags = s.extraFlags := by
  obtain ⟨after,result,step,read,linked,atLR,coordinate,nativePC,resources⟩ :=
    Arm64CiliumCallerLinkedLinkNative.paired header sources words tags word tag wordEntry tagEntry headerReads
      access le k origins s origin offset instruction decoded noError pc fetched code
  have afterRep := transport result wordCells tagCells wordSlots tagSlots vectors pointers
    (Arm64CiliumCallerNativeCode.labels origin) addresses origins s offset prior coordinate
  exact ⟨after,result,step,afterRep,linked,atLR,coordinate,nativePC,resources⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkRegisters
