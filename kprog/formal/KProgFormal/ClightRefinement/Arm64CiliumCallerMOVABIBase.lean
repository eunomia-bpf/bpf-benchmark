import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVHelperSetup
import KProgFormal.ClightRefinement.Arm64CiliumCallerABIBase

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVABIBase
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerContext (ABI abiType)
open Arm64CiliumCallerABIBase (Storage after)

/-- Current795allocator derives the real helper ABI-base local. -/
theorem resources (m : CC.Mem) : Nonempty (Storage m) := by
  have names : CC.listNorepet (CC.varNames procedure.fn_vars) := by
    cases Arm64CiliumCallerMOVAllocation.entry_valid m .Vundef with
    | intro hn _ _ _ _ => exact hn
  have declared : (___a64_sim_helper_abi_base,CC.tptr CC.tvoid) ∈ procedure.fn_vars := by decide +kernel
  obtain ⟨block,binding⟩ := allocated_local_binding (Arm64CiliumCallerMOVAllocation.allocated m) names declared
  have owned := (Arm64CiliumCallerMOVAllocation.storage m).1 _ _ binding
  have size : CC.sizeof ge.genv_cenv (CC.tptr CC.tvoid) = 8 := rfl
  exact ⟨⟨block,binding,owned.1,by simpa only [size] using owned.2.2⟩⟩

theorem execute {m before : CC.Mem} (resource : Storage m) (abi : ABI m)
    (writable : CC.Mem.validAccess before .Mint64 resource.block 0 .Writable = true) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ afterMem,
      InternalRun ge 3 (.State procedure s_trusted_arm64_arm64_sim_xdp_9298 k (allocation m).1 le before)
        (.State procedure after k (allocation m).1 le afterMem) ∧
      CC.Mem.store .Mint64 before resource.block 0 (.Vptr abi.block 0) = some afterMem ∧
      CC.Mem.load .Mint64 afterMem resource.block 0 = some (.Vptr abi.block 0) ∧
      (∀ b,b ≠ resource.block → ∀ c o,CC.Mem.load c afterMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before afterMem ∧ afterMem.access = before.access ∧
      afterMem.nextblock = before.nextblock := by
  obtain ⟨afterMem,stored⟩ : ∃ afterMem,CC.Mem.store .Mint64 before resource.block 0 (.Vptr abi.block 0) = some afterMem := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  have eval : CC.doEvalExpr ge (allocation m).1 le before
      (.Eaddrof (.Evar ___a64_sim_abi abiType) (CC.tptr abiType)) = some (.Vptr abi.block 0) := by
    simp [CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,abi.binding,CC.Integers.Ptrofs.zero]
    rfl
  have step : CC.Step2 ge
      (.State procedure (.Sassign (.Evar ___a64_sim_helper_abi_base (CC.tptr CC.tvoid))
        (.Eaddrof (.Evar ___a64_sim_abi abiType) (CC.tptr abiType)))
        (.Kseq after k) (allocation m).1 le before) CC.E0
      (.State procedure .Sskip (.Kseq after k) (allocation m).1 le afterMem) := by
    apply CC.Step.assign
    · exact .Evar_local _ _ _ resource.binding
    · exact CC.doEvalExpr_sound _ _ _ _ _ _ eval
    · rfl
    · exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ stored
  refine ⟨afterMem,?_,stored,CC.Mem.load_store_same stored,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store resource.fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩
  rw [Arm64CiliumCallerABIBase.source]
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial step (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))


/-- SAME actual helper-context store then genuine address-of-ABI assignment. -/
theorem from_helper {m before : CC.Mem} (helper : Arm64CiliumCallerHelperSetup.Storage m)
    (resource : Storage m) (abi : ABI m)
    (helperRight : CC.Mem.validAccess before .Mint64 helper.block 0 .Writable = true)
    (baseRight : CC.Mem.validAccess before .Mint64 resource.block 0 .Writable = true)
    (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs) (le : CC.TempEnv) (k : CC.Cont)
    (input : le.get _ctx = some (.Vptr ctx ctxOfs)) :
    ∃ afterMem,InternalRun ge 6
        (.State procedure Arm64CiliumCallerEntryScalars.after k (allocation m).1 le before)
        (.State procedure after k (allocation m).1 le afterMem) ∧
      CC.Mem.load .Mint64 afterMem resource.block 0 = some (.Vptr abi.block 0) ∧
      CC.Mem.load .Mint64 afterMem helper.block 0 = some (.Vptr ctx ctxOfs) ∧
      (∀ b,b ≠ resource.block → b ≠ helper.block → ∀ c o,
        CC.Mem.load c afterMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before afterMem ∧ afterMem.access = before.access ∧ afterMem.nextblock = before.nextblock := by
  obtain ⟨middle,helperRun,helperStored,helperRead,helperBlocks,helperFrame,helperAccess,helperNext⟩ :=
    Arm64CiliumCallerMOVHelperSetup.execute helper helperRight ctx ctxOfs le k input
  have nextRight := (CC.Mem.validAccess_store_eq helperStored .Mint64 resource.block 0 .Writable).trans baseRight
  obtain ⟨afterMem,run,stored,read,blocks,frame,access,frontier⟩ := execute resource abi nextRight le k
  have names : ___a64_sim_helper_ctx ≠ ___a64_sim_helper_abi_base := by decide +kernel
  have separate := (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _ helper.binding resource.binding names
  exact ⟨afterMem,helperRun.trans run,read,(blocks helper.block separate .Mint64 0).trans helperRead,
    (fun b notBase notHelper c o => (blocks b notBase c o).trans (helperBlocks b notHelper c o)),
    helperFrame.trans frame,access.trans helperAccess,frontier.trans helperNext⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVABIBase
