import KProgFormal.ClightRefinement.X86ProducerPushExitSource
import KProgFormal.ClightRefinement.X86ProducerPushLossCheck

namespace KProgFormal.ClightRefinement.X86ProducerPushExit
open X86ProducerLayout (ge)
open X86ProducerPushBody (handler allocation)

theorem following_source {before : CC.Mem} {ctxBlock : CC.Block} {ctxOffset : CC.Integers.Ptrofs} {outer : CC.Cont}
    {ready : X86ProducerEntryReady.Result before ctxBlock ctxOffset outer}
    (rsp : X86ProducerPushRspPrefix.Result ready) (k : CC.Cont) (memory : CC.Mem) :
    X86ProducerPushCacheExecute.following rsp k memory =
      .Kloop1 X86ProducerPushStorageSource.fastBody .Sbreak
        (.Kseq X86ProducerPushStorageSource.lossCheck (X86ProducerPushStorageSource.loopCont k)) := rfl

/-- The actual cached payload path exits its fast loop, reloads current RSP,
executes the genuine false signed-loss branch and exits the storage loop. -/
theorem leave_storage {before : CC.Mem} {ctxBlock : CC.Block} {ctxOffset : CC.Integers.Ptrofs} {outer : CC.Cont}
    {ready : X86ProducerEntryReady.Result before ctxBlock ctxOffset outer} {rsp : X86ProducerPushRspPrefix.Result ready}
    {metadata : X86ProducerPushMetadataPrefix.Result rsp} (result : X86ProducerPushCachePrefix.Result metadata) (k : CC.Cont) :
    InternalRun ge 12
      (.State handler .Sskip (X86ProducerPushCacheExecute.following rsp k metadata.after) (allocation ready.after).1
        (X86ProducerPushCachePrefix.temps metadata) result.after)
      (.State handler .Sskip k (allocation ready.after).1
        (X86ProducerPushLossCheck.temps (X86ProducerPushCachePrefix.temps metadata) ready.gprs.block) result.after) := by
  rw [following_source]
  have first := X86ProducerPushExitSource.finish_loop (allocation ready.after).1 (X86ProducerPushCachePrefix.temps metadata) result.after
    X86ProducerPushStorageSource.fastBody (.Kseq X86ProducerPushStorageSource.lossCheck (X86ProducerPushStorageSource.loopCont k))
  have sequence : InternalRun ge 1
      (.State handler .Sskip (.Kseq X86ProducerPushStorageSource.lossCheck (X86ProducerPushStorageSource.loopCont k))
        (allocation ready.after).1 (X86ProducerPushCachePrefix.temps metadata) result.after)
      (.State handler X86ProducerPushStorageSource.lossCheck (X86ProducerPushStorageSource.loopCont k)
        (allocation ready.after).1 (X86ProducerPushCachePrefix.temps metadata) result.after) :=
    .step trivial (CC.doStep_sound ge _ _ _ rfl) (.refl _)
  have checked := X86ProducerPushLossCheck.from_cache result (X86ProducerPushStorageSource.loopCont k)
  have finished := X86ProducerPushExitSource.finish_loop (allocation ready.after).1
    (X86ProducerPushLossCheck.temps (X86ProducerPushCachePrefix.temps metadata) ready.gprs.block) result.after X86ProducerPushStorageSource.body k
  exact ((first.trans sequence).trans checked).trans finished

set_option maxRecDepth 100000 in
set_option maxHeartbeats 4000000 in
/-- The genuine scalar tail stores the slot-five pointer and shared tag word,
then exits on its reached heap with the same access map and frontier. -/
theorem from_cache {before : CC.Mem} {ctxBlock : CC.Block} {ctxOffset : CC.Integers.Ptrofs} {outer : CC.Cont}
    {ready : X86ProducerEntryReady.Result before ctxBlock ctxOffset outer} {rsp : X86ProducerPushRspPrefix.Result ready}
    {metadata : X86ProducerPushMetadataPrefix.Result rsp} (result : X86ProducerPushCachePrefix.Result metadata) :
    ∃ middle after finalLe,
      CC.Mem.store .Mint64 result.after (ready.sources 7).block 0 (.Vlong (ready.values 3)) = some middle ∧
      CC.Mem.store .Mint64 middle (ready.sources 8).block 0
        (.Vlong X86ProducerPushExitSource.tailTagWord) = some after ∧
      CC.Star (CC.Step2 ge)
        (.State handler .Sskip (X86ProducerPushCacheExecute.following rsp (X86ProducerPushCachePrefix.control ready) metadata.after)
          (allocation ready.after).1 (X86ProducerPushCachePrefix.temps metadata) result.after) CC.E0
        (.State handler .Sskip (X86ProducerPushPrefix.bodyCont ready) (allocation ready.after).1 finalLe after) ∧
      after.access = result.after.access ∧ after.nextblock = result.after.nextblock := by
  let le := X86ProducerPushLossCheck.temps (X86ProducerPushCachePrefix.temps metadata) ready.gprs.block
  have first := leave_storage result (X86ProducerPushCachePrefix.control ready)
  have stack := X86ProducerPushExitSource.finish_loop (allocation ready.after).1 le result.after
    X86ProducerPushStackSource.body (X86ProducerPushMetadataPrefix.control ready)
  have source : le.get X86_program_profile_bpf._src = some (.Vint (3#32)) := by rfl
  have bound : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr ready.entry.block 0) := by rfl
  have width : le.get X86_program_profile_bpf.___x86_l_pp_width = some (.Vint (8#32)) := by rfl
  have lookup : CC.Genv.findSymbol ge.genv_genv X86_program_profile_bpf._x86_sim_inline_reg_tag =
      some (CC.Positive.ofNat 170) ∧
      CC.Genv.findFunctPtr ge.genv_genv (CC.Positive.ofNat 170) =
        some (.Internal X86_program_profile_bpf.f_x86_sim_inline_reg_tag) := by
    constructor <;> rfl
  have absent : X86_program_profile_bpf._x86_sim_inline_reg_tag ∉ CC.varNames handler.fn_vars := by decide +kernel
  have unshadowed : (allocation ready.after).1.get X86_program_profile_bpf._x86_sim_inline_reg_tag = none := by
    simpa only [CC.emptyEnv, CC.PTree.gempty] using
      CC.allocVariables_env_other (X86ProducerPushBody.allocation_valid ready.after) absent
  have old : ready.gprs.block.toNat < ready.after.nextblock.toNat := by
    rw [ready.frontier]
    exact ready.gprs.owned
  have current : CC.Mem.load CC.Mptr result.after ready.gprs.block 48 = some (.Vlong (ready.values 3)) := by
    have row := rsp.rows 6 (by decide)
    exact (result.gprs _ _).trans ((metadata.gprs _ _).trans
      (row.trans (((X86ProducerPushBody.entry_frame ready.after).2.load _ _ _ old).trans
        (ready.gpr_reads 3 (by decide)).1)))
  have tag : CC.Mem.load .Mint8unsigned result.after ready.gprs.block 56 = some (X86Width.argument (0#8)) := by
    have row := rsp.rows 7 (by decide)
    exact (result.gprs _ _).trans ((metadata.gprs _ _).trans
      (row.trans (((X86ProducerPushBody.entry_frame ready.after).2.load _ _ _ old).trans
        (ready.gpr_reads 3 (by decide)).2)))
  have zero : CC.Mem.load .Mint64 result.after (ready.sources 8).block 0 = some (.Vlong 0) := by
    exact result.tag_read.trans (by decide +kernel)
  have safe := ready.separated.2.2 5
  obtain ⟨middle, after, finalLe, pointerStored, tagStored, tail, access, frontier⟩ :=
    X86ProducerPushExitSource.tail_scalar_finish X86ProducerPushReadValue.layout
      ready.entry.block ready.gprs.block (CC.Positive.ofNat 170) (X86ProducerPushPrefix.bodyCont ready)
      ready.after result.after le (ready.values 3) source bound result.cells_read result.rsp_read
      lookup unshadowed tag width current (ready.sources 7).block (ready.sources 8).block 0
      (result.ghost_view.pointers 5) (X86ProducerGhostStore.nonvolatile _)
      (result.ghost_view.pointer_rights 5) (result.ghost_view.tags 5) zero
      (result.ghost_view.tag_rights 5) (Ne.symm safe.2.1) safe.2.2
  exact ⟨middle, after, finalLe, pointerStored, tagStored,
    by simpa only [CC.E0, CC.Eapp, List.nil_append] using star_trans (first.trans stack).sound tail,
    access, frontier⟩

end KProgFormal.ClightRefinement.X86ProducerPushExit
