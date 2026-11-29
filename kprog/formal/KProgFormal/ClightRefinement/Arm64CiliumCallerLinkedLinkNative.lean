import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkView
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeCode
import KProgFormal.ClightRefinement.Arm64ProgramEntryLinkNative

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkNative
open Arm64CiliumCallerLink (token)
open Arm64CiliumCallerTables (Table Cell)
open Arm64CiliumCallerLinkedInitializers (Initialized)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerLinkedLinkView (Result)

/-- ONE complete original LINK51 execution and its real CODE9 consumer
correspond to a real fetched/decoded BL at physicalorigin+84. The exact
source packet retains every store/resource. Only the native-only imported
BL lemmas are reused, with no fixture source-execution transport. -/
theorem paired {m before : CC.Mem} (header : Header m) (sources : Sources m)
    (words : Table false m) (tags : Table true m) (word : Cell false m) (tag : Cell true m)
    (wordEntry : Initialized false m before words word)
    (tagEntry : Initialized true m before tags tag)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized header sources before 12)
    (access : before.access = (Arm64CiliumCallerLink.allocation m).2.access)
    (le : CC.TempEnv) (k : CC.Cont)
    (origins : Reference.Provenance.AArch64.Origins)
    (s : Reference.AArch64.State) (origin : BitVec 64) (offset : BitVec 26)
    (instruction : Reference.AArch64.Instruction)
    (decoded : instruction.decoded = .BR (.Uncond_branch_imm (Arm64ProgramEntryLinkNative.fields offset)))
    (noError : read_err s.machine = .None)
    (pc : read_pc s.machine = origin+84#64)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some instruction.encoding)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine) :
    ∃ after,∃ result : Result header sources words tags word tag le k before after,
      Reference.AArch64.step s = ⟨Arm64ProgramEntryLinkNative.after s offset,[],none⟩ ∧
      Arm64EntryMemory.gpr after.nextblock after (.Vptr header.block 0) 30 =
        some (.Vlong token,.Vint (9#32)) ∧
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
  obtain ⟨after,⟨result⟩⟩ := Arm64CiliumCallerLinkedLinkView.execute header sources words tags word tag
    wordEntry tagEntry headerReads access le k
  have linked : Reference.AArch64.gpr (Arm64ProgramEntryLinkNative.after s offset) 30 = origin+token := by
    have next : (84#64)+(4#64) = (88#64) := by decide
    simpa only [pc,BitVec.add_assoc,Arm64CiliumCallerNativeCode.source_token,next] using
      Arm64ProgramEntryLinkNative.link s offset
  have resources := Arm64ProgramEntryLinkNative.resources s offset
  have actualCode := Arm64CodeRegisters.codeAt_transport resources.2.1
    (Arm64CiliumCallerNativeCode.continuation origin s code)
  have atLR : Arm64CodeRegisters.CodeAt (Arm64CiliumCallerNativeCode.labels origin)
      (Arm64ProgramEntryLinkNative.after s offset) token
      (Reference.AArch64.gpr (Arm64ProgramEntryLinkNative.after s offset) 30) := by
    rw [linked]
    simpa only [Arm64CiliumCallerNativeCode.source_token] using actualCode
  have coordinate : Arm64CodeRegisters.Coordinate (Arm64CiliumCallerNativeCode.labels origin) origins
      (Arm64ProgramEntryLinkNative.after s offset) token (9#8)
      (Reference.AArch64.gpr (Arm64ProgramEntryLinkNative.after s offset) 30) := by
    simpa only [Arm64CodeRegisters.Coordinate,ite_true] using atLR
  exact ⟨after,result,Arm64ProgramEntryLinkNative.reference_step s offset instruction decoded noError fetched,
    result.gpr,linked,atLR,coordinate,Arm64ProgramEntryLinkNative.pc s offset,resources⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkNative
