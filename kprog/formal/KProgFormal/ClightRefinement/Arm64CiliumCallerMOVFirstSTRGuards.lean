import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVInitializerPrefix
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVWidthPrefix
import KProgFormal.ClightRefinement.Arm64CiliumCallerSPPreindex
import KProgFormal.ClightRefinement.Arm64CiliumCallerStoreSuccessor

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVFirstSTRGuards
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerMOVInitializerPrefix (Resources Rights rights_frame)

/-- Separation follows from the current caller allocation and original local names. -/
structure Separation {m : CC.Mem} (r : Resources m) (i : Fin 2) : Prop where
  helper : r.scalars.block i ≠ r.helper.block
  base : r.scalars.block i ≠ r.base.block
  context : ∀ j : Fin 3,r.scalars.block i ≠ r.context.block j
  header : r.scalars.block i ≠ r.header.block

theorem separation {m : CC.Mem} (r : Resources m) (i : Fin 2) : Separation r i := by
  have distinct := (Arm64CiliumCallerMOVAllocation.storage m).2
  constructor
  · exact distinct _ _ _ _ (r.scalars.binding i) r.helper.binding
      ((by decide +kernel : ∀ j : Fin 2,Arm64CiliumCallerEntryScalars.name j ≠ ___a64_sim_helper_ctx) i)
  · exact distinct _ _ _ _ (r.scalars.binding i) r.base.binding
      ((by decide +kernel : ∀ j : Fin 2,Arm64CiliumCallerEntryScalars.name j ≠ ___a64_sim_helper_abi_base) i)
  · intro j
    exact distinct _ _ _ _ (r.scalars.binding i) (r.context.binding j)
      ((by decide +kernel : ∀ a : Fin 2,∀ b : Fin 3,
        Arm64CiliumCallerEntryScalars.name a ≠ Arm64CiliumCallerContextGPR.name b) i j)
  · exact distinct _ _ _ _ (r.scalars.binding i) r.header.binding
      ((by decide +kernel : ∀ j : Fin 2,Arm64CiliumCallerEntryScalars.name j ≠ ___a64_entry) i)

/-- All nine deterministic suffix pieces use exactly the preceding heap/temps. -/
theorem suffix_observed {m before : CC.Mem} (r : Resources m) (rights : Rights r before)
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
      (∀ i : Fin 2,CC.Mem.load (Arm64CiliumCallerEntryScalars.chunk i) finalMem (r.scalars.block i) 0 =
        some (Arm64CiliumCallerEntryScalars.value i)) ∧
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
  have finalScalars : ∀ i : Fin 2,
      CC.Mem.load (Arm64CiliumCallerEntryScalars.chunk i) finalMem (r.scalars.block i) 0 =
        some (Arm64CiliumCallerEntryScalars.value i) := by
    intro i
    have different := separation r i
    exact (loopBlocks _ different.header _ _).trans
      ((tailBlocks _ different.header _ _).trans
        ((nullBlocks _ different.header _ _).trans
          ((headerBlocks _ different.header _ _).trans
            ((contextBlocks _ different.context _ _).trans
              ((baseBlocks _ different.base _ _).trans
                ((helperBlocks _ different.helper _ _).trans (scalarReads i)))))))
  have run := (((((((tagRun.trans scalarRun).trans helperRun).trans baseRun).trans contextRun).trans headerRun).trans nullRun).trans tailRun).trans loopRun
  refine ⟨finalMem,finalLe,run,index,temps,loopReads,
    (fun i below => (loopTail i).trans (tailReads i below)),?_,finalScalars,
    (((((((tagFrame.trans scalarFrame).trans helperFrame).trans baseFrame).trans contextFrame).trans headerFrame).trans nullFrame).trans tailFrame).trans loopFrame,
    loopAccess.trans (tailAccess.trans (nullAccess.trans (headerAccess.trans (contextAccess.trans (baseAccess.trans (helperAccess.trans (scalarAccess.trans tagAccess))))))),
    loopNext.trans (tailNext.trans (nullNext.trans (headerNext.trans (contextNext.trans (baseNext.trans (helperNext.trans (scalarNext.trans tagNext)))))))⟩
  intro i below
  let slot : Fin 76 := ⟨i.val,by have := i.isLt;omega⟩
  exact (loopFixed i).trans ((tailOld slot).trans ((nullFixed i).trans (headerReads i below)))

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  Arm64CiliumCallerSPAlignment.resultEnv
    (Arm64CiliumCallerOperandGuard.resultEnv (Arm64CiliumCallerWidthPrefix.resultEnv le))

/-- Actual current-world helper and both guards, with the same heap. -/
theorem execute {m memory : CC.Mem} (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (reads : ∀ i : Fin 2,CC.Mem.load (Arm64CiliumCallerEntryScalars.chunk i) memory
      (scalars.block i) 0 = some (Arm64CiliumCallerEntryScalars.value i))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 46
      (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 le memory)
      (.State procedure Arm64CiliumCallerSPAlignment.tail
        (.Kloop1 Arm64CiliumCallerSPAlignment.body .Sbreak
          (.Kseq Arm64CiliumCallerMemOffsetPrefix.stage (Arm64CiliumCallerStoreSuccessor.continuation k)))
        (allocation m).1 (resultEnv le) memory) := by
  let outer := CC.Cont.Kloop1 Arm64CiliumCallerWidthPrefix.body .Sbreak
    (.Kseq Arm64CiliumCallerWidthPrefix.rest k)
  have widthRun := Arm64CiliumCallerMOVWidthPrefix.execute (m := m) (memory := memory) le k
  have guardRun := Arm64CiliumCallerOperandGuard.execute_in ge (allocation m).1
    (Arm64CiliumCallerWidthPrefix.resultEnv le) memory outer
  have alignmentRun := Arm64CiliumCallerSPAlignment.execute_in ge scalars reads
    (Arm64CiliumCallerOperandGuard.resultEnv (Arm64CiliumCallerWidthPrefix.resultEnv le))
    (Arm64CiliumCallerStoreSuccessor.continuation k)
  exact widthRun.trans (guardRun.trans alignmentRun)

theorem result_width (le : CC.TempEnv) :
    (resultEnv le).get ___a64_l_width = some (.Vint (8#32)) := by
  simp +decide only [resultEnv,Arm64CiliumCallerSPAlignment.resultEnv,
    Arm64CiliumCallerOperandGuard.resultEnv,Arm64CiliumCallerWidthPrefix.resultEnv,CC.PTree.gso,CC.PTree.gss]

/-- The original preindex arithmetic reaches the writer call, without executing its body. -/
theorem to_writer {m memory : CC.Mem} (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (reads : ∀ i : Fin 2,CC.Mem.load (Arm64CiliumCallerEntryScalars.chunk i) memory
      (scalars.block i) 0 = some (Arm64CiliumCallerEntryScalars.value i))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 59
      (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 le memory)
      (.State procedure Arm64CiliumCallerSPPreindex.call
        (.Kloop1 Arm64CiliumCallerSPPreindex.body .Sbreak
          (.Kloop1 Arm64CiliumCallerSPAlignment.body .Sbreak
            (.Kseq Arm64CiliumCallerMemOffsetPrefix.stage (Arm64CiliumCallerStoreSuccessor.continuation k))))
        (allocation m).1 (Arm64CiliumCallerSPPreindex.resultEnv (resultEnv le)) memory) :=
  (execute scalars reads le k).trans
    (Arm64CiliumCallerSPPreindex.execute_in ge scalars reads (resultEnv le)
      (.Kloop1 Arm64CiliumCallerSPAlignment.body .Sbreak
        (.Kseq Arm64CiliumCallerMemOffsetPrefix.stage (Arm64CiliumCallerStoreSuccessor.continuation k))))

/-- Suffix stores derive SP0/is_xdp1 at the actual reached heap; no final-read oracle. -/
theorem suffix_to_writer {m before : CC.Mem} (r : Resources m) (rights : Rights r before)
    (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (le : CC.TempEnv) (k : CC.Cont)
    (input : le.get _ctx = some (.Vptr ctx ofs)) :
    ∃ finalMem finalLe,InternalRun ge 742
      (.State procedure Arm64CiliumCallerVectorSource.after k (allocation m).1 le before)
      (.State procedure Arm64CiliumCallerSPPreindex.call
        (.Kloop1 Arm64CiliumCallerSPPreindex.body .Sbreak
          (.Kloop1 Arm64CiliumCallerSPAlignment.body .Sbreak
            (.Kseq Arm64CiliumCallerMemOffsetPrefix.stage (Arm64CiliumCallerStoreSuccessor.continuation k))))
        (allocation m).1 (Arm64CiliumCallerSPPreindex.resultEnv (resultEnv finalLe)) finalMem) ∧
      (∀ i : Fin 2,CC.Mem.load (Arm64CiliumCallerEntryScalars.chunk i) finalMem (r.scalars.block i) 0 =
        some (Arm64CiliumCallerEntryScalars.value i)) := by
  obtain ⟨finalMem,finalLe,run,index,temps,ptrs,tail,header,reads,frame,access,frontier⟩ :=
    suffix_observed r rights ctx ofs le k input
  exact ⟨finalMem,finalLe,run.trans (to_writer r.scalars reads finalLe k),reads⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVFirstSTRGuards
