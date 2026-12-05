import KProgFormal.ClightRefinement.X86ProducerPushComplete

namespace KProgFormal.ClightRefinement.X86ProducerPushLocal
open X86ProducerLayout (ge)
open X86ProducerPushBody (handler allocation)
open X86ProducerHeaderSource (producer)

/-- Functional original stores identify the SAME accepted RSP heap, rather
than constructing a second independent execution/result memory. -/
theorem rsp_run {before : CC.Mem} {ctxBlock : CC.Block} {ctxOffset : CC.Integers.Ptrofs} {outer : CC.Cont}
    {ready : X86ProducerEntryReady.Result before ctxBlock ctxOffset outer} (rsp : X86ProducerPushRspPrefix.Result ready) :
    InternalRun ge 14
      (.State handler .Sskip (X86ProducerPushReadReturn.following ready.entry.block (X86ProducerPushPrefix.bodyCont ready) ready.after)
        (allocation ready.after).1 (X86ProducerPushReadReturn.temps ready.entry.block (X86ProducerPushPrefix.bodyCont ready) ready.after (ready.values 3)) (allocation ready.after).2)
      (.State handler X86ProducerPushRspSource.stackLoop (X86ProducerPushMetadataPrefix.control ready)
        (allocation ready.after).1 (X86ProducerPushRspPrefix.temps ready) rsp.after) := by
  obtain ⟨after,run,stored,rest⟩ := X86ProducerPushRspExecute.from_ready ready (X86ProducerPushPrefix.bodyCont ready)
  have same : after = rsp.after := Option.some.inj (stored.symm.trans rsp.stored)
  subst after
  exact run

theorem metadata_run {before : CC.Mem} {ctxBlock : CC.Block} {ctxOffset : CC.Integers.Ptrofs} {outer : CC.Cont}
    {ready : X86ProducerEntryReady.Result before ctxBlock ctxOffset outer} {rsp : X86ProducerPushRspPrefix.Result ready}
    (metadata : X86ProducerPushMetadataPrefix.Result rsp) :
    CC.Star (CC.Step2 ge)
      (.State handler X86ProducerPushRspSource.stackLoop (X86ProducerPushMetadataPrefix.control ready)
        (allocation ready.after).1 (X86ProducerPushRspPrefix.temps ready) rsp.after) CC.E0
      (.State handler X86ProducerPushStackSource.storage (X86ProducerPushCachePrefix.control ready)
        (allocation ready.after).1 (X86ProducerPushStorageSetup.initialTemps rsp) metadata.after) := by
  obtain ⟨middle,after,tagStored,pointerStored,run,rest⟩ := X86ProducerPushMetadataExecute.from_rsp rsp (X86ProducerPushMetadataPrefix.control ready)
  have sameMiddle : middle = metadata.middle := Option.some.inj (tagStored.symm.trans metadata.tag_stored)
  subst middle
  have same : after = metadata.after := Option.some.inj (pointerStored.symm.trans metadata.pointer_stored)
  subst after
  exact run

theorem cache_run {before : CC.Mem} {ctxBlock : CC.Block} {ctxOffset : CC.Integers.Ptrofs} {outer : CC.Cont}
    {ready : X86ProducerEntryReady.Result before ctxBlock ctxOffset outer} {rsp : X86ProducerPushRspPrefix.Result ready}
    {metadata : X86ProducerPushMetadataPrefix.Result rsp} (cache : X86ProducerPushCachePrefix.Result metadata) :
    ∃ n, InternalRun ge n
      (.State handler X86ProducerPushStackSource.storage (X86ProducerPushCachePrefix.control ready)
        (allocation ready.after).1 (X86ProducerPushStorageSetup.initialTemps rsp) metadata.after)
      (.State handler .Sskip (X86ProducerPushCacheExecute.following rsp (X86ProducerPushCachePrefix.control ready) metadata.after)
        (allocation ready.after).1 (X86ProducerPushCachePrefix.temps metadata) cache.after) := by
  obtain ⟨after,run,stored,rest⟩ := X86ProducerPushCacheExecute.from_metadata metadata (X86ProducerPushCachePrefix.control ready)
  have same : after = cache.after := Option.some.inj (stored.symm.trans cache.stored)
  subst after
  exact ⟨_,run⟩

/-- A true instruction-local silent path from the actual PUSH Scall through
its original wrapper/dispatcher/body and genuine stores/free/return, without
replaying initialization/input events or assuming a source execution. -/
theorem execute {before : CC.Mem} {ctxBlock : CC.Block} {ctxOffset : CC.Integers.Ptrofs} {outer : CC.Cont}
    {ready : X86ProducerEntryReady.Result before ctxBlock ctxOffset outer} {rsp : X86ProducerPushRspPrefix.Result ready}
    {metadata : X86ProducerPushMetadataPrefix.Result rsp} {cache : X86ProducerPushCachePrefix.Result metadata}
    (complete : X86ProducerPushComplete.Result cache) :
    CC.Star (CC.Step2 ge)
      (.State producer X86ProducerBindLoop.firstCall (.Kseq X86ProducerContextSource.followingCalls outer)
        (X86ProducerCacheAllocation.allocation ge.genv_cenv before).1 ready.output ready.after) CC.E0
      (.State producer X86ProducerContextSource.followingCalls outer (X86ProducerCacheAllocation.allocation ge.genv_cenv before).1 ready.output complete.after) := by
  have called := X86ProducerPushCall.call before ready.after ready.output outer ready.entry
  have width := X86ProducerPushWidth.from_call ready.after (X86ProducerPushPrefix.wrapperCont ready) ready.entry.block
  have selected := X86ProducerPushDispatch.executes ready.entry.block (X86ProducerPushPrefix.wrapperCont ready) ready.after
  have body := X86ProducerPushBody.call ready.entry.block (X86ProducerPushPrefix.wrapperCont ready) ready.after
  have entered := X86ProducerPushBody.entry ready.after (X86ProducerPushPrefix.bodyCont ready) ready.entry.block
  have read := X86ProducerPushReadReturn.from_body ready (X86ProducerPushPrefix.bodyCont ready)
  have sp := rsp_run rsp
  have metaRun := metadata_run metadata
  obtain ⟨nc,cacheRun⟩ := cache_run cache
  obtain ⟨middle,reached,after,pointerStored,tagStored,returned,freed,rest⟩ :=
    X86ProducerPushReturn.from_cache cache
  have sameMiddle : middle = complete.middle :=
    Option.some.inj (pointerStored.symm.trans complete.pointer_stored)
  subst middle
  have sameReached : reached = complete.reached :=
    Option.some.inj (tagStored.symm.trans complete.tag_stored)
  subst reached
  have same : after = complete.after := Option.some.inj (freed.symm.trans complete.freed)
  subst after
  have dispatched := ((called.trans width).trans selected).trans body
  have loaded := (dispatched.trans entered).trans read
  have updated := star_trans (loaded.trans sp).sound metaRun
  simpa only [CC.E0, CC.Eapp, List.append_nil] using
    star_trans (star_trans updated cacheRun.sound) returned

theorem silent {before : CC.Mem} {ctxBlock : CC.Block} {ctxOffset : CC.Integers.Ptrofs} {outer : CC.Cont}
    {ready : X86ProducerEntryReady.Result before ctxBlock ctxOffset outer} {rsp : X86ProducerPushRspPrefix.Result ready}
    {metadata : X86ProducerPushMetadataPrefix.Result rsp} {cache : X86ProducerPushCachePrefix.Result metadata}
    (complete : X86ProducerPushComplete.Result cache) :
    CC.Star (CC.Step2 ge)
      (.State producer X86ProducerBindLoop.firstCall (.Kseq X86ProducerContextSource.followingCalls outer)
        (X86ProducerCacheAllocation.allocation ge.genv_cenv before).1 ready.output ready.after) CC.E0
      (.State producer X86ProducerContextSource.followingCalls outer (X86ProducerCacheAllocation.allocation ge.genv_cenv before).1 ready.output complete.after) := execute complete

end KProgFormal.ClightRefinement.X86ProducerPushLocal
