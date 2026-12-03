import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHelperEntry
import KProgFormal.ClightRefinement.Arm64CiliumCallerABIBase

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedABIBase
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerContext (ABI abiType)
open Arm64CiliumCallerABIBase (Storage after source)

/-- Original address-of-ABI value and real current store, without an address oracle. -/
theorem execute {m before : CC.Mem} (resource : Storage m) (abi : ABI m)
    (access : before.access = (allocation m).2.access) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ afterMem,
      InternalRun ge 3 (.State procedure s_trusted_arm64_arm64_sim_xdp_9298 k (allocation m).1 le before)
        (.State procedure after k (allocation m).1 le afterMem) ∧
      CC.Mem.store .Mint64 before resource.block 0 (.Vptr abi.block 0) = some afterMem ∧
      CC.Mem.load .Mint64 afterMem resource.block 0 = some (.Vptr abi.block 0) ∧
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
  obtain ⟨afterMem,stored⟩ : ∃ afterMem,CC.Mem.store .Mint64 before resource.block 0 (.Vptr abi.block 0) = some afterMem := by
    simp only [CC.Mem.store,valid,ite_true]
    exact ⟨_,rfl⟩
  have eval : CC.EvalExpr ge (allocation m).1 le before
      (.Eaddrof (.Evar ___a64_sim_abi abiType) (CC.tptr abiType)) (.Vptr abi.block 0) :=
    .Eaddrof _ _ abi.block 0 (.Evar_local ___a64_sim_abi abi.block abiType abi.binding)
  have step : CC.Step2 ge
      (.State procedure (.Sassign (.Evar ___a64_sim_helper_abi_base (CC.tptr CC.tvoid))
        (.Eaddrof (.Evar ___a64_sim_abi abiType) (CC.tptr abiType)))
        (.Kseq after k) (allocation m).1 le before) CC.E0
      (.State procedure .Sskip (.Kseq after k) (allocation m).1 le afterMem) := by
    apply CC.Step.assign
    · exact .Evar_local _ _ _ resource.binding
    · exact eval
    · rfl
    · exact .value (.Vptr abi.block 0) .Mint64 afterMem rfl stored
  refine ⟨afterMem,?_,stored,CC.Mem.load_store_same stored,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store resource.fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩
  rw [source]
  exact .step trivial
    (CC.Step.seq procedure _ after k (allocation m).1 le before)
    (.step trivial step
      (.step trivial (CC.Step.skip_seq procedure after k (allocation m).1 le afterMem) (.refl _)))

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedABIBase
