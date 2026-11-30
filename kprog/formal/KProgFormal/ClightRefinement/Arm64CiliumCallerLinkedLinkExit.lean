import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedTableWrites

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkExit
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation token)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerTables
open Arm64CiliumCallerLinkedInitializers (Initialized)

/-- The actual reg30 branch has literal30==32,so it skips stack release.
Both original do-while loop continuations are then discharged. -/
theorem finish (m : CC.Mem) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 6
      (.State procedure .Sskip
        (.Kseq Arm64CiliumCallerWriterGuard.afterStores
          (Arm64CiliumCallerWriter.continuation (Arm64CiliumCallerWriter.outerContinuation k)))
        e le m)
      (.State procedure .Sskip k e le m) := by
  have condition : CC.doEvalExpr ge e le m
      (.Ebinop .Oeq (.Econst_int (CC.Integers.Int.repr 30) CC.tuint)
        (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint) =
      some (.Vint (0#32)) := rfl
  have run : steps ge 6
      (.State procedure .Sskip
        (.Kseq Arm64CiliumCallerWriterGuard.afterStores
          (Arm64CiliumCallerWriter.continuation (Arm64CiliumCallerWriter.outerContinuation k)))
        e le m) = some (CC.E0,.State procedure .Sskip k e le m) := by
    simp only [steps,CC.doStep,Arm64CiliumCallerWriterGuard.afterStores,condition,
      Arm64CiliumCallerWriter.continuation,Arm64CiliumCallerWriter.outerContinuation]
    rfl
  have path : InternalPath ge 6
      (.State procedure .Sskip
        (.Kseq Arm64CiliumCallerWriterGuard.afterStores
          (Arm64CiliumCallerWriter.continuation (Arm64CiliumCallerWriter.outerContinuation k)))
        e le m) := by
    simp [InternalPath,InternalState,CC.doStep,Arm64CiliumCallerWriterGuard.afterStores,
      condition,Arm64CiliumCallerWriter.continuation,Arm64CiliumCallerWriter.outerContinuation]
    trivial
  exact internalRun_of_steps path run

noncomputable def finalTemps (le : CC.TempEnv) (oldSP : CC.Val)
    (word tag : CC.Block) : CC.TempEnv :=
  ((Arm64CiliumCallerWriterGuard.temps (le.set ___a64_write_old_sp oldSP)).set
    _t'12938 (.Vptr word 0)).set _t'12937 (.Vptr tag 0)

/-- The whole original inline LINK executes in the actual linked world.
Both current table resources retain their actual linked initializer traces.
This is a local site result: reaching the site from entry is still open. -/
theorem execute {m before : CC.Mem} (words : Table false m) (tags : Table true m)
    (word : Cell false m) (tag : Cell true m)
    (wordEntry : Initialized false m before words word)
    (tagEntry : Initialized true m before tags tag)
    (access : before.access = (allocation m).2.access)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ lr : Arm64CiliumCallerLink.LRLocal m, ∃ afterLR afterWord after spBlock oldSP,
      InternalRun ge 51
        (.State procedure Arm64CiliumCallerLink.site k (allocation m).1 le before)
        (.State procedure .Sskip k (allocation m).1 (finalTemps le oldSP word.block tag.block) after) ∧
      CC.Mem.store .Mint64 before lr.block 0 (.Vlong token) = some afterLR ∧
      CC.Mem.store .Mint64 afterLR word.block 0 (.Vlong token) = some afterWord ∧
      CC.Mem.store .Mint8unsigned afterWord tag.block 0 (.Vint (9#32)) = some after ∧
      CC.Mem.load .Mint64 after lr.block 0 = some (.Vlong token) ∧
      CC.Mem.load .Mint64 after word.block 0 = some (.Vlong token) ∧
      CC.Mem.load .Mint8unsigned after tag.block 0 = some (.Vint (9#32)) ∧
      CC.Mem.load .Mint64 afterLR spBlock 0 = some oldSP ∧
      Nonempty (Initialized false m after words word) ∧
      Nonempty (Initialized true m after tags tag) ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧
      after.nextblock = before.nextblock := by
  obtain ⟨lr⟩ := Arm64CiliumCallerLink.lr_local m
  obtain ⟨afterLR,spBlock,oldSP,firstRun,lrStore,lrRead,spRead,lrFrame,lrAccess,lrNext⟩ :=
    Arm64CiliumCallerLinkedWriter.advance lr access le k
  have tableLR (which : Bool) (table : Table which m) : table.block ≠ lr.block := by
    apply (allocated_local_storage (Arm64CiliumCallerLink.allocated m)).2
      _ _ _ _ table.binding lr.binding
    cases which <;> decide +kernel
  have wordEntryLR := Arm64CiliumCallerLinkedTableWrites.after_store wordEntry lrStore (tableLR false words)
  have tagEntryLR := Arm64CiliumCallerLinkedTableWrites.after_store tagEntry lrStore (tableLR true tags)
  obtain ⟨afterWord,after,writes,wordStore,tagStore,wordRead,tagRead,wordFinal,tagFinal,
      writeFrame,writeAccess,writeNext⟩ :=
    Arm64CiliumCallerLinkedTableWrites.execute words tags word tag wordEntryLR tagEntryLR
      (lrAccess.trans access) (le.set ___a64_write_old_sp oldSP)
      (.Kseq Arm64CiliumCallerWriterGuard.afterStores
        (Arm64CiliumCallerWriter.continuation (Arm64CiliumCallerWriter.outerContinuation k)))
  have wordLR : lr.block ≠ word.block := by
    apply (allocated_local_storage (Arm64CiliumCallerLink.allocated m)).2
      _ _ _ _ lr.binding word.binding
    decide +kernel
  have tagLR : lr.block ≠ tag.block := by
    apply (allocated_local_storage (Arm64CiliumCallerLink.allocated m)).2
      _ _ _ _ lr.binding tag.binding
    decide +kernel
  have lrFinal : CC.Mem.load .Mint64 after lr.block 0 = some (.Vlong token) :=
    (CC.Mem.load_store_other tagStore .Mint64 lr.block 0 (.inl tagLR)).trans
      ((CC.Mem.load_store_other wordStore .Mint64 lr.block 0 (.inl wordLR)).trans lrRead)
  have last := finish after (allocation m).1 (finalTemps le oldSP word.block tag.block) k
  have run : InternalRun ge 51
      (.State procedure Arm64CiliumCallerLink.site k (allocation m).1 le before)
      (.State procedure .Sskip k (allocation m).1 (finalTemps le oldSP word.block tag.block) after) :=
    (firstRun.trans writes).trans last
  exact ⟨lr,afterLR,afterWord,after,spBlock,oldSP,run,lrStore,wordStore,tagStore,lrFinal,
    wordRead,tagRead,spRead,wordFinal,tagFinal,lrFrame.trans writeFrame,
    writeAccess.trans lrAccess,writeNext.trans lrNext⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkExit
