import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkExit
import KProgFormal.ClightRefinement.Arm64CiliumCallerGPRView

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkView
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation token LRLocal)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerTables (Table Cell)
open Arm64CiliumCallerLinkedInitializers (Initialized)
open Arm64CiliumCallerHeaderSource (Header Sources)

/-- Keep the SAME complete51-step execution and all its stores/resources,
adding the original header frame and actual consumer's new CODE9 read. -/
structure Result {m : CC.Mem} (header : Header m) (sources : Sources m)
    (words : Table false m) (tags : Table true m) (word : Cell false m) (tag : Cell true m)
    (le : CC.TempEnv) (k : CC.Cont) (before after : CC.Mem) where
  lr : LRLocal m
  afterLR : CC.Mem
  afterWord : CC.Mem
  spBlock : CC.Block
  oldSP : CC.Val
  run : InternalRun ge 51
    (.State procedure Arm64CiliumCallerLink.site k (allocation m).1 le before)
    (.State procedure .Sskip k (allocation m).1
      (Arm64CiliumCallerLinkedLinkExit.finalTemps le oldSP word.block tag.block) after)
  lrStore : CC.Mem.store .Mint64 before lr.block 0 (.Vlong token) = some afterLR
  wordStore : CC.Mem.store .Mint64 afterLR word.block 0 (.Vlong token) = some afterWord
  tagStore : CC.Mem.store .Mint8unsigned afterWord tag.block 0 (.Vint (9#32)) = some after
  lrRead : CC.Mem.load .Mint64 after lr.block 0 = some (.Vlong token)
  wordRead : CC.Mem.load .Mint64 after word.block 0 = some (.Vlong token)
  tagRead : CC.Mem.load .Mint8unsigned after tag.block 0 = some (.Vint (9#32))
  spRead : CC.Mem.load .Mint64 afterLR spBlock 0 = some oldSP
  wordEntry : Initialized false m after words word
  tagEntry : Initialized true m after tags tag
  headerFrame : ∀ c o,CC.Mem.load c after header.block o = CC.Mem.load c before header.block o
  headerReads : Arm64CiliumCallerHeaderSequence.Initialized header sources after 12
  gpr : Arm64EntryMemory.gpr after.nextblock after (.Vptr header.block 0) 30 =
    some (.Vlong token,.Vint (9#32))
  caller : FrameBelow m.nextblock before after
  access : after.access = before.access
  frontier : after.nextblock = before.nextblock

/-- The actual current header and actual linked initializer resources feed
ONE original LINK execution. No final GPR relation or successful reader is
assumed. Allocator separation frames the fresh header through all3 stores. -/
theorem execute {m before : CC.Mem} (header : Header m) (sources : Sources m)
    (words : Table false m) (tags : Table true m) (word : Cell false m) (tag : Cell true m)
    (wordEntry : Initialized false m before words word)
    (tagEntry : Initialized true m before tags tag)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized header sources before 12)
    (access : before.access = (allocation m).2.access) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ after,Nonempty (Result header sources words tags word tag le k before after) := by
  obtain ⟨lr,afterLR,afterWord,after,spBlock,oldSP,run,lrStore,wordStore,tagStore,
      lrRead,wordRead,tagRead,spRead,⟨wordFinal⟩,⟨tagFinal⟩,caller,kept,next⟩ :=
    Arm64CiliumCallerLinkedLinkExit.execute words tags word tag wordEntry tagEntry access le k
  have lrDifferent : header.block ≠ lr.block := by
    apply (allocated_local_storage (Arm64CiliumCallerLink.allocated m)).2
      _ _ _ _ header.binding lr.binding
    decide +kernel
  have wordDifferent : header.block ≠ word.block := by
    apply (allocated_local_storage (Arm64CiliumCallerLink.allocated m)).2
      _ _ _ _ header.binding word.binding
    decide +kernel
  have tagDifferent : header.block ≠ tag.block := by
    apply (allocated_local_storage (Arm64CiliumCallerLink.allocated m)).2
      _ _ _ _ header.binding tag.binding
    decide +kernel
  have headerFrame (c : CC.Chunk) (o : Int) :
      CC.Mem.load c after header.block o = CC.Mem.load c before header.block o :=
    (CC.Mem.load_store_other tagStore c header.block o (.inl tagDifferent)).trans
      ((CC.Mem.load_store_other wordStore c header.block o (.inl wordDifferent)).trans
        (CC.Mem.load_store_other lrStore c header.block o (.inl lrDifferent)))
  have headerFinal : Arm64CiliumCallerHeaderSequence.Initialized header sources after 12 :=
    fun i below => (headerFrame .Mint64 (8*(i.val : Int))).trans (headerReads i below)
  have wordHeader := headerFinal 0 (by decide)
  have tagHeader := headerFinal 1 (by decide)
  have wordBlock : sources.block 0 = words.block := Arm64CiliumCallerGPRView.table_blocks sources false words
  have tagBlock : sources.block 1 = tags.block := Arm64CiliumCallerGPRView.table_blocks sources true tags
  rw [wordBlock] at wordHeader
  rw [tagBlock] at tagHeader
  change CC.Mem.load .Mint64 after header.block 0 = some (.Vptr words.block 0) at wordHeader
  change CC.Mem.load .Mint64 after header.block 8 = some (.Vptr tags.block 0) at tagHeader
  have wordSlot : CC.Mem.load .Mint64 after words.block 240 = some (.Vptr word.block 0) := by
    rw [wordFinal.frame]
    exact CC.Mem.load_store_same wordFinal.stored
  have tagSlot : CC.Mem.load .Mint64 after tags.block 240 = some (.Vptr tag.block 0) := by
    rw [tagFinal.frame]
    exact CC.Mem.load_store_same tagFinal.stored
  have read : Arm64EntryMemory.gpr after.nextblock after (.Vptr header.block 0) 30 =
      some (.Vlong token,.Vint (9#32)) := by
    apply Arm64ProducerGprView.gpr_readback after header.block words.block tags.block
      word.block tag.block 30 (.Vlong token) (.Vint (9#32))
    · change CC.Mem.load .Mint64 after header.block 0 = _
      exact wordHeader
    · change CC.Mem.load .Mint64 after header.block 8 = _
      exact tagHeader
    · change CC.Mem.load .Mint64 after words.block 240 = _
      exact wordSlot
    · change CC.Mem.load .Mint64 after tags.block 240 = _
      exact tagSlot
    · exact wordRead
    · exact tagRead
  exact ⟨after,⟨⟨lr,afterLR,afterWord,spBlock,oldSP,run,lrStore,wordStore,tagStore,
    lrRead,wordRead,tagRead,spRead,wordFinal,tagFinal,headerFrame,headerFinal,read,caller,kept,next⟩⟩⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkView
