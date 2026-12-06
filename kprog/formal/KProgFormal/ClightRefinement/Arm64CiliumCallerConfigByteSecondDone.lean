import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondProvider

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondDone
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

/-- Execute the actual second source byte path through its real post-index and
loop exits, retaining SAME copy/stores and the full native successor relation.
The native load is reached only by the actual first nonzero-byte CBZ chain;
source/native byte agreement and the event derive from the current Region.
No completed LOAD Run or final relation is an input. -/
theorem execute {m before : CC.Mem} {args : List CC.Val} {initial heap : CC.Mem} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial (allocation m).1 temps heap)
    (entry : Header m) (sources : Sources m) (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0))
    (vectors : Arm64CiliumCallerVectorSource.Storage m)
    (vectorPointers : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors before 32)
    (tag8 : CC.Mem.load .Mint8unsigned before (tagCells.block 8) 0 = some (.Vint 6))
    (oldSP : CC.Val) (spRead : CC.Mem.load .Mint64 before (sources.block 5) 0 = some oldSP)
    (wordRight : CC.Mem.validAccess before .Mint64 (wordCells.block 10) 0 .Writable = true)
    (tagRight : CC.Mem.validAccess before .Mint8unsigned (tagCells.block 10) 0 .Writable = true)
    (xdpBlock abiBlock src dst : CC.Block) (xdp abi byte : BitVec 8)
    (xdpBinding : (allocation m).1.get ___a64_sim_is_xdp = some (xdpBlock,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned before xdpBlock 0 = some (.Vint (xdp.setWidth 32)))
    (abiBinding : (allocation m).1.get ___a64_sim_abi_kind = some (abiBlock,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned before abiBlock 0 = some (.Vint (abi.setWidth 32)))
    (stored : CC.Mem.load .Mint64 before (wordCells.block 8) 0 = some (.Vptr src 0))
    (read : CC.Mem.loadbytes before src 0 1 = some [.Byte byte])
    (right : CC.Mem.validAccess before .Mint8unsigned dst 0 .Writable = true)
    (localBinding : (allocation m).1.get ___kprog_c_load_value__51 = some (dst,CC.tuchar))
    (le : CC.TempEnv) (k : CC.Cont)
    (tag : le.get ___a64_memory_tag__3 = some (.Vint 6))
    (selected : le.get ___a64_memory_source__3 = some (.Vint 3))
    (width : le.get ___a64_l_width__5 = some (.Vint (1#32)))
    (offset : le.get ___a64_memory_off__3 = some (.Vlong 0))
    (fault : le.get ___a64_load_fault__1 = some (.Vint (0#32)))
    {labels addresses origins} (origin : BitVec 64) (s : Reference.AArch64.State)
    (profile : MemoryProfile) (address : BitVec 64)
    (input : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      before.nextblock before (.Vptr entry.block 0) s)
    (addressBinding : addresses src = some address)
    (region : Arm64CiliumCallerNativeMemory.Region before (Arm64CiliumCallerConfigByteMemory.view s profile) src 0 address 1)
    (prior : Reference.AArch64.State)
    (atBranch : s = Arm64CiliumCallerNativeConfigCBZ.after
      (Arm64CiliumCallerNativeConfigByte.after prior 0 profile address))
    (pc : Reference.AArch64.pc prior = origin+20#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin prior.machine)
    (priorProfile : read_memory_profile prior.machine = some profile)
    (noError : read_err prior.machine = .None)
    (nonzero : read_mem_bytes 1 address prior.machine ≠ (0#8)) :
    ∃ copied : Arm64CiliumCallerConfigByteCopy.Stores before src dst,
      ∃ written : Arm64CiliumCallerConfigByteSecondWrite.Stores copied.after wordCells tagCells byte,
      ∃ reached : CC.TempEnv,
      copied.value = .Byte byte ∧
      CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerConfigByteSecondDataTag.rest
          (Arm64CiliumCallerConfigByteSecondDataTag.continuation
            (Arm64CiliumCallerConfigByteSecondTagPrefix.afterRead (Arm64CiliumCallerConfigByteSecondWriterCall.startContinuation k))) (allocation m).1 le before) CC.E0
        (.State procedure (.Sgoto _arm64_l_20) (.Kseq Arm64CiliumCallerConfigByteSecondPost.rest
          (Arm64CiliumCallerConfigByteCBZContinue.outer (CC.callCont k))) (allocation m).1
          (Arm64CiliumCallerConfigByteSecondPost.resultEnv (Arm64CiliumCallerConfigByteSecondWriterCall.resultEnv
            (Arm64CiliumCallerConfigByteSecondResultTag.resultEnv reached (tagCells.block 8)))) written.after) ∧
      Reference.AArch64.step s = ⟨Arm64CiliumCallerNativeConfigByte.after s 1 profile address,
        [.memory .read address [byte] true],none⟩ ∧
      Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
        written.after.nextblock written.after (.Vptr entry.block 0)
        (Arm64CiliumCallerNativeConfigByte.after s 1 profile address) ∧
      (Arm64CiliumCallerNativeConfigByte.after s 1 profile address).machine.mem = s.machine.mem ∧
      (Arm64CiliumCallerNativeConfigByte.after s 1 profile address).machine.memoryProfile = s.machine.memoryProfile ∧
      (Arm64CiliumCallerNativeConfigByte.after s 1 profile address).machine.program = s.machine.program := by
  obtain ⟨copied,written,reached,actualByte,run,native,related,memory,profileSame,program,reachedFault⟩ :=
    Arm64CiliumCallerConfigByteSecondPair.execute entered entry sources words tags wordCells tagCells
      headerReads wordSlots tagSlots vectors vectorPointers tag8 oldSP spRead wordRight tagRight
      xdpBlock abiBlock src dst xdp abi byte xdpBinding xdpRead abiBinding abiRead stored read right localBinding
      le k tag selected width offset fault
      origin s profile address input addressBinding region prior atBranch pc code priorProfile noError nonzero
  have post := Arm64CiliumCallerConfigByteSecondPost.leave (allocation m).1
    (Arm64CiliumCallerConfigByteSecondWriterCall.resultEnv
      (Arm64CiliumCallerConfigByteSecondResultTag.resultEnv reached (tagCells.block 8))) written.after k
    ((Arm64CiliumCallerConfigByteSecondWriterCall.frame
      (Arm64CiliumCallerConfigByteSecondResultTag.resultEnv reached (tagCells.block 8))).2.2.trans
      ((Arm64CiliumCallerConfigByteSecondResultTag.frame reached (tagCells.block 8)).2.2.trans reachedFault))
  refine ⟨copied,written,reached,actualByte,?_,native,related,memory,profileSame,program⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using star_trans run post.sound

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondDone
