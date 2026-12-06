import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondCopyFrames
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondWrite

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondMetadataWrite
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

/-- The actual read result supplies the byte and preserves its original live
width. The following metadata/writer does not receive a guessed return value. -/
theorem read_result (le : CC.TempEnv) (byte : BitVec 8) :
    (Arm64CiliumCallerConfigByteSecondDataRead.resultEnv le byte).get ___a64_load_value__1 =
      some (.Vlong (byte.setWidth 64)) ∧
    (Arm64CiliumCallerConfigByteSecondDataRead.resultEnv le byte).get ___a64_l_width__5 =
      le.get ___a64_l_width__5 ∧
    (Arm64CiliumCallerConfigByteSecondDataRead.resultEnv le byte).get ___a64_load_fault__1 =
      le.get ___a64_load_fault__1 := by
  refine ⟨Arm64CiliumCallerConfigByteSecondDataRead.value le byte,?_,?_⟩
  all_goals
    simp (disch := decide +kernel) only [Arm64CiliumCallerConfigByteSecondDataRead.resultEnv,
    Arm64CiliumCallerConfigByteSecondCopyRead.resultEnv,CC.PTree.gso]

/-- Execute the original read-loop exit, metadata address setup, actual tag6
read and scalar-tag selection, preservation logic, real W10 scalar stores and
return. All metadata steps use the SAME current post-copy heap; the two writer
stores are constructed from current rights. No completed reader/writer Run or
final register relation is an input. -/
theorem execute {m memory : CC.Mem} {args : List CC.Val} {initial heap : CC.Mem} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial (allocation m).1 temps heap)
    (entry : Header m) (sources : Sources m) (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources memory 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 memory words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 memory tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0))
    (tag8 : CC.Mem.load .Mint8unsigned memory (tagCells.block 8) 0 = some (.Vint 6))
    (sp : CC.Block) (oldSP : CC.Val)
    (spPointer : CC.Mem.load .Mint64 memory entry.block 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 memory sp 0 = some oldSP)
    (wordRight : CC.Mem.validAccess memory .Mint64 (wordCells.block 10) 0 .Writable = true)
    (tagRight : CC.Mem.validAccess memory .Mint8unsigned (tagCells.block 10) 0 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) (byte : BitVec 8)
    (width : le.get ___a64_l_width__5 = some (.Vint (1#32)))
    (loaded : le.get ___a64_load_value__1 = some (.Vlong (byte.setWidth 64))) :
    ∃ count reached, ∃ effect : Arm64CiliumCallerConfigByteSecondWrite.Stores memory wordCells tagCells byte,
      InternalRun ge count
        (.State procedure .Sskip (Arm64CiliumCallerConfigByteSecondTagPrefix.afterRead (Arm64CiliumCallerConfigByteSecondWriterCall.startContinuation k)) (allocation m).1 le memory)
        (.State procedure Arm64CiliumCallerConfigByteSecondWriterCall.post (Arm64CiliumCallerConfigByteSecondWriterCall.tail k) (allocation m).1
          (Arm64CiliumCallerConfigByteSecondWriterCall.resultEnv
            (Arm64CiliumCallerConfigByteSecondResultTag.resultEnv reached (tagCells.block 8))) effect.after) ∧
      reached.get ___a64_load_fault__1 = le.get ___a64_load_fault__1 := by
  obtain ⟨count,reached,metadata,observed⟩ := Arm64CiliumCallerConfigByteSecondTagPrefix.execute (allocation m).1 le memory (Arm64CiliumCallerConfigByteSecondWriterCall.startContinuation k)
  have currentWidth : reached.get ___a64_l_width__5 = some (.Vint (1#32)) :=
    (congrArg (fun p : Option CC.Val × Option CC.Val × Option CC.Val × Option CC.Val => p.2.2.1) observed).trans width
  have currentValue : reached.get ___a64_load_value__1 = some (.Vlong (byte.setWidth 64)) :=
    (congrArg (fun p : Option CC.Val × Option CC.Val × Option CC.Val × Option CC.Val => p.2.1) observed).trans loaded
  have tagged := Arm64CiliumCallerConfigByteSecondResultTag.execute (allocation m).1 memory tags.block (tagCells.block 8)
    tags.binding (tagSlots 8) tag8 reached (Arm64CiliumCallerConfigByteSecondWriterCall.startContinuation k)
  let ready := Arm64CiliumCallerConfigByteSecondResultTag.resultEnv reached (tagCells.block 8)
  have liveWidth : ready.get ___a64_l_width__5 = some (.Vint (1#32)) :=
    (Arm64CiliumCallerConfigByteSecondResultTag.frame reached (tagCells.block 8)).2.1.trans currentWidth
  have liveValue : ready.get ___a64_load_value__1 = some (.Vlong (byte.setWidth 64)) :=
    (Arm64CiliumCallerConfigByteSecondResultTag.frame reached (tagCells.block 8)).1.trans currentValue
  have wordRoot := headerReads 0 (by decide)
  have tagRoot := headerReads 1 (by decide)
  have wordBlock : sources.block 0 = words.block := Arm64CiliumCallerGPRView.table_blocks sources false words
  have tagBlock : sources.block 1 = tags.block := Arm64CiliumCallerGPRView.table_blocks sources true tags
  rw [wordBlock] at wordRoot
  rw [tagBlock] at tagRoot
  change CC.Mem.load .Mint64 memory entry.block 0 = some (.Vptr words.block 0) at wordRoot
  change CC.Mem.load .Mint64 memory entry.block 8 = some (.Vptr tags.block 0) at tagRoot
  obtain ⟨effect,written⟩ := Arm64CiliumCallerConfigByteSecondWrite.execute entered entry words tags sp oldSP
    spPointer spRead wordRoot (wordSlots 10) tagRoot (tagSlots 10) wordRight tagRight ready k
    (Arm64CiliumCallerConfigByteSecondResultTag.value reached (tagCells.block 8)) liveWidth liveValue
  refine ⟨_,reached,effect,metadata.trans (tagged.trans written),
    congrArg (fun p : Option CC.Val × Option CC.Val × Option CC.Val × Option CC.Val => p.2.2.2) observed⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondMetadataWrite
