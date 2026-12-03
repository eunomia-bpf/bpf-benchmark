import KProgFormal.ClightRefinement.X86ProducerPushMetadataSelect
import KProgFormal.ClightRefinement.X86ProducerPushMetadataClear
import KProgFormal.ClightRefinement.X86ProducerPushMetadataCurrent

noncomputable section
namespace KProgFormal.ClightRefinement.X86ProducerPushMetadataExecute
open X86ProducerLayout (ge)
open X86ProducerPushBody (handler allocation)
open X86ProducerPushStackSource (prepareCont storage outerCont)

def selection {before : CC.Mem} {ctxBlock : CC.Block} {ctxOffset : CC.Integers.Ptrofs} {outer : CC.Cont}
    (ready : X86ProducerEntryReady.Result before ctxBlock ctxOffset outer) (k : CC.Cont) (memory : CC.Mem) :=
  X86ProducerPushMetadataSelect.certificate ready (prepareCont k) memory

def temps {before : CC.Mem} {ctxBlock : CC.Block} {ctxOffset : CC.Integers.Ptrofs} {outer : CC.Cont}
    (ready : X86ProducerEntryReady.Result before ctxBlock ctxOffset outer) (k : CC.Cont) (memory : CC.Mem) : CC.TempEnv :=
  X86ProducerPushMetadataClear.temps (selection ready k memory).output (ready.sources 8).block (ready.sources 7).block 0 0 0

/-- Finish the real slot5 loop, prepare loop and source sequence into the
original storage loop; no break or control transition is omitted. -/
theorem resume (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem) :
    InternalRun ge 5
      (.State handler .Sskip (X86ProducerPushMetadataSource.continuation 5 (prepareCont k)) e le memory)
      (.State handler storage (outerCont k) e le memory) := by
  apply internalRun_of_steps
  all_goals simp only [steps, InternalPath, InternalState, CC.doStep,
    X86ProducerPushMetadataSource.continuation, prepareCont, CC.E0, CC.Eapp, List.nil_append, true_and]

/-- Actual stack preparation/width, all six overlap guards and both selected
slot5 stores compose to the real storage loop on the SAME RSP-prefix heap.
The only inputs are the already constructed producer/source result. -/
theorem from_rsp {before : CC.Mem} {ctxBlock : CC.Block} {ctxOffset : CC.Integers.Ptrofs} {outer : CC.Cont}
    {ready : X86ProducerEntryReady.Result before ctxBlock ctxOffset outer}
    (result : X86ProducerPushRspPrefix.Result ready) (k : CC.Cont) :
    ∃ middle after, CC.Mem.store .Mint64 result.after (ready.sources 8).block 0 (.Vlong (X86ProducerPushMetadataClear.clearedWord 0)) = some middle ∧
    CC.Mem.store CC.Mptr middle (ready.sources 7).block 0 (.Vlong 0) = some after ∧
    CC.Star (CC.Step2 ge)
      (.State handler X86ProducerPushRspSource.stackLoop k (allocation ready.after).1 (X86ProducerPushRspPrefix.temps ready) result.after) CC.E0
      (.State handler storage (outerCont k) (allocation ready.after).1 (temps ready k result.after) after) ∧
    CC.Mem.load .Mint64 after (ready.sources 8).block 0 = some (.Vlong (X86ProducerPushMetadataClear.clearedWord 0)) ∧
    CC.Mem.load CC.Mptr after (ready.sources 7).block 0 = some (.Vlong 0) ∧
    (∀ c ofs, CC.Mem.load c after ready.entry.block ofs = CC.Mem.load c result.after ready.entry.block ofs) ∧
    (∀ c ofs, CC.Mem.load c after ready.gprs.block ofs = CC.Mem.load c result.after ready.gprs.block ofs) ∧
    (∀ c ofs, CC.Mem.load c after (ready.sources 1).block ofs = CC.Mem.load c result.after (ready.sources 1).block ofs) ∧
    X86ReleaseProvider.View after ready.entry.block (ready.sources 1).block 0 ∧
    X86CallFrameComplete.View after ready.entry.block (X86ProducerHeaderViews.ghosts ready.sources) ∧
    FrameBelow before.nextblock ready.stackOutcome.supplied after ∧
    (∀ c b ofs, b.toNat < before.nextblock.toNat → CC.Mem.load c after b ofs = CC.Mem.load c before b ofs) ∧
    after.access = result.after.access ∧ after.nextblock = result.after.nextblock := by
  have selected := X86ProducerPushMetadataSelect.executes ready (prepareCont k) result.after
  rw [X86ProducerPushMetadataSelect.source_continuation] at selected
  have sourceInputs := X86ProducerPushMetadataSelect.inputs ready (prepareCont k) result.after
  have safe := ready.separated.2.2 5
  have tagRead : CC.Mem.load CC.Mptr result.after ready.entry.block 64 = some (.Vptr (ready.sources 8).block 0) := result.ghost_view.tags 5
  have pointerRead : CC.Mem.load CC.Mptr result.after ready.entry.block 56 = some (.Vptr (ready.sources 7).block 0) := result.ghost_view.pointers 5
  have different := X86ProducerGprStage.local_separate before ready.gprs (ready.sources 8) (by decide +kernel)
  have live : (ready.sources 8).block.toNat < ready.after.nextblock.toNat := by
    rw [ready.frontier]
    exact (ready.sources 8).owned
  have wordRead : CC.Mem.load .Mint64 result.after (ready.sources 8).block 0 = some (.Vlong (0#64)) :=
    (result.outside .Mint64 _ 0 (Ne.symm different)).trans
      (((X86ProducerPushBody.entry_frame ready.after).2.load .Mint64 _ 0 live).trans (ready.shared_word _))
  obtain ⟨middle,after,tagStored,pointerStored,cleared,tagBack,pointerBack,access,frontier,frame⟩ :=
    X86ProducerPushMetadataClear.execute (allocation ready.after).1 (selection ready k result.after).output
      (X86ProducerPushMetadataSource.continuation 5 (prepareCont k)) result.after ready.entry.block
      (ready.sources 8).block (ready.sources 7).block 0 0 0 sourceInputs.1 tagRead pointerRead wordRead safe.1 safe.2.2
      (X86ProducerGhostStore.nonvolatile _) (X86ProducerGhostStore.nonvolatile _)
      (result.ghost_view.tag_rights 5) (result.ghost_view.pointer_rights 5)
  have current := X86ProducerPushMetadataCurrent.preserve result tagStored pointerStored
  have full := star_trans (star_trans (star_trans
    (X86ProducerPushStackWidth.from_rsp result k).sound selected.sound) cleared)
    (resume (allocation ready.after).1 (temps ready k result.after) k after).sound
  exact ⟨middle,after,tagStored,pointerStored,full,tagBack,pointerBack,current⟩

/-- Original binding, width selector and saved RBX remain the actual inputs
to the following storage loop after both metadata assignments. -/
theorem inputs {before : CC.Mem} {ctxBlock : CC.Block} {ctxOffset : CC.Integers.Ptrofs} {outer : CC.Cont}
    (ready : X86ProducerEntryReady.Result before ctxBlock ctxOffset outer) (k : CC.Cont) (memory : CC.Mem) :
    (temps ready k memory).get X86_program_profile_bpf.___x86_bind = some (.Vptr ready.entry.block 0) ∧
    (temps ready k memory).get X86_program_profile_bpf.___x86_l_pp_width = some (.Vint (8#32)) ∧
    (temps ready k memory).get X86_program_profile_bpf.___x86_l_pp_value = some (.Vlong (ready.values 3)) := ⟨rfl,rfl,rfl⟩

end KProgFormal.ClightRefinement.X86ProducerPushMetadataExecute
