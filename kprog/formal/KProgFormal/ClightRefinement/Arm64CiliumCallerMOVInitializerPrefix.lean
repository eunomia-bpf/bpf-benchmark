import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVVectorPointerLoop

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVInitializerPrefix
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)

/-- Actual allocated binding data for the deterministic suffix after the last callback. -/
structure Resources (m : CC.Mem) where
  tags : Arm64CiliumCallerStackTags.StackTagLocal m
  scalars : Arm64CiliumCallerEntryScalars.Locals m
  helper : Arm64CiliumCallerHelperSetup.Storage m
  base : Arm64CiliumCallerABIBase.Storage m
  context : Arm64CiliumCallerContextGPR.Storage m
  header : Arm64CiliumCallerHeaderSource.Header m
  sources : Arm64CiliumCallerHeaderSource.Sources m
  tail : Arm64CiliumCallerHeaderTailValues.Storage m
  vectors : Arm64CiliumCallerVectorSource.Storage m
  abi : Arm64CiliumCallerContext.ABI m

theorem resources (m : CC.Mem) : Nonempty (Resources m) := by
  obtain ⟨tags⟩ := Arm64CiliumCallerMOVStackTags.resources m
  obtain ⟨scalars⟩ := Arm64CiliumCallerMOVEntryScalars.resources m
  obtain ⟨helper⟩ := Arm64CiliumCallerMOVHelperSetup.resources m
  obtain ⟨base⟩ := Arm64CiliumCallerMOVABIBase.resources m
  obtain ⟨context⟩ := Arm64CiliumCallerMOVContextGPR.resources m
  obtain ⟨header⟩ := Arm64CiliumCallerMOVHeader.header_resources m
  obtain ⟨sources⟩ := Arm64CiliumCallerMOVHeader.source_resources m
  obtain ⟨tail⟩ := Arm64CiliumCallerMOVHeaderTailValues.resources m
  obtain ⟨vectors⟩ := Arm64CiliumCallerMOVVector.resources m
  obtain ⟨abi⟩ := Arm64CiliumCallerMOVContextWriteback.abi_storage m
  exact ⟨⟨tags,scalars,helper,base,context,header,sources,tail,vectors,abi⟩⟩

/-- Only the actual reached heap's selected local write rights; no initial access identity. -/
structure Rights {m : CC.Mem} (r : Resources m) (heap : CC.Mem) : Prop where
  tags : ∀ i : Fin 8,CC.Mem.validAccess heap .Mint8unsigned r.tags.block (i.val : Int) .Writable = true
  scalars : ∀ i : Fin 2,CC.Mem.validAccess heap (Arm64CiliumCallerEntryScalars.chunk i) (r.scalars.block i) 0 .Writable = true
  helper : CC.Mem.validAccess heap .Mint64 r.helper.block 0 .Writable = true
  base : CC.Mem.validAccess heap .Mint64 r.base.block 0 .Writable = true
  context : ∀ i : Fin 3,CC.Mem.validAccess heap (Arm64CiliumCallerContextGPR.chunk i) (r.context.block i) 0 .Writable = true
  fixed : ∀ i : Fin 12,CC.Mem.validAccess heap .Mint64 r.header.block (8*(i.val : Int)) .Writable = true
  null : ∀ i : Fin 64,CC.Mem.validAccess heap .Mint64 r.header.block (Arm64CiliumCallerHeaderVectorNullSource.offset i) .Writable = true
  tail : ∀ i : Fin 16,CC.Mem.validAccess heap (Arm64CiliumCallerHeaderTailSource.chunk i) r.header.block
    (Arm64CiliumCallerHeaderTailSource.offset i) .Writable = true

private theorem right_transport {before after : CC.Mem} (access : after.access = before.access)
    (c : CC.Chunk) (b : CC.Block) (o : Int) :
    CC.Mem.validAccess after c b o .Writable = CC.Mem.validAccess before c b o .Writable := by
  unfold CC.Mem.validAccess
  have range : CC.Mem.rangePerm after b o (o+CC.sizeChunk c) .Cur .Writable =
      CC.Mem.rangePerm before b o (o+CC.sizeChunk c) .Cur .Writable :=
    CC.Mem.rangePerm_congr (fun position => by simp only [CC.Mem.perm,access])
  rw [range]

/-- Actual stores prove this access frame; this is not a provider or initial-allocation premise. -/
theorem rights_frame {m before after : CC.Mem} {r : Resources m} (rights : Rights r before)
    (access : after.access = before.access) : Rights r after := by
  constructor
  · intro i;exact (right_transport access _ _ _).trans (rights.tags i)
  · intro i;exact (right_transport access _ _ _).trans (rights.scalars i)
  · exact (right_transport access _ _ _).trans rights.helper
  · exact (right_transport access _ _ _).trans rights.base
  · intro i;exact (right_transport access _ _ _).trans (rights.context i)
  · intro i;exact (right_transport access _ _ _).trans (rights.fixed i)
  · intro i;exact (right_transport access _ _ _).trans (rights.null i)
  · intro i;exact (right_transport access _ _ _).trans (rights.tail i)

/-- All nine deterministic suffix pieces use exactly the preceding heap/temps. -/
theorem suffix {m before : CC.Mem} (r : Resources m) (rights : Rights r before)
    (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (le : CC.TempEnv) (k : CC.Cont)
    (input : le.get _ctx = some (.Vptr ctx ofs)) :
    ∃ finalMem finalLe,InternalRun ge 683
        (.State procedure Arm64CiliumCallerVectorSource.after k (allocation m).1 le before)
        (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 finalLe finalMem) ∧
      finalLe.get _i = some (.Vint (32#32)) ∧
      (∀ id,id ≠ _i → finalLe.get id = le.get id) ∧
      Arm64CiliumCallerVectorPointerLoopSequence.Initialized r.header r.vectors finalMem 32 ∧
      Arm64CiliumCallerMOVHeaderTail.Initialized r.header r.tail finalMem 16 ∧
      Arm64CiliumCallerHeaderSequence.Initialized r.header r.sources finalMem 12 ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧ finalMem.nextblock = before.nextblock := by
  obtain ⟨a,tagRun,tagReads,tagBlocks,tagFrame,tagAccess,tagNext⟩ :=
    Arm64CiliumCallerMOVStackTags.execute r.tags rights.tags le k
  have ra := rights_frame rights tagAccess
  obtain ⟨b,scalarRun,scalarReads,scalarBlocks,scalarFrame,scalarAccess,scalarNext⟩ :=
    Arm64CiliumCallerMOVEntryScalars.execute r.scalars ra.scalars le k
  have rb := rights_frame ra scalarAccess
  obtain ⟨c,helperRun,helperStored,helperRead,helperBlocks,helperFrame,helperAccess,helperNext⟩ :=
    Arm64CiliumCallerMOVHelperSetup.execute r.helper rb.helper ctx ofs le k input
  have rc := rights_frame rb helperAccess
  obtain ⟨d,baseRun,baseStored,baseRead,baseBlocks,baseFrame,baseAccess,baseNext⟩ :=
    Arm64CiliumCallerMOVABIBase.execute r.base r.abi rc.base le k
  have rd := rights_frame rc baseAccess
  obtain ⟨e,contextRun,contextReads,contextBlocks,contextFrame,contextAccess,contextNext⟩ :=
    Arm64CiliumCallerMOVContextGPR.execute r.context rd.context ctx ofs le k input
  have re := rights_frame rd contextAccess
  obtain ⟨h,headerRun,headerReads,headerBlocks,headerFrame,headerAccess,headerNext⟩ :=
    Arm64CiliumCallerMOVHeader.execute r.header r.sources re.fixed le k
  have rh := rights_frame re headerAccess
  obtain ⟨n,nullRun,nullReads,nullFixed,nullBlocks,nullFrame,nullAccess,nullNext⟩ :=
    Arm64CiliumCallerMOVHeaderVectorNull.execute r.header rh.null le k
  have rn := rights_frame rh nullAccess
  obtain ⟨t,tailRun,tailReads,tailOld,tailBlocks,tailFrame,tailAccess,tailNext⟩ :=
    Arm64CiliumCallerMOVHeaderTail.execute r.header r.tail rn.tail le k
  have rt := rights_frame rn tailAccess
  have loopRights : ∀ (high : Bool) (i : Fin 32),CC.Mem.validAccess t .Mint64 r.header.block
      (Arm64CiliumCallerVectorPointerLoopSource.headerOffset high i) .Writable = true := by
    intro high i
    rw [← (Arm64CiliumCallerVectorPointerLoopSource.header_slots high i).1]
    exact rt.null (Arm64CiliumCallerVectorPointerLoopSource.slot high i)
  obtain ⟨finalMem,finalLe,loopRun,index,temps,loopReads,loopFixed,loopTail,loopBlocks,loopFrame,loopAccess,loopNext⟩ :=
    Arm64CiliumCallerMOVVectorPointerLoop.execute r.header r.vectors le k loopRights
  have run := (((((((tagRun.trans scalarRun).trans helperRun).trans baseRun).trans contextRun).trans headerRun).trans nullRun).trans tailRun).trans loopRun
  refine ⟨finalMem,finalLe,run,index,temps,loopReads,
    (fun i below => (loopTail i).trans (tailReads i below)),?_,
    (((((((tagFrame.trans scalarFrame).trans helperFrame).trans baseFrame).trans contextFrame).trans headerFrame).trans nullFrame).trans tailFrame).trans loopFrame,
    loopAccess.trans (tailAccess.trans (nullAccess.trans (headerAccess.trans (contextAccess.trans (baseAccess.trans (helperAccess.trans (scalarAccess.trans tagAccess))))))),
    loopNext.trans (tailNext.trans (nullNext.trans (headerNext.trans (contextNext.trans (baseNext.trans (helperNext.trans (scalarNext.trans tagNext)))))))⟩
  intro i below
  let slot : Fin 76 := ⟨i.val,by have := i.isLt;omega⟩
  exact (loopFixed i).trans ((tailOld slot).trans ((nullFixed i).trans (headerReads i below)))

/-- Actual64callback/store chain then the SAME deterministic683-step suffix. -/
theorem after_vectors {m before afterVectors : CC.Mem} (r : Resources m) {inputs : Fin 64 → BitVec 64} {trace : CC.Trace}
    (vectors : Arm64CiliumCallerMOVVectorSequence.Chain m r.vectors inputs 0 64 before trace afterVectors)
    (rights : Rights r afterVectors) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (le : CC.TempEnv) (k : CC.Cont)
    (input : le.get _ctx = some (.Vptr ctx ofs)) :
    ∃ finalMem finalLe,CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerFlags.vectorStart k (allocation m).1 le before) trace
        (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 finalLe finalMem) ∧
      finalLe.get _i = some (.Vint (32#32)) ∧
      Arm64CiliumCallerVectorPointerLoopSequence.Initialized r.header r.vectors finalMem 32 ∧
      Arm64CiliumCallerMOVHeaderTail.Initialized r.header r.tail finalMem 16 ∧
      Arm64CiliumCallerHeaderSequence.Initialized r.header r.sources finalMem 12 := by
  have nextInput : (Arm64CiliumCallerVectorSequence.finalTemps inputs 0 64 le).get _ctx = some (.Vptr ctx ofs) := by
    rw [Arm64CiliumCallerHelperSetup.vector_temps]
    exact input
  obtain ⟨finalMem,finalLe,run,index,temps,ptrs,tail,header,frame,access,frontier⟩ :=
    suffix r rights ctx ofs (Arm64CiliumCallerVectorSequence.finalTemps inputs 0 64 le) k nextInput
  refine ⟨finalMem,finalLe,?_,index,ptrs,tail,header⟩
  simpa only [CC.E0,CC.Eapp,List.append_nil] using
    star_trans (Arm64CiliumCallerMOVVectorSequence.whole vectors le k) run.sound

/-- Actual4flag/LR prefix feeds the exactvectorchain and reached rights, without providerframe. -/
theorem from_flags {m before beforeLR : CC.Mem} (r : Resources m) {flagInputs : Fin 4 → BitVec 64} {traceFlags : CC.Trace}
    (flags : Arm64CiliumCallerMOVFlags.Chain m flagInputs 0 4 before traceFlags beforeLR)
    (lr : Arm64CiliumCallerLink.LRLocal m)
    (lrRight : CC.Mem.validAccess beforeLR .Mint64 lr.block 0 .Writable = true)
    (inputs : Fin 64 → BitVec 64) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (le : CC.TempEnv) (k : CC.Cont)
    (input : le.get _ctx = some (.Vptr ctx ofs)) :
    ∃ beforeVectors,
      CC.Star (CC.Step2 ge) (.State procedure Arm64CiliumCallerInitializers.afterTables k (allocation m).1 le before) traceFlags
        (.State procedure Arm64CiliumCallerFlags.vectorStart k (allocation m).1
          (Arm64CiliumCallerFlagSequence.finalTemps flagInputs 0 4 le) beforeVectors) ∧
      ∀ (afterVectors : CC.Mem) (traceVectors : CC.Trace)
        (vectors : Arm64CiliumCallerMOVVectorSequence.Chain m r.vectors inputs 0 64 beforeVectors traceVectors afterVectors),
      Rights r afterVectors →
      ∃ finalMem finalLe,CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerInitializers.afterTables k (allocation m).1 le before) (CC.Eapp traceFlags traceVectors)
        (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 finalLe finalMem) ∧
      finalLe.get _i = some (.Vint (32#32)) ∧
      Arm64CiliumCallerVectorPointerLoopSequence.Initialized r.header r.vectors finalMem 32 ∧
      Arm64CiliumCallerMOVHeaderTail.Initialized r.header r.tail finalMem 16 ∧
      Arm64CiliumCallerHeaderSequence.Initialized r.header r.sources finalMem 12 := by
  obtain ⟨beforeVectors,run,read,blocks,frame,access,frontier⟩ :=
    Arm64CiliumCallerMOVLRPlaceholder.from_flags flags lr lrRight le k
  refine ⟨beforeVectors,run,?_⟩
  intro afterVectors traceVectors vectors rights
  have flagInput : (Arm64CiliumCallerFlagSequence.finalTemps flagInputs 0 4 le).get _ctx = some (.Vptr ctx ofs) := by
    rw [Arm64CiliumCallerHelperSetup.flag_temps]
    exact input
  obtain ⟨finalMem,finalLe,full,index,ptrs,tail,header⟩ :=
    after_vectors r vectors rights ctx ofs (Arm64CiliumCallerFlagSequence.finalTemps flagInputs 0 4 le) k flagInput
  exact ⟨finalMem,finalLe,star_trans run full,index,ptrs,tail,header⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVInitializerPrefix
