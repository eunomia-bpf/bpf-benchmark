import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVEntryScalars
import KProgFormal.ClightRefinement.Arm64CiliumCallerHelperSetup

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVHelperSetup
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHelperSetup (Storage entryTemps)

/-- Original helper-context local DATA, derived from the current795allocator. -/
theorem resources (m : CC.Mem) : Nonempty (Storage m) := by
  have names : CC.listNorepet (CC.varNames procedure.fn_vars) := by
    cases Arm64CiliumCallerMOVAllocation.entry_valid m .Vundef with
    | intro hn _ _ _ _ => exact hn
  have declared : (___a64_sim_helper_ctx,CC.tptr CC.tvoid) ∈ procedure.fn_vars := by decide +kernel
  obtain ⟨block,binding⟩ := allocated_local_binding (Arm64CiliumCallerMOVAllocation.allocated m) names declared
  have owned := (Arm64CiliumCallerMOVAllocation.storage m).1 _ _ binding
  have size : CC.sizeof ge.genv_cenv (CC.tptr CC.tvoid) = 8 := rfl
  exact ⟨⟨block,binding,owned.1,by simpa only [size] using owned.2.2⟩⟩

theorem execute {m before : CC.Mem} (resource : Storage m)
    (writable : CC.Mem.validAccess before .Mint64 resource.block 0 .Writable = true)
    (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs) (le : CC.TempEnv) (k : CC.Cont)
    (input : le.get _ctx = some (.Vptr ctx ctxOfs)) :
    ∃ afterMem,
      InternalRun ge 3 (.State procedure Arm64CiliumCallerEntryScalars.after k (allocation m).1 le before)
        (.State procedure s_trusted_arm64_arm64_sim_xdp_9298 k (allocation m).1 le afterMem) ∧
      CC.Mem.store .Mint64 before resource.block 0 (.Vptr ctx ctxOfs) = some afterMem ∧
      CC.Mem.load .Mint64 afterMem resource.block 0 = some (.Vptr ctx ctxOfs) ∧
      (∀ b,b ≠ resource.block → ∀ c o,CC.Mem.load c afterMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before afterMem ∧ afterMem.access = before.access ∧
      afterMem.nextblock = before.nextblock := by
  obtain ⟨afterMem,stored⟩ : ∃ afterMem,CC.Mem.store .Mint64 before resource.block 0 (.Vptr ctx ctxOfs) = some afterMem := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  have eval : CC.doEvalExpr ge (allocation m).1 le before
      (.Ecast (.Etempvar _ctx (CC.tptr (.Tstruct _xdp_md CC.noattr))) (CC.tptr CC.tvoid)) =
        some (.Vptr ctx ctxOfs) := by
    simp [CC.doEvalExpr,input,CC.Cop.semCast,CC.Cop.classifyCast,CC.typeof,CC.tptr]
  have step : CC.Step2 ge
      (.State procedure s_trusted_arm64_arm64_sim_xdp_25
        (.Kseq s_trusted_arm64_arm64_sim_xdp_9298 k) (allocation m).1 le before) CC.E0
      (.State procedure .Sskip
        (.Kseq s_trusted_arm64_arm64_sim_xdp_9298 k) (allocation m).1 le afterMem) := by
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


/-- The actual original context parameter survives these same pure temporary updates. -/
theorem with_entry_temps {m before : CC.Mem} (resource : Storage m)
    (writable : CC.Mem.validAccess before .Mint64 resource.block 0 .Writable = true)
    (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (results : Bool → CC.Block) (resultOffsets : Bool → CC.Integers.Ptrofs)
    (inputs : Fin 30 → BitVec 64) (flagInputs : Fin 4 → BitVec 64)
    (vectorInputs : Fin 64 → BitVec 64) (k : CC.Cont) :
    ∃ afterMem, InternalRun ge 3
        (.State procedure Arm64CiliumCallerEntryScalars.after k (allocation m).1
          (entryTemps ctx ctxOfs results resultOffsets inputs flagInputs vectorInputs) before)
        (.State procedure s_trusted_arm64_arm64_sim_xdp_9298 k (allocation m).1
          (entryTemps ctx ctxOfs results resultOffsets inputs flagInputs vectorInputs) afterMem) ∧
      CC.Mem.store .Mint64 before resource.block 0 (.Vptr ctx ctxOfs) = some afterMem ∧
      CC.Mem.load .Mint64 afterMem resource.block 0 = some (.Vptr ctx ctxOfs) ∧
      (∀ b,b ≠ resource.block → ∀ c o,CC.Mem.load c afterMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before afterMem ∧ afterMem.access = before.access ∧ afterMem.nextblock = before.nextblock :=
  execute resource writable ctx ctxOfs _ k
    (Arm64CiliumCallerHelperSetup.reached_context ctx ctxOfs results resultOffsets inputs flagInputs vectorInputs)

/-- SAME two actual scalar stores then the original helper-context assignment; no fresh ctx oracle. -/
theorem from_scalars {m before : CC.Mem} (locals : Arm64CiliumCallerEntryScalars.Locals m) (resource : Storage m)
    (rights : ∀ i : Fin 2,CC.Mem.validAccess before (Arm64CiliumCallerEntryScalars.chunk i) (locals.block i) 0 .Writable = true)
    (writable : CC.Mem.validAccess before .Mint64 resource.block 0 .Writable = true)
    (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs) (le : CC.TempEnv) (k : CC.Cont)
    (input : le.get _ctx = some (.Vptr ctx ctxOfs)) :
    ∃ afterMem,InternalRun ge 9
        (.State procedure Arm64CiliumCallerStackTags.afterStackTags k (allocation m).1 le before)
        (.State procedure s_trusted_arm64_arm64_sim_xdp_9298 k (allocation m).1 le afterMem) ∧
      CC.Mem.load .Mint64 afterMem resource.block 0 = some (.Vptr ctx ctxOfs) ∧
      (∀ i : Fin 2,CC.Mem.load (Arm64CiliumCallerEntryScalars.chunk i) afterMem (locals.block i) 0 =
        some (Arm64CiliumCallerEntryScalars.value i)) ∧
      FrameBelow m.nextblock before afterMem ∧ afterMem.access = before.access ∧ afterMem.nextblock = before.nextblock := by
  obtain ⟨middle,scalarRun,scalarReads,scalarBlocks,scalarFrame,scalarAccess,scalarNext⟩ :=
    Arm64CiliumCallerMOVEntryScalars.execute locals rights le k
  have currentRight : CC.Mem.validAccess middle .Mint64 resource.block 0 .Writable = true := by
    unfold CC.Mem.validAccess
    have range : CC.Mem.rangePerm middle resource.block 0 (0+CC.sizeChunk .Mint64) .Cur .Writable =
        CC.Mem.rangePerm before resource.block 0 (0+CC.sizeChunk .Mint64) .Cur .Writable :=
      CC.Mem.rangePerm_congr (fun position => by simp only [CC.Mem.perm,scalarAccess])
    rw [range]
    exact writable
  obtain ⟨afterMem,run,stored,read,blocks,frame,access,frontier⟩ := execute resource currentRight ctx ctxOfs le k input
  have names : ∀ i : Fin 2,Arm64CiliumCallerEntryScalars.name i ≠ ___a64_sim_helper_ctx := by decide +kernel
  have separate (i : Fin 2) := (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _
    (locals.binding i) resource.binding (names i)
  exact ⟨afterMem,scalarRun.trans run,read,
    (fun i => (blocks (locals.block i) (separate i) _ 0).trans (scalarReads i)),
    scalarFrame.trans frame,access.trans scalarAccess,frontier.trans scalarNext⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVHelperSetup
