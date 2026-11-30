import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedScalarEntry
import KProgFormal.ClightRefinement.Arm64CiliumCallerHelperSetup

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHelperSetup
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerHelperSetup (Storage)

/-- The actual helper-context pointer assignment, not a fresh context oracle. -/
theorem execute {m before : CC.Mem} (resource : Storage m)
    (access : before.access = (allocation m).2.access)
    (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs) (le : CC.TempEnv) (k : CC.Cont)
    (input : le.get _ctx = some (.Vptr ctx ctxOfs)) :
    ∃ afterMem,
      InternalRun ge 3 (.State procedure Arm64CiliumCallerEntryScalars.after k (allocation m).1 le before)
        (.State procedure s_trusted_arm64_arm64_sim_xdp_9287 k (allocation m).1 le afterMem) ∧
      CC.Mem.store .Mint64 before resource.block 0 (.Vptr ctx ctxOfs) = some afterMem ∧
      CC.Mem.load .Mint64 afterMem resource.block 0 = some (.Vptr ctx ctxOfs) ∧
      (∀ b,b ≠ resource.block → ∀ c o,CC.Mem.load c afterMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before afterMem ∧ afterMem.access = before.access ∧
      afterMem.nextblock = before.nextblock := by
  have live : CC.Mem.rangePerm before resource.block 0 8 .Cur .Freeable = true := by
    apply CC.Mem.rangePerm_intro
    intro o lower upper
    have permission := CC.Mem.rangePerm_perm _ _ _ _ _ _ resource.live o lower upper
    simpa only [CC.Mem.perm,access] using permission
  have range := CC.Mem.rangePerm_implies live (by decide : CC.permOrder .Freeable .Writable = true)
  have valid : CC.Mem.validAccess before .Mint64 resource.block 0 .Writable = true := by
    change (CC.Mem.rangePerm before resource.block 0 8 .Cur .Writable && true) = true
    rw [range];rfl
  obtain ⟨afterMem,stored⟩ : ∃ afterMem,CC.Mem.store .Mint64 before resource.block 0 (.Vptr ctx ctxOfs) = some afterMem := by
    simp only [CC.Mem.store,valid,ite_true]
    exact ⟨_,rfl⟩
  have eval : CC.doEvalExpr ge (allocation m).1 le before
      (.Ecast (.Etempvar _ctx (CC.tptr (.Tstruct _xdp_md CC.noattr))) (CC.tptr CC.tvoid)) =
        some (.Vptr ctx ctxOfs) := by
    simp [CC.doEvalExpr,input,CC.Cop.semCast,CC.Cop.classifyCast,CC.typeof,CC.tptr]
  have step : CC.Step2 ge
      (.State procedure s_trusted_arm64_arm64_sim_xdp_25
        (.Kseq s_trusted_arm64_arm64_sim_xdp_9287 k) (allocation m).1 le before) CC.E0
      (.State procedure .Sskip
        (.Kseq s_trusted_arm64_arm64_sim_xdp_9287 k) (allocation m).1 le afterMem) := by
    apply CC.Step.assign
    · exact .Evar_local _ _ _ resource.binding
    · exact CC.doEvalExpr_sound _ _ _ _ _ _ eval
    · rfl
    · exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ stored
  refine ⟨afterMem,?_,stored,CC.Mem.load_store_same stored,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store resource.fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩
  rw [Arm64CiliumCallerEntryScalars.after_source]
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial step (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHelperSetup
