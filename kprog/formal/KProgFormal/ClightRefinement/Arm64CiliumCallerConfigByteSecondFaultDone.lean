import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFaultLeave

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFaultDone
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerConfigByteSecondWrite (Stores)

/-- Execute the actual fullwidth fault-zero write and original loop exits to
goto20 with the REAL outer(callCont k) tail. The SAME actual two stores supply
zero/tag0 readback, access and frontier; no completed fault handler execution,
provider frame or native fault agreement is supplied. -/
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
    (width : le.get ___a64_l_width__5 = some (.Vint (8#32)))
    (fault : le.get ___a64_load_fault__1 = some (.Vint (1#32))) :
    ∃ effect : Stores before words tags (0#8),
      InternalRun ge 77
        (.State procedure Arm64CiliumCallerConfigByteSecondWriterCall.call
          ((.Kseq Arm64CiliumCallerConfigByteSecondWriterCall.post
          (Arm64CiliumCallerConfigByteSecondWriterCall.tail k))) (allocation m).1 le before)
        (.State procedure (.Sgoto _arm64_l_20)
          (.Kseq Arm64CiliumCallerConfigByteSecondPost.rest
            (Arm64CiliumCallerConfigByteCBZContinue.outer (CC.callCont k))) (allocation m).1 le effect.after) ∧
      CC.Mem.load .Mint64 effect.after (words.block 10) 0 = some (.Vlong (0#64)) ∧
      CC.Mem.load .Mint8unsigned effect.after (tags.block 10) 0 = some (.Vint (0#32)) ∧
      effect.after.access = before.access ∧ effect.after.nextblock = before.nextblock := by
  obtain ⟨effect,run,word,tag,access,frontier⟩ :=
    Arm64CiliumCallerConfigByteSecondFaultWrite.execute entered entry wordTable tagTable sp oldSP
      spPointer spRead wordRoot wordSlot tagRoot tagSlot wordRight tagRight le k zero width
  have leave := Arm64CiliumCallerConfigByteSecondFaultLeave.execute (allocation m).1 le effect.after k fault
  exact ⟨effect,run.trans leave,word,tag,access,frontier⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFaultDone
