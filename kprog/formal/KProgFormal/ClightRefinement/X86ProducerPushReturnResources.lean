import KProgFormal.ClightRefinement.X86ProducerPushDeallocate
import KProgFormal.ClightRefinement.X86ProducerPushExitSource

namespace KProgFormal.ClightRefinement.X86ProducerPushReturnResources
open X86ProducerLayout (ge)

theorem preserve {before : CC.Mem} {ctxBlock : CC.Block} {ctxOffset : CC.Integers.Ptrofs} {outer : CC.Cont}
    {ready : X86ProducerEntryReady.Result before ctxBlock ctxOffset outer} {rsp : X86ProducerPushRspPrefix.Result ready}
    {metadata : X86ProducerPushMetadataPrefix.Result rsp} (result : X86ProducerPushCachePrefix.Result metadata)
    {middle reached after : CC.Mem}
    (pointerStored : CC.Mem.store .Mint64 result.after (ready.sources 7).block 0
      (.Vlong (ready.values 3)) = some middle)
    (tagStored : CC.Mem.store .Mint64 middle (ready.sources 8).block 0
      (.Vlong X86ProducerPushExitSource.tailTagWord) = some reached)
    (frame : FrameBelow ready.after.nextblock reached after) :
    CC.Mem.load .Mint64 after (ready.sources 1).block 40 = some (.Vlong (ready.values 3)) ∧
    CC.Mem.load CC.Mptr after ready.gprs.block 64 = some (.Vlong X86ProducerPushRspStore.nextRsp) ∧
    CC.Mem.load .Mint8unsigned after ready.gprs.block 72 = some (.Vint 0) ∧
    CC.Mem.load .Mint64 after (ready.sources 8).block 0 = some (.Vlong X86ProducerPushExitSource.tailTagWord) ∧
    CC.Mem.load CC.Mptr after (ready.sources 7).block 0 = some (.Vlong (ready.values 3)) ∧
    CC.Mem.load CC.Mptr after ready.entry.block 0 = some (.Vptr ready.gprs.block 0) ∧
    X86ReleaseProvider.View after ready.entry.block (ready.sources 1).block 0 ∧
    X86CallFrameComplete.View after ready.entry.block (X86ProducerHeaderViews.ghosts ready.sources) ∧
    FrameBelow before.nextblock ready.stackOutcome.supplied after ∧
    (∀ c b ofs, b.toNat < before.nextblock.toNat → CC.Mem.load c after b ofs = CC.Mem.load c before b ofs) := by
  have old (i : Fin 19) : (ready.sources i).block.toNat < ready.after.nextblock.toNat := by
    rw [ready.frontier]
    exact (ready.sources i).owned
  have headerOld : ready.entry.block.toNat < ready.after.nextblock.toNat := by
    rw [ready.frontier]
    exact ready.entry.owned
  have gprsOld : ready.gprs.block.toNat < ready.after.nextblock.toNat := by
    rw [ready.frontier]
    exact ready.gprs.owned
  have access := (CC.Mem.store_access tagStored).trans (CC.Mem.store_access pointerStored)
  have rights {b : CC.Block} (below : b.toNat < ready.after.nextblock.toNat) (c : CC.Chunk) (ofs : Int) (permission : CC.Permission) :
      CC.Mem.validAccess after c b ofs permission = CC.Mem.validAccess result.after c b ofs permission := by
    have current : CC.Mem.validAccess after c b ofs permission = CC.Mem.validAccess reached c b ofs permission := by
      apply CC.Mem.validAccess_congr
      intro point
      simp only [CC.Mem.perm,(frame b below).2]
    exact current.trans (X86ReleaseProvider.access_rights _ _ access c b ofs permission)
  have safe := ready.separated.2.2 5
  have cache := ready.separated.2.1 5
  have gprTag : ready.gprs.block ≠ (ready.sources 8).block :=
    X86ProducerGprStage.local_separate before ready.gprs (ready.sources 8) (by decide +kernel)
  have gprPointer : ready.gprs.block ≠ (ready.sources 7).block :=
    X86ProducerGprStage.local_separate before ready.gprs (ready.sources 7) (by decide +kernel)
  have unchanged {b : CC.Block} (below : b.toNat < ready.after.nextblock.toNat)
      (notTag : b ≠ (ready.sources 8).block) (notPointer : b ≠ (ready.sources 7).block)
      (c : CC.Chunk) (ofs : Int) : CC.Mem.load c after b ofs = CC.Mem.load c result.after b ofs :=
    (frame.load c b ofs below).trans ((CC.Mem.load_store_other tagStored c b ofs (.inl notTag)).trans
      (CC.Mem.load_store_other pointerStored c b ofs (.inl notPointer)))
  have header := fun c ofs => unchanged headerOld (Ne.symm safe.1) (Ne.symm safe.2.1) c ofs
  have gprs := fun c ofs => unchanged gprsOld gprTag gprPointer c ofs
  have cacheLoads := fun c ofs => unchanged (old 1) cache.1 cache.2 c ofs
  have tagRead : CC.Mem.load .Mint64 after (ready.sources 8).block 0 =
      some (.Vlong X86ProducerPushExitSource.tailTagWord) :=
    (frame.load _ _ _ (old 8)).trans (CC.Mem.load_store_same tagStored)
  have pointerRead : CC.Mem.load CC.Mptr after (ready.sources 7).block 0 = some (.Vlong (ready.values 3)) :=
    (frame.load _ _ _ (old 7)).trans ((CC.Mem.load_store_other tagStored CC.Mptr _ _
      (.inl (Ne.symm safe.2.2))).trans (CC.Mem.load_store_same pointerStored))
  have beforeBound : before.nextblock.toNat ≤ ready.after.nextblock.toNat := by
    have fresh := ready.gprs.fresh
    omega
  have localFrame : FrameBelow before.nextblock result.after reached :=
    (FrameBelow.store (ready.sources 7).fresh pointerStored).trans
      (FrameBelow.store (ready.sources 8).fresh tagStored)
  have oldCaller : FrameBelow before.nextblock result.after after :=
    localFrame.trans (fun b below => frame b (by omega))
  refine ⟨(cacheLoads _ _).trans result.word_read,(gprs _ _).trans result.rsp_read,
    (gprs _ _).trans result.rsp_tag,tagRead,pointerRead,(header _ _).trans result.cells_read,
    ?_,?_,result.post_provider_frame.trans oldCaller,?_⟩
  · exact ⟨(header _ _).trans result.cache_view.header,
      fun slot lane => (rights (old 1) _ _ _).trans (result.cache_view.bytes slot lane),
      fun slot => (rights (old 1) _ _ _).trans (result.cache_view.words slot)⟩
  · refine ⟨fun slot => (header _ _).trans (result.ghost_view.tags slot),
      fun slot => (header _ _).trans (result.ghost_view.pointers slot),
      fun slot => (rights (ready.ghosts_live slot).1 _ _ _).trans (result.ghost_view.tag_rights slot),
      fun slot => (rights (ready.ghosts_live slot).2 _ _ _).trans (result.ghost_view.pointer_rights slot), ?_⟩
    intro slot
    exact ⟨X86ProducerPushExitSource.tailTagWord, tagRead⟩
  · intro c b ofs below
    exact (oldCaller.load c b ofs below).trans (result.caller_loads c b ofs below)

end KProgFormal.ClightRefinement.X86ProducerPushReturnResources
