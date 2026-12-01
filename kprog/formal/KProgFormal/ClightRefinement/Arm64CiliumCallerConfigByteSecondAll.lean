import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFaultDone

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondAll
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

/-- Complete BOTH original source outcomes with the full real external trace:
zero uses the actual current byte copy and native successor; nonzero executes
the original full-width zero/tag stores and fault-loop exits. All post-provider
resources refer to its arbitrary actual returned heap. Both source paths keep
the original outer(callCont k) continuation. Native fault agreement is still
separate; no provider purity, frame, chosen answer or completed Run is assumed. -/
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
    (le : CC.TempEnv) (providerCell : CC.Block) (answer : BitVec 64) (k : CC.Cont)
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
    (nonzero : read_mem_bytes 1 address prior.machine ≠ (0#8))
    (beforeProvider : CC.Mem)
    (preSlot : CC.Mem.load .Mint64 beforeProvider tags.block 64 = some (.Vptr providerCell 0))
    (preTag : CC.Mem.load .Mint8unsigned beforeProvider providerCell 0 = some (.Vint 6))
    (preXdp : CC.Mem.load .Mint8unsigned beforeProvider xdpBlock 0 = some (.Vint 1))
    (trace : CC.Trace)
    (external : CC.externalCall Arm64OriginCache.inputEF (CC.Genv.toSenv ge.genv_genv)
      [.Vint 6] beforeProvider trace (.Vlong answer) before) :
    if answer = (0#64) then
      (∃ copied : Arm64CiliumCallerConfigByteCopy.Stores before src dst,
      ∃ written : Arm64CiliumCallerConfigByteSecondWrite.Stores copied.after wordCells tagCells byte,
      ∃ reached : CC.TempEnv,
      copied.value = .Byte byte ∧
      CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerConfigByteCBZContinue.fallCall
          (Arm64CiliumCallerConfigByteCBZContinue.fallCont k) (allocation m).1 le beforeProvider) trace
        (.State procedure (.Sgoto _arm64_l_20) (.Kseq Arm64CiliumCallerConfigByteSecondPost.rest (Arm64CiliumCallerConfigByteCBZContinue.outer (CC.callCont k))) (allocation m).1
          (Arm64CiliumCallerConfigByteSecondPost.resultEnv (Arm64CiliumCallerConfigByteSecondWriterReady.resultEnv
            (Arm64CiliumCallerConfigByteSecondResultTag.resultEnv reached (tagCells.block 8)))) written.after) ∧
      Reference.AArch64.step s = ⟨Arm64CiliumCallerNativeConfigByte.after s 1 profile address,
        [.memory .read address [byte] true],none⟩ ∧
      Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
        written.after.nextblock written.after (.Vptr entry.block 0)
        (Arm64CiliumCallerNativeConfigByte.after s 1 profile address) ∧
      (Arm64CiliumCallerNativeConfigByte.after s 1 profile address).machine.mem = s.machine.mem ∧
      (Arm64CiliumCallerNativeConfigByte.after s 1 profile address).machine.memoryProfile = s.machine.memoryProfile ∧
      (Arm64CiliumCallerNativeConfigByte.after s 1 profile address).machine.program = s.machine.program)
    else
      (∃ effect : Arm64CiliumCallerConfigByteSecondWrite.Stores before wordCells tagCells (0#8),
        CC.Star (CC.Step2 ge)
          (.State procedure Arm64CiliumCallerConfigByteCBZContinue.fallCall
            (Arm64CiliumCallerConfigByteCBZContinue.fallCont k) (allocation m).1 le beforeProvider) trace
          (.State procedure (.Sgoto _arm64_l_20)
            (.Kseq Arm64CiliumCallerConfigByteSecondPost.rest
              (Arm64CiliumCallerConfigByteCBZContinue.outer (CC.callCont k))) (allocation m).1
            (Arm64CiliumCallerConfigByteSecondExit.resultEnv le providerCell answer) effect.after) ∧
        CC.Mem.load .Mint64 effect.after (wordCells.block 10) 0 = some (.Vlong (0#64)) ∧
        CC.Mem.load .Mint8unsigned effect.after (tagCells.block 10) 0 = some (.Vint (0#32)) ∧
        effect.after.access = before.access ∧ effect.after.nextblock = before.nextblock) := by
  have input := Arm64CiliumCallerConfigByteSecondFull.execute entered entry sources words tags wordCells tagCells
    headerReads wordSlots tagSlots vectors vectorPointers tag8 oldSP spRead wordRight tagRight
    xdpBlock abiBlock src dst xdp abi byte xdpBinding xdpRead abiBinding abiRead stored read right localBinding
    le providerCell answer k origin s profile address input addressBinding region
    prior atBranch pc code priorProfile noError nonzero beforeProvider preSlot preTag preXdp trace external
  by_cases zero : answer = (0#64)
  · rw [if_pos zero] at input ⊢
    exact input
  · rw [if_neg zero] at input ⊢
    obtain ⟨effect,run,word,tag,access,frontier⟩ :=
      Arm64CiliumCallerConfigByteSecondFaultDone.execute entered entry words tags (sources.block 5) oldSP
        (headerReads 5 (by decide)) spRead
        (by
          have root := headerReads 0 (by decide)
          have wordBlock : sources.block 0 = words.block := Arm64CiliumCallerGPRView.table_blocks sources false words
          rw [wordBlock] at root
          exact root)
        (wordSlots 10)
        (by
          have root := headerReads 1 (by decide)
          have tagBlock : sources.block 1 = tags.block := Arm64CiliumCallerGPRView.table_blocks sources true tags
          rw [tagBlock] at root
          exact root)
        (tagSlots 10) wordRight tagRight
        (Arm64CiliumCallerConfigByteSecondExit.resultEnv le providerCell answer) k
    refine ⟨effect,?_,word,tag,access,frontier⟩
    simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using star_trans input run.sound

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondAll
