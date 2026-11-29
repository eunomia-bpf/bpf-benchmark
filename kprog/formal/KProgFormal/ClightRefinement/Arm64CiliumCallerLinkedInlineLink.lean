import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeCode
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedProgram
import KProgFormal.ClightRefinement.Arm64ProgramEntryLinkNative

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedInlineLink
open Arm64CiliumCallerLink (procedure allocation LRLocal site token lrStatement)
open Arm64CiliumCallerLinkedProgram (ge)

private noncomputable def writer : CC.Stmt := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerLink.site_source
    let rhs := info.type.getAppArgs[2]!
    unless rhs.isAppOfArity ``CC.Stmt.Sloop 2 do throwError "actual LINK loop changed"
    let body := rhs.getAppArgs[0]!
    unless body.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual LR sequence changed"
    Lean.Elab.Tactic.closeMainGoal `original_inline_link_writer body.getAppArgs[1]!

private theorem shape : site = .Sloop (.Ssequence lrStatement writer) .Sbreak :=
  Arm64CiliumCallerLink.site_source

/-- The original LR store executes in the ACTUAL linked global environment.
It does not transport an execution from the earlier caller-only environment. -/
theorem begin_link {m before : CC.Mem} (lr : LRLocal m)
    (le : CC.TempEnv) (k : CC.Cont)
    (live : CC.Mem.rangePerm before lr.block 0 8 .Cur .Freeable = true) :
    ∃ after,
      InternalRun ge 4
        (.State procedure site k (allocation m).1 le before)
        (.State procedure writer (.Kloop1 (.Ssequence lrStatement writer) .Sbreak k)
          (allocation m).1 le after) ∧
      CC.Mem.store .Mint64 before lr.block 0 (.Vlong token) = some after ∧
      CC.Mem.load .Mint64 after lr.block 0 = some (.Vlong token) ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧
      after.nextblock = before.nextblock := by
  have range := CC.Mem.rangePerm_implies live (by decide : CC.permOrder .Freeable .Writable = true)
  have writable : CC.Mem.validAccess before .Mint64 lr.block 0 .Writable = true := by
    change (CC.Mem.rangePerm before lr.block 0 8 .Cur .Writable && true) = true
    rw [range]
    rfl
  obtain ⟨after,stored⟩ : ∃ after,
      CC.Mem.store .Mint64 before lr.block 0 (.Vlong token) = some after := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  have step : CC.Step2 ge
      (.State procedure lrStatement (.Kseq writer (.Kloop1 (.Ssequence lrStatement writer) .Sbreak k))
        (allocation m).1 le before) CC.E0
      (.State procedure .Sskip (.Kseq writer (.Kloop1 (.Ssequence lrStatement writer) .Sbreak k))
        (allocation m).1 le after) := by
    apply CC.Step.assign
    · exact .Evar_local _ _ _ lr.binding
    · exact .Econst_long _ _
    · rfl
    · exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ stored
  refine ⟨after,?_,stored,CC.Mem.load_store_same stored,
    FrameBelow.store lr.fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩
  rw [shape]
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial step (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))))

/-- Source token88 and native PC+4 are separate values. A real loaded BL
may have any resolved immediate; the object's unresolved BL0 is never fetched
by assumption here. The actual unrelocated continuation supplies CODE9 evidence. -/
theorem paired {m before : CC.Mem} (lr : LRLocal m) (le : CC.TempEnv) (k : CC.Cont)
    (live : CC.Mem.rangePerm before lr.block 0 8 .Cur .Freeable = true)
    (s : Reference.AArch64.State) (origin : BitVec 64) (offset : BitVec 26)
    (instruction : Reference.AArch64.Instruction)
    (decoded : instruction.decoded = .BR (.Uncond_branch_imm (Arm64ProgramEntryLinkNative.fields offset)))
    (noError : read_err s.machine = .None)
    (pc : read_pc s.machine = origin+84#64)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some instruction.encoding)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine) :
    ∃ after,
      InternalRun ge 4 (.State procedure site k (allocation m).1 le before)
        (.State procedure writer (.Kloop1 (.Ssequence lrStatement writer) .Sbreak k)
          (allocation m).1 le after) ∧
      CC.Mem.store .Mint64 before lr.block 0 (.Vlong token) = some after ∧
      CC.Mem.load .Mint64 after lr.block 0 = some (.Vlong token) ∧
      Reference.AArch64.step s = ⟨Arm64ProgramEntryLinkNative.after s offset,[],none⟩ ∧
      Reference.AArch64.gpr (Arm64ProgramEntryLinkNative.after s offset) 30 = origin+token ∧
      Arm64CodeRegisters.CodeAt (Arm64CiliumCallerNativeCode.labels origin)
        (Arm64ProgramEntryLinkNative.after s offset) token (origin+token) ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧
      after.nextblock = before.nextblock := by
  obtain ⟨after,run,stored,read,frame,access,next⟩ := begin_link lr le k live
  have linked : Reference.AArch64.gpr (Arm64ProgramEntryLinkNative.after s offset) 30 = origin+token := by
    have next : (84#64)+(4#64) = (88#64) := by decide
    simpa only [pc,BitVec.add_assoc,Arm64CiliumCallerNativeCode.source_token,next] using
      Arm64ProgramEntryLinkNative.link s offset
  have continuation := Arm64CiliumCallerNativeCode.continuation origin s code
  have kept := Arm64ProgramEntryLinkNative.resources s offset
  have codeAfter := Arm64CodeRegisters.codeAt_transport kept.2.1 continuation
  refine ⟨after,run,stored,read,
    Arm64ProgramEntryLinkNative.reference_step s offset instruction decoded noError fetched,
    linked,?_,frame,access,next⟩
  simpa only [Arm64CiliumCallerNativeCode.source_token] using codeAfter

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedInlineLink
