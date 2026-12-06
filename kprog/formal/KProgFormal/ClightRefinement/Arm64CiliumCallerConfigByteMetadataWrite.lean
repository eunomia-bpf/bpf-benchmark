import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCopyFrames
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteWrite

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteMetadataWrite
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

/-- The actual read result supplies the byte and preserves its original live
width. The following metadata/writer does not receive a guessed return value. -/
theorem read_result (le : CC.TempEnv) (byte : BitVec 8) :
    (Arm64CiliumCallerConfigByteDataRead.resultEnv le byte).get ___a64_load_value =
      some (.Vlong (byte.setWidth 64)) ∧
    (Arm64CiliumCallerConfigByteDataRead.resultEnv le byte).get ___a64_l_width__4 =
      le.get ___a64_l_width__4 := by
  refine ⟨Arm64CiliumCallerConfigByteDataRead.value le byte,?_⟩
  simp (disch := decide +kernel) only [Arm64CiliumCallerConfigByteDataRead.resultEnv,
    Arm64CiliumCallerConfigByteCopyRead.resultEnv,CC.PTree.gso]

/-- Execute the original read-loop exit, metadata address setup, actual tag6
read and scalar-tag selection, preservation logic, real W9 scalar stores and
return. All metadata steps use the SAME current post-copy heap; the two writer
stores are constructed from current rights. No completed reader/writer Run or
final register relation is an input. -/
theorem fault_frame (le : CC.TempEnv) (cell : CC.Block) :
    (Arm64CiliumCallerConfigByteWriterCall.resultEnv
      (Arm64CiliumCallerConfigByteResultTag.resultEnv le cell)).get ___a64_load_fault = le.get ___a64_load_fault := by
  let start := Arm64CiliumCallerConfigByteResultTag.sourceEnv (Arm64CiliumCallerConfigByteResultTag.tagEnv le cell)
  let env0 := start.set ___a64_load_tag (.Vint (0#32))
  let env1 := env0.set ___kprog_a64_lt_op (.Vlong (31#64))
  let env2 := env1.set ___kprog_a64_lt_tag (.Vlong (0#64))
  let env3 := env2.set ___kprog_a64_lt_width (.Vlong (1#64))
  let env4 := env3.set ___kprog_a64_lt_preserve (.Vlong (0#64))
  let env5 := env4.set _t'755 (.Vint (0#32))
  let env6 := env5.set ___kprog_a64_lt_preserve (.Vlong (0#64))
  let env7 := env6.set ___a64_load_preserve (.Vlong (0#64))
  let env8 := env7.set _t'775 (.Vint (0#32))
  let env9 := env8.set _t'776 (.Vint (0#32))
  change env9.get ___a64_load_fault = le.get ___a64_load_fault
  simp (disch := decide +kernel) only [start,env0,env1,env2,env3,env4,env5,env6,env7,env8,env9,
    Arm64CiliumCallerConfigByteResultTag.sourceEnv,
    Arm64CiliumCallerConfigByteResultTag.tagEnv,CC.PTree.gso]

theorem execute_observed {m memory : CC.Mem} {args : List CC.Val} {initial heap : CC.Mem} {temps : CC.TempEnv}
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
    (wordRight : CC.Mem.validAccess memory .Mint64 (wordCells.block 9) 0 .Writable = true)
    (tagRight : CC.Mem.validAccess memory .Mint8unsigned (tagCells.block 9) 0 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) (byte : BitVec 8)
    (width : le.get ___a64_l_width__4 = some (.Vint (1#32)))
    (loaded : le.get ___a64_load_value = some (.Vlong (byte.setWidth 64))) :
    ∃ count reached, ∃ effect : Arm64CiliumCallerConfigByteWrite.Stores memory wordCells tagCells byte,
      InternalRun ge count
        (.State procedure .Sskip (Arm64CiliumCallerConfigByteTagPrefix.afterRead (Arm64CiliumCallerConfigByteFaultExit.continuation k)) (allocation m).1 le memory)
        (.State procedure Arm64CiliumCallerConfigByteWriterCall.post (Arm64CiliumCallerConfigByteWriterCall.tail k) (allocation m).1
          (Arm64CiliumCallerConfigByteWriterCall.resultEnv
            (Arm64CiliumCallerConfigByteResultTag.resultEnv reached (tagCells.block 8))) effect.after) ∧
      (Arm64CiliumCallerConfigByteWriterCall.resultEnv
        (Arm64CiliumCallerConfigByteResultTag.resultEnv reached (tagCells.block 8))).get ___a64_load_fault =
          le.get ___a64_load_fault := by
  obtain ⟨count,reached,metadata,observed,fault⟩ := Arm64CiliumCallerConfigByteTagPrefix.execute_observed (allocation m).1 le memory (Arm64CiliumCallerConfigByteFaultExit.continuation k)
  have currentWidth : reached.get ___a64_l_width__4 = some (.Vint (1#32)) :=
    (congrArg (fun p : Option CC.Val × Option CC.Val × Option CC.Val => p.2.2) observed).trans width
  have currentValue : reached.get ___a64_load_value = some (.Vlong (byte.setWidth 64)) :=
    (congrArg (fun p : Option CC.Val × Option CC.Val × Option CC.Val => p.2.1) observed).trans loaded
  have tagged := Arm64CiliumCallerConfigByteResultTag.execute (allocation m).1 memory tags.block (tagCells.block 8)
    tags.binding (tagSlots 8) tag8 reached (Arm64CiliumCallerConfigByteFaultExit.continuation k)
  let ready := Arm64CiliumCallerConfigByteResultTag.resultEnv reached (tagCells.block 8)
  have liveWidth : ready.get ___a64_l_width__4 = some (.Vint (1#32)) :=
    (Arm64CiliumCallerConfigByteResultTag.frame reached (tagCells.block 8)).2.trans currentWidth
  have liveValue : ready.get ___a64_load_value = some (.Vlong (byte.setWidth 64)) :=
    (Arm64CiliumCallerConfigByteResultTag.frame reached (tagCells.block 8)).1.trans currentValue
  have wordRoot := headerReads 0 (by decide)
  have tagRoot := headerReads 1 (by decide)
  have wordBlock : sources.block 0 = words.block := Arm64CiliumCallerGPRView.table_blocks sources false words
  have tagBlock : sources.block 1 = tags.block := Arm64CiliumCallerGPRView.table_blocks sources true tags
  rw [wordBlock] at wordRoot
  rw [tagBlock] at tagRoot
  change CC.Mem.load .Mint64 memory entry.block 0 = some (.Vptr words.block 0) at wordRoot
  change CC.Mem.load .Mint64 memory entry.block 8 = some (.Vptr tags.block 0) at tagRoot
  obtain ⟨effect,written⟩ := Arm64CiliumCallerConfigByteWrite.execute entered entry words tags sp oldSP
    spPointer spRead wordRoot (wordSlots 9) tagRoot (tagSlots 9) wordRight tagRight ready k
    (Arm64CiliumCallerConfigByteResultTag.value reached (tagCells.block 8)) liveWidth liveValue
  refine ⟨_,reached,effect,metadata.trans (tagged.trans written),?_⟩
  rw [fault_frame]
  exact fault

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
    (wordRight : CC.Mem.validAccess memory .Mint64 (wordCells.block 9) 0 .Writable = true)
    (tagRight : CC.Mem.validAccess memory .Mint8unsigned (tagCells.block 9) 0 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) (byte : BitVec 8)
    (width : le.get ___a64_l_width__4 = some (.Vint (1#32)))
    (loaded : le.get ___a64_load_value = some (.Vlong (byte.setWidth 64))) :
    ∃ count reached, ∃ effect : Arm64CiliumCallerConfigByteWrite.Stores memory wordCells tagCells byte,
      InternalRun ge count
        (.State procedure .Sskip (Arm64CiliumCallerConfigByteTagPrefix.afterRead (Arm64CiliumCallerConfigByteFaultExit.continuation k)) (allocation m).1 le memory)
        (.State procedure Arm64CiliumCallerConfigByteWriterCall.post (Arm64CiliumCallerConfigByteWriterCall.tail k) (allocation m).1
          (Arm64CiliumCallerConfigByteWriterCall.resultEnv
            (Arm64CiliumCallerConfigByteResultTag.resultEnv reached (tagCells.block 8))) effect.after) := by
  obtain ⟨count,reached,effect,run,_⟩ := execute_observed entered entry sources words tags wordCells tagCells
    headerReads wordSlots tagSlots tag8 sp oldSP spPointer spRead wordRight tagRight le k byte width loaded
  exact ⟨count,reached,effect,run⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteMetadataWrite
