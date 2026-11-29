import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVFirstSTRGuards
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSPWriter

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSPInitializer
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerMOVInitializerPrefix (Resources Rights rights_frame)

noncomputable def continuation (k : CC.Cont) : CC.Cont :=
  .Kloop1 Arm64CiliumCallerSPPreindex.body .Sbreak
    (.Kloop1 Arm64CiliumCallerSPAlignment.body .Sbreak
      (.Kseq Arm64CiliumCallerMemOffsetPrefix.stage (Arm64CiliumCallerStoreSuccessor.continuation k)))

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  Arm64CiliumCallerSPPreindex.resultEnv (Arm64CiliumCallerMOVFirstSTRGuards.resultEnv le)

theorem temp_frame (le : CC.TempEnv) :
    (resultEnv le).get _ctx = le.get _ctx ∧ (resultEnv le).get _i = le.get _i := by
  constructor
  all_goals
    simp +decide only [resultEnv,Arm64CiliumCallerSPPreindex.resultEnv,
      Arm64CiliumCallerMOVFirstSTRGuards.resultEnv,Arm64CiliumCallerSPAlignment.resultEnv,
      Arm64CiliumCallerOperandGuard.resultEnv,Arm64CiliumCallerWidthPrefix.resultEnv,CC.PTree.gso]

/-- The actual suffix derives the readbacks and selected write right used by the same writer. -/
theorem execute {m before : CC.Mem} (r : Resources m) (rights : Rights r before)
    (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (le : CC.TempEnv) (k : CC.Cont)
    (input : le.get _ctx = some (.Vptr ctx ofs)) :
    ∃ initialized finalLe,∃ written : Arm64CiliumCallerSPWriteMemory.Store
        (before := initialized) r.header r.sources r.scalars,
      InternalRun ge 786
        (.State procedure Arm64CiliumCallerVectorSource.after k (allocation m).1 le before)
        (.State procedure .Sskip (continuation k) (allocation m).1 (resultEnv finalLe) written.after) ∧
      (resultEnv finalLe).get _i = some (.Vint (32#32)) ∧
      (resultEnv finalLe).get _ctx = some (.Vptr ctx ofs) ∧
      Arm64CiliumCallerVectorPointerLoopSequence.Initialized r.header r.vectors written.after 32 ∧
      Arm64CiliumCallerMOVHeaderTail.Initialized r.header r.tail written.after 16 ∧
      Arm64CiliumCallerHeaderSequence.Initialized r.header r.sources written.after 12 ∧
      CC.Mem.load .Mint64 written.after (r.scalars.block 0) 0 = some (.Vlong Arm64CiliumCallerSPPreindex.delta) ∧
      CC.Mem.load .Mint8unsigned written.after (r.scalars.block 1) 0 = some (.Vint (1#32)) ∧
      Arm64EntryMemory.borrowed written.after.nextblock .Mint64 written.after (.Vptr r.header.block 0)
        Arm64Program._sp = some (.Vlong Arm64CiliumCallerSPPreindex.delta) ∧
      FrameBelow m.nextblock before written.after ∧ written.after.access = before.access ∧
      written.after.nextblock = before.nextblock := by
  obtain ⟨initialized,finalLe,suffix,index,temps,ptrs,tail,header,reads,frame,access,frontier⟩ :=
    Arm64CiliumCallerMOVFirstSTRGuards.suffix_observed r rights ctx ofs le k input
  have writable : CC.Mem.validAccess initialized .Mint64 (r.scalars.block 0) 0 .Writable = true :=
    (rights_frame rights access).scalars 0
  have guards := Arm64CiliumCallerMOVFirstSTRGuards.to_writer r.scalars reads finalLe k
  obtain ⟨written,writer,borrowed⟩ := Arm64CiliumCallerMOVSPWriter.resume r.header r.sources r.scalars
    writable header (reads 0) (Arm64CiliumCallerMOVFirstSTRGuards.resultEnv finalLe) (continuation k)
  have headerDifferent : r.header.block ≠ r.scalars.block 0 :=
    Ne.symm (Arm64CiliumCallerMOVFirstSTRGuards.separation r 0).header
  have scalarDifferent : r.scalars.block 1 ≠ r.scalars.block 0 :=
    (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _ (r.scalars.binding 1) (r.scalars.binding 0)
      (by decide +kernel : Arm64CiliumCallerEntryScalars.name 1 ≠ Arm64CiliumCallerEntryScalars.name 0)
  have pointerFrame := written.otherBlocks r.header.block headerDifferent
  have inputFinal : finalLe.get _ctx = some (.Vptr ctx ofs) :=
    (temps _ctx (by decide +kernel : _ctx ≠ _i)).trans input
  refine ⟨initialized,finalLe,written,suffix.trans (guards.trans writer),
    (temp_frame finalLe).2.trans index,(temp_frame finalLe).1.trans inputFinal,?_,?_,written.pointers,
    written.read,(written.otherBlocks _ scalarDifferent .Mint8unsigned 0).trans (reads 1),borrowed,
    frame.trans written.caller,written.access.trans access,written.frontier.trans frontier⟩
  · intro high i below
    exact (pointerFrame _ _).trans (ptrs high i below)
  · intro i below
    exact (pointerFrame _ _).trans (tail i below)

/-- The exact actual vector callback chain feeds the constructive 786-step suffix and writer. -/
theorem after_vectors {m before afterVectors : CC.Mem} (r : Resources m)
    {inputs : Fin 64 → BitVec 64} {trace : CC.Trace}
    (vectors : Arm64CiliumCallerMOVVectorSequence.Chain m r.vectors inputs 0 64 before trace afterVectors)
    (rights : Rights r afterVectors) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (le : CC.TempEnv) (k : CC.Cont)
    (input : le.get _ctx = some (.Vptr ctx ofs)) :
    ∃ initialized finalLe,∃ written : Arm64CiliumCallerSPWriteMemory.Store
        (before := initialized) r.header r.sources r.scalars,
      CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerFlags.vectorStart k (allocation m).1 le before) trace
        (.State procedure .Sskip (continuation k) (allocation m).1 (resultEnv finalLe) written.after) ∧
      (resultEnv finalLe).get _i = some (.Vint (32#32)) ∧
      (resultEnv finalLe).get _ctx = some (.Vptr ctx ofs) ∧
      Arm64CiliumCallerHeaderSequence.Initialized r.header r.sources written.after 12 ∧
      Arm64EntryMemory.borrowed written.after.nextblock .Mint64 written.after (.Vptr r.header.block 0)
        Arm64Program._sp = some (.Vlong Arm64CiliumCallerSPPreindex.delta) := by
  have nextInput : (Arm64CiliumCallerVectorSequence.finalTemps inputs 0 64 le).get _ctx = some (.Vptr ctx ofs) := by
    rw [Arm64CiliumCallerHelperSetup.vector_temps]
    exact input
  obtain ⟨initialized,finalLe,written,run,index,context,ptrs,tail,header,sp,xdp,borrowed,frame,access,frontier⟩ :=
    execute r rights ctx ofs (Arm64CiliumCallerVectorSequence.finalTemps inputs 0 64 le) k nextInput
  refine ⟨initialized,finalLe,written,?_,index,context,header,borrowed⟩
  simpa only [CC.E0,CC.Eapp,List.append_nil] using
    star_trans (Arm64CiliumCallerMOVVectorSequence.whole vectors le k) run.sound

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSPInitializer
