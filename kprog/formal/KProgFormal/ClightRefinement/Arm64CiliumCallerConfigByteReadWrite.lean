import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteMetadataWrite

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteReadWrite
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

private theorem select_width (le : CC.TempEnv) (xdp abi : BitVec 8) :
    (Arm64CiliumCallerConfigByteDataSelect.resultEnv le xdp abi).get ___a64_l_width__4 = le.get ___a64_l_width__4 := by
  simp (disch := decide +kernel) only [Arm64CiliumCallerConfigByteDataSelect.resultEnv,CC.PTree.gso]

private theorem pointer_width (le : CC.TempEnv) (cell src : CC.Block) :
    (Arm64CiliumCallerConfigByteDataPointer.resultEnv le cell src).get ___a64_l_width__4 = le.get ___a64_l_width__4 := by
  let a := le.set ___a64_l_reg__95 (.Vlong (8#64))
  let b := a.set _t'14093 (.Vptr cell 0)
  let c := b.set _t'14094 (.Vptr src 0)
  let d := c.set _t'708 (.Vptr src 0)
  let f := (d.set _t'708 (.Vptr src 0)).set ___a64_mrd_pointer__11 (.Vptr src 0)
  change ((f.set ___kprog_a64_lb_addr__8 (.Vptr src 0)).set
    ___kprog_a64_lb_width__8 (.Vint (1#32))).get ___a64_l_width__4 = _
  simp (disch := decide +kernel) only [a,b,c,d,f,CC.PTree.gso]

/-- Compose the ORIGINAL dispatch, current pointer read, actual memcpy/local
unsigned-byte read, metadata, preservation logic and real scalar stores. Every
post-copy header/table/tag/SP read and write right is derived from the SAME
StoreBytes and the ORIGINAL local allocation; no post-copy frame predicate,
completed LOAD execution, provider purity or final agreement is supplied. -/
theorem reader_fault (le : CC.TempEnv) (xdp abi : BitVec 8) (cell src : CC.Block) (byte : BitVec 8) :
    (Arm64CiliumCallerConfigByteDataRead.resultEnv
      (Arm64CiliumCallerConfigByteDataPointer.resultEnv
        (Arm64CiliumCallerConfigByteDataSelect.resultEnv le xdp abi) cell src) byte).get ___a64_load_fault =
      le.get ___a64_load_fault := by
  have pointer (current : CC.TempEnv) :
      (Arm64CiliumCallerConfigByteDataPointer.resultEnv current cell src).get ___a64_load_fault =
        current.get ___a64_load_fault := by
    let env0 := current.set ___a64_l_reg__95 (.Vlong (8#64))
    let env1 := env0.set _t'14093 (.Vptr cell 0)
    let env2 := env1.set _t'14094 (.Vptr src 0)
    let env3 := env2.set _t'708 (.Vptr src 0)
    let env4 := env3.set _t'708 (.Vptr src 0)
    let env5 := env4.set ___a64_mrd_pointer__11 (.Vptr src 0)
    let env6 := env5.set ___kprog_a64_lb_addr__8 (.Vptr src 0)
    let env7 := env6.set ___kprog_a64_lb_width__8 (.Vint (1#32))
    change env7.get ___a64_load_fault = current.get ___a64_load_fault
    simp (disch := decide +kernel) only [env0,env1,env2,env3,env4,env5,env6,env7,CC.PTree.gso]
  simpa (disch := decide +kernel) only [Arm64CiliumCallerConfigByteDataRead.resultEnv,
    Arm64CiliumCallerConfigByteCopyRead.resultEnv,Arm64CiliumCallerConfigByteDataSelect.resultEnv,CC.PTree.gso]
    using pointer (Arm64CiliumCallerConfigByteDataSelect.resultEnv le xdp abi)

theorem execute_observed {m before : CC.Mem} {args : List CC.Val} {initial heap : CC.Mem} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial (allocation m).1 temps heap)
    (entry : Header m) (sources : Sources m) (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0))
    (tag8 : CC.Mem.load .Mint8unsigned before (tagCells.block 8) 0 = some (.Vint 6))
    (oldSP : CC.Val) (spRead : CC.Mem.load .Mint64 before (sources.block 5) 0 = some oldSP)
    (wordRight : CC.Mem.validAccess before .Mint64 (wordCells.block 9) 0 .Writable = true)
    (tagRight : CC.Mem.validAccess before .Mint8unsigned (tagCells.block 9) 0 .Writable = true)
    (xdpBlock abiBlock src dst : CC.Block) (xdp abi byte : BitVec 8)
    (xdpBinding : (allocation m).1.get ___a64_sim_is_xdp = some (xdpBlock,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned before xdpBlock 0 = some (.Vint (xdp.setWidth 32)))
    (abiBinding : (allocation m).1.get ___a64_sim_abi_kind = some (abiBlock,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned before abiBlock 0 = some (.Vint (abi.setWidth 32)))
    (stored : CC.Mem.load .Mint64 before (wordCells.block 8) 0 = some (.Vptr src 0))
    (read : CC.Mem.loadbytes before src 0 1 = some [.Byte byte])
    (right : CC.Mem.validAccess before .Mint8unsigned dst 0 .Writable = true)
    (localBinding : (allocation m).1.get ___kprog_c_load_value__38 = some (dst,CC.tuchar))
    (le : CC.TempEnv) (k : CC.Cont)
    (tag : le.get ___a64_memory_tag__2 = some (.Vint 6))
    (selected : le.get ___a64_memory_source__2 = some (.Vint 3))
    (width : le.get ___a64_l_width__4 = some (.Vint (1#32)))
    (offset : le.get ___a64_memory_off__2 = some (.Vlong 0)) :
    ∃ copied : Arm64CiliumCallerConfigByteCopy.Stores before src dst,
      ∃ written : Arm64CiliumCallerConfigByteWrite.Stores copied.after wordCells tagCells byte,
      ∃ reached : CC.TempEnv,
      copied.value = .Byte byte ∧
      CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerConfigByteDataTag.rest
          (Arm64CiliumCallerConfigByteDataTag.continuation
            (Arm64CiliumCallerConfigByteTagPrefix.afterRead (Arm64CiliumCallerConfigByteFaultExit.continuation k))) (allocation m).1 le before) CC.E0
        (.State procedure Arm64CiliumCallerConfigByteWriterCall.post (Arm64CiliumCallerConfigByteWriterCall.tail k) (allocation m).1
          (Arm64CiliumCallerConfigByteWriterCall.resultEnv
            (Arm64CiliumCallerConfigByteResultTag.resultEnv reached (tagCells.block 8))) written.after) ∧
      (Arm64CiliumCallerConfigByteWriterCall.resultEnv
        (Arm64CiliumCallerConfigByteResultTag.resultEnv reached (tagCells.block 8))).get ___a64_load_fault =
          le.get ___a64_load_fault := by
  obtain ⟨copied,actualByte,readRun⟩ := Arm64CiliumCallerConfigByteDataRead.execute (allocation m).1 le before
    (Arm64CiliumCallerConfigByteTagPrefix.afterRead (Arm64CiliumCallerConfigByteFaultExit.continuation k)) xdpBlock abiBlock words.block (wordCells.block 8) src dst
    xdp abi byte xdpBinding xdpRead abiBinding abiRead tag selected words.binding (wordSlots 8) stored
    width offset read right localBinding
  let current := Arm64CiliumCallerConfigByteDataSelect.resultEnv le xdp abi
  let pointed := Arm64CiliumCallerConfigByteDataPointer.resultEnv current (wordCells.block 8) src
  let loaded := Arm64CiliumCallerConfigByteDataRead.resultEnv pointed byte
  have liveWidth : loaded.get ___a64_l_width__4 = some (.Vint (1#32)) :=
    (Arm64CiliumCallerConfigByteMetadataWrite.read_result pointed byte).2.trans
      ((pointer_width current (wordCells.block 8) src).trans ((select_width le xdp abi).trans width))
  have liveValue := (Arm64CiliumCallerConfigByteMetadataWrite.read_result pointed byte).1
  have headerAfter := Arm64CiliumCallerConfigByteCopyFrames.header copied localBinding entry sources headerReads
  have wordsAfter := Arm64CiliumCallerConfigByteCopyFrames.table_slots copied localBinding false words wordCells wordSlots
  have tagsAfter := Arm64CiliumCallerConfigByteCopyFrames.table_slots copied localBinding true tags tagCells tagSlots
  have tagAfter : CC.Mem.load .Mint8unsigned copied.after (tagCells.block 8) 0 = some (.Vint 6) :=
    (Arm64CiliumCallerConfigByteCopyFrames.bound_frame copied localBinding (tagCells.binding 8)
      (by decide +kernel) .Mint8unsigned 0).trans tag8
  have spAfter : CC.Mem.load .Mint64 copied.after (sources.block 5) 0 = some oldSP :=
    (Arm64CiliumCallerConfigByteCopyFrames.bound_frame copied localBinding (sources.binding 5)
      (by decide +kernel) .Mint64 0).trans spRead
  have spPointer := headerAfter 5 (by decide)
  change CC.Mem.load .Mint64 copied.after entry.block 40 = some (.Vptr (sources.block 5) 0) at spPointer
  have wordRightAfter : CC.Mem.validAccess copied.after .Mint64 (wordCells.block 9) 0 .Writable = true :=
    (CC.Mem.validAccess_congr (fun o => CC.Mem.perm_storebytes copied.write (wordCells.block 9) o .Cur .Writable)).trans wordRight
  have tagRightAfter : CC.Mem.validAccess copied.after .Mint8unsigned (tagCells.block 9) 0 .Writable = true :=
    (CC.Mem.validAccess_congr (fun o => CC.Mem.perm_storebytes copied.write (tagCells.block 9) o .Cur .Writable)).trans tagRight
  obtain ⟨count,reached,written,writeRun,fault⟩ := Arm64CiliumCallerConfigByteMetadataWrite.execute_observed entered entry sources words tags
    wordCells tagCells headerAfter wordsAfter tagsAfter tagAfter (sources.block 5) oldSP spPointer spAfter
    wordRightAfter tagRightAfter loaded k byte liveWidth liveValue
  refine ⟨copied,written,reached,actualByte,?_,fault.trans (reader_fault le xdp abi (wordCells.block 8) src byte)⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using star_trans readRun writeRun.sound

theorem execute {m before : CC.Mem} {args : List CC.Val} {initial heap : CC.Mem} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial (allocation m).1 temps heap)
    (entry : Header m) (sources : Sources m) (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0))
    (tag8 : CC.Mem.load .Mint8unsigned before (tagCells.block 8) 0 = some (.Vint 6))
    (oldSP : CC.Val) (spRead : CC.Mem.load .Mint64 before (sources.block 5) 0 = some oldSP)
    (wordRight : CC.Mem.validAccess before .Mint64 (wordCells.block 9) 0 .Writable = true)
    (tagRight : CC.Mem.validAccess before .Mint8unsigned (tagCells.block 9) 0 .Writable = true)
    (xdpBlock abiBlock src dst : CC.Block) (xdp abi byte : BitVec 8)
    (xdpBinding : (allocation m).1.get ___a64_sim_is_xdp = some (xdpBlock,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned before xdpBlock 0 = some (.Vint (xdp.setWidth 32)))
    (abiBinding : (allocation m).1.get ___a64_sim_abi_kind = some (abiBlock,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned before abiBlock 0 = some (.Vint (abi.setWidth 32)))
    (stored : CC.Mem.load .Mint64 before (wordCells.block 8) 0 = some (.Vptr src 0))
    (read : CC.Mem.loadbytes before src 0 1 = some [.Byte byte])
    (right : CC.Mem.validAccess before .Mint8unsigned dst 0 .Writable = true)
    (localBinding : (allocation m).1.get ___kprog_c_load_value__38 = some (dst,CC.tuchar))
    (le : CC.TempEnv) (k : CC.Cont)
    (tag : le.get ___a64_memory_tag__2 = some (.Vint 6))
    (selected : le.get ___a64_memory_source__2 = some (.Vint 3))
    (width : le.get ___a64_l_width__4 = some (.Vint (1#32)))
    (offset : le.get ___a64_memory_off__2 = some (.Vlong 0)) :
    ∃ copied : Arm64CiliumCallerConfigByteCopy.Stores before src dst,
      ∃ written : Arm64CiliumCallerConfigByteWrite.Stores copied.after wordCells tagCells byte,
      ∃ reached : CC.TempEnv,
      copied.value = .Byte byte ∧
      CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerConfigByteDataTag.rest
          (Arm64CiliumCallerConfigByteDataTag.continuation
            (Arm64CiliumCallerConfigByteTagPrefix.afterRead (Arm64CiliumCallerConfigByteFaultExit.continuation k))) (allocation m).1 le before) CC.E0
        (.State procedure Arm64CiliumCallerConfigByteWriterCall.post (Arm64CiliumCallerConfigByteWriterCall.tail k) (allocation m).1
          (Arm64CiliumCallerConfigByteWriterCall.resultEnv
            (Arm64CiliumCallerConfigByteResultTag.resultEnv reached (tagCells.block 8))) written.after) := by
  obtain ⟨copied,written,reached,value,run,_⟩ := execute_observed entered entry sources words tags wordCells tagCells
    headerReads wordSlots tagSlots tag8 oldSP spRead wordRight tagRight xdpBlock abiBlock src dst xdp abi byte
    xdpBinding xdpRead abiBinding abiRead stored read right localBinding le k tag selected width offset
  exact ⟨copied,written,reached,value,run⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteReadWrite
