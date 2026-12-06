import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFaultHelper

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFaultWrite
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerConfigByteSecondWrite (Stores)

/-- Construct the actual full-word zero/tag0 stores from CURRENT permissions,
then execute the original fault call1/fullwidth helper67/return1 on those SAME
heaps. The word-store effects are the already proved raw selected stores; the
helper executes width8, not the width1 byte branch. Middle-heap table loads
follow from the actual caller allocation separation, without a supplied frame
or complete writer execution. Native fault agreement remains separate. -/
theorem execute {m before : CC.Mem} {words : Cells false m} {tags : Cells true m}
    {args : List CC.Val} {initial heap : CC.Mem} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial (allocation m).1 temps heap)
    (entry : Header m) (wordTable : Arm64CiliumCallerTables.Table false m)
    (tagTable : Arm64CiliumCallerTables.Table true m) (sp : CC.Block) (oldSP : CC.Val)
    (spPointer : CC.Mem.load .Mint64 before entry.block 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 before sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 before entry.block 0 = some (.Vptr wordTable.block 0))
    (wordSlot : CC.Mem.load .Mint64 before wordTable.block 80 = some (.Vptr (words.block 10) 0))
    (tagRoot : CC.Mem.load .Mint64 before entry.block 8 = some (.Vptr tagTable.block 0))
    (tagSlot : CC.Mem.load .Mint64 before tagTable.block 80 = some (.Vptr (tags.block 10) 0))
    (wordRight : CC.Mem.validAccess before .Mint64 (words.block 10) 0 .Writable = true)
    (tagRight : CC.Mem.validAccess before .Mint8unsigned (tags.block 10) 0 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont)
    (zero : le.get ___a64_load_value__1 = some (.Vlong (0#64)))
    (width : le.get ___a64_l_width__5 = some (.Vint (8#32))) :
    ∃ effect : Stores before words tags (0#8),
      InternalRun ge 69
        (.State procedure Arm64CiliumCallerConfigByteSecondWriterCall.call
          ((.Kseq Arm64CiliumCallerConfigByteSecondWriterCall.post
          (Arm64CiliumCallerConfigByteSecondWriterCall.tail k))) (allocation m).1 le before)
        (.State procedure .Sskip ((.Kseq Arm64CiliumCallerConfigByteSecondWriterCall.post
          (Arm64CiliumCallerConfigByteSecondWriterCall.tail k)))
          (allocation m).1 le effect.after) ∧
      CC.Mem.load .Mint64 effect.after (words.block 10) 0 = some (.Vlong (0#64)) ∧
      CC.Mem.load .Mint8unsigned effect.after (tags.block 10) 0 = some (.Vint (0#32)) ∧
      effect.after.access = before.access ∧ effect.after.nextblock = before.nextblock := by
  obtain ⟨effect⟩ : Nonempty (Stores before words tags (0#8)) :=
    Arm64CiliumCallerConfigByteSecondWrite.stores wordRight tagRight
  have separate := (Arm64CiliumCallerMOVAllocation.storage m).2
  have wordHeader := separate _ _ _ _ entry.binding (words.binding 10) (by decide +kernel)
  have wordTableOther := separate _ _ _ _ tagTable.binding (words.binding 10) (by decide +kernel)
  have tagRootAfter : CC.Mem.load .Mint64 effect.middle entry.block 8 = some (.Vptr tagTable.block 0) :=
    (CC.Mem.load_store_other effect.word .Mint64 entry.block 8 (.inl wordHeader)).trans tagRoot
  have tagSlotAfter : CC.Mem.load .Mint64 effect.middle tagTable.block 80 = some (.Vptr (tags.block 10) 0) :=
    (CC.Mem.load_store_other effect.word .Mint64 tagTable.block 80 (.inl wordTableOther)).trans tagSlot
  have call := Arm64CiliumCallerConfigByteSecondFaultCall.execute entered entry.block entry.binding le before k zero width
  have helper : InternalRun ge 67
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write)
        [.Vptr entry.block 0,.Vlong (10#64),.Vlong (0#64),.Vint (8#32)]
        (Arm64CiliumCallerConfigByteSecondFaultCall.continuation (allocation m).1 le k) before)
      (.Returnstate .Vundef (Arm64CiliumCallerConfigByteSecondFaultCall.continuation (allocation m).1 le k) effect.after) := by
    exact Arm64CiliumCallerConfigByteSecondFaultHelper.execute ge Arm64CiliumCallerConfigByteWriter.layout
      (Arm64CiliumCallerConfigByteSecondFaultCall.continuation (allocation m).1 le k) rfl
      before effect.middle effect.after entry.block sp wordTable.block (words.block 10)
      tagTable.block (tags.block 10) oldSP (10 : Fin 31) (0#64) false
      spPointer spRead wordRoot wordSlot tagRootAfter tagSlotAfter effect.word effect.tag
  have leave := Arm64CiliumCallerConfigByteSecondFaultCall.leave (allocation m).1 le effect.after k
  have observations := Arm64CiliumCallerConfigByteSecondWrite.readback effect
  exact ⟨effect,call.trans (helper.trans leave),observations.1,observations.2,
    Arm64CiliumCallerConfigByteSecondWrite.access effect,Arm64CiliumCallerConfigByteSecondWrite.frontier effect⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFaultWrite
