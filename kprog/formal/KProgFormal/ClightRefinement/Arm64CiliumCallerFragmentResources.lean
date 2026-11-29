import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSelectedWrite

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerFragmentResources
open Arm64CiliumCallerLink (allocation)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

noncomputable def blocks {m : CC.Mem} (words : Cells false m) (tags : Cells true m) : Bool → Fin 31 → CC.Block :=
  fun which => if which then tags.block else words.block

/-- Construct the original MOV's inputs from the actual current header,
borrowed tables, allocated bindings and individual current source loads. -/
theorem views {m memory : CC.Mem} (entry : Header m) (sources : Sources m)
    (words : Table false m) (tags : Table true m) (wordCells : Cells false m) (tagCells : Cells true m)
    (vectors : Arm64CiliumCallerVectorSource.Storage m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources memory 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 memory words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 memory tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0))
    (pointers : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors memory 32)
    (oldSP : CC.Val) (spRead : CC.Mem.load .Mint64 memory (sources.block 5) 0 = some oldSP)
    (ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (word0 : CC.Mem.load .Mint64 memory (wordCells.block 0) 0 = some (.Vptr ctx ofs))
    (tag0 : CC.Mem.load .Mint8unsigned memory (tagCells.block 0) 0 = some (.Vint (1#32))) :
    Arm64CiliumCallerMOVWrite.Resources (allocation m).1 memory entry.block (sources.block 5) words.block
      (wordCells.block 19) tags.block (tagCells.block 19) oldSP ∧
    Arm64CiliumCallerMOVContext.TableBinding (allocation m).1 words.block ∧
    Arm64CiliumCallerMOVRegisters.Extra (allocation m).1 memory entry.block (sources.block 5) vectors.block
      (fun i => sources.block (Arm64ProducerEntryView.flagIndex i)) ∧
    Arm64CiliumCallerMOVGPRFrame.Cells (allocation m).1 memory words.block tags.block (blocks wordCells tagCells) ∧
    Arm64CiliumCallerMOVReaders.Reads memory entry.block words.block (wordCells.block 0) tags.block (tagCells.block 0) ctx ofs := by
  have wordRoot := headerReads 0 (by decide)
  have tagRoot := headerReads 1 (by decide)
  have wordBlock : sources.block 0 = words.block := Arm64CiliumCallerGPRView.table_blocks sources false words
  have tagBlock : sources.block 1 = tags.block := Arm64CiliumCallerGPRView.table_blocks sources true tags
  rw [wordBlock] at wordRoot
  rw [tagBlock] at tagRoot
  have stack : CC.Mem.load .Mint64 memory entry.block 40 = some (.Vptr (sources.block 5) 0) := headerReads 5 (by decide)
  refine ⟨?_,words.binding,?_,?_,?_⟩
  · exact ⟨entry.binding,wordCells.binding 19,tagCells.binding 19,tags.binding,stack,spRead,
      wordRoot,wordSlots 19,tagRoot,tagSlots 19⟩
  · refine ⟨sources.binding 5,?_,?_,vectors.binding,?_⟩
    · intro i;exact sources.binding (Arm64ProducerEntryView.flagIndex i)
    · intro i;exact headerReads (Arm64ProducerEntryView.flagIndex i) (Arm64ProducerEntryView.flagIndex i).isLt
    · intro high i;exact pointers high i i.isLt
  · constructor
    · intro which i;cases which <;> simp only [blocks,Bool.false_eq_true,ite_false,ite_true]
      · exact wordCells.binding i
      · exact tagCells.binding i
    · intro which i;cases which <;> simp only [blocks,Bool.false_eq_true,ite_false,ite_true]
      · exact wordSlots i
      · exact tagSlots i
  · exact ⟨wordRoot,wordSlots 0,tagRoot,tagSlots 0,word0,tag0⟩

/-- Each actual ADRP store retains every individual current permission query. -/
theorem adrp_right {m before : CC.Mem} {words : Cells false m} {tags : Cells true m}
    (stores : Arm64CiliumCallerMOVADRPWrite.Stores before words tags)
    (chunk : CC.Chunk) (b : CC.Block) (o : Int) (permission : CC.Permission) :
    CC.Mem.validAccess stores.after chunk b o permission = CC.Mem.validAccess before chunk b o permission :=
  (CC.Mem.validAccess_store_eq stores.tag chunk b o permission).trans
    (CC.Mem.validAccess_store_eq stores.word chunk b o permission)

/-- The original MOV's SAME effect also retains each selected permission. -/
theorem mov_right {initial before after : CC.Mem} {e : CC.Env} {word tagCell ctx : CC.Block}
    {ofs : CC.Integers.Ptrofs} (effect : Arm64CiliumCallerMOVWrite.Effect initial before after e word tagCell ctx ofs)
    (chunk : CC.Chunk) (b : CC.Block) (o : Int) (permission : CC.Permission) :
    CC.Mem.validAccess after chunk b o permission = CC.Mem.validAccess before chunk b o permission := by
  obtain ⟨middle,first,second⟩ := effect.stores
  exact (CC.Mem.validAccess_store_eq second chunk b o permission).trans
    (CC.Mem.validAccess_store_eq first chunk b o permission)

/-- Keep the actual stack-byte region through any bound local frame and
these stores' exact permission map, including uninitialized source bytes. -/
theorem region_bound {before after : CC.Mem} (native : Reference.Memory) (block : CC.Block)
    (offset : Int) (origin : BitVec 64) (size : Nat) (access : after.access = before.access)
    (kept : ∀ o,CC.Mem.load .Mint8unsigned after block o = CC.Mem.load .Mint8unsigned before block o)
    (prior : Arm64CiliumCallerNativeMemory.Region before native block offset origin size) :
    Arm64CiliumCallerNativeMemory.Region after native block offset origin size := by
  refine ⟨?_,?_,?_⟩
  · intro i;simpa only [CC.Mem.perm,access] using prior.readable i
  · intro i;simpa only [CC.Mem.perm,access] using prior.writable i
  · intro i readable;rw [kept];exact prior.bytes i readable

end KProgFormal.ClightRefinement.Arm64CiliumCallerFragmentResources
