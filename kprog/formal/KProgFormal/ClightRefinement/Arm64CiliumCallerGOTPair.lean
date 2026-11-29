import KProgFormal.ClightRefinement.Arm64CiliumCallerGOTRegisters

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerGOTPair
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerNativeConfigGOT (after observation offset)

/-- Original source pointer rewrite/tag6 and the real fetched native GOT read
close at the complete register relation on the SAME resulting source heap. -/
theorem execute {m before : CC.Mem} {args : List CC.Val} {initial heap : CC.Mem} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial (allocation m).1 temps heap)
    (entry : Header m) (sources : Sources m) (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0))
    (vectors : Arm64CiliumCallerVectorSource.Storage m)
    (pointers : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors before 32)
    {labels addresses origins} (s : Reference.AArch64.State) (profile : MemoryProfile)
    (slot configAddress gotPage : BitVec 64)
    (h : Arm64CiliumCallerMOVADRPPending.Pending labels addresses origins before (.Vptr entry.block 0) s configAddress gotPage)
    (sp : CC.Block) (oldSP : CC.Val)
    (spPointer : CC.Mem.load .Mint64 before entry.block 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 before sp 0 = some oldSP)
    (wordRight : CC.Mem.validAccess before .Mint64 (wordCells.block 8) 0 .Writable = true)
    (tagRight : CC.Mem.validAccess before .Mint8unsigned (tagCells.block 8) 0 .Writable = true)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable slot 8 = true)
    (slotValue : read_mem_bytes 8 slot s.machine = configAddress)
    (origin : BitVec 64) (imm : BitVec 12) (loaded : Reference.AArch64.Instruction)
    (shape : loaded.decoded = .LDST (.Reg_unsigned_imm (Arm64CiliumCallerNativeConfigGOT.fields imm)))
    (pc : Reference.AArch64.pc s = origin+16#64)
    (fetched : fetch_inst (origin+16#64) s.machine = some loaded.encoding)
    (geometry : gotPage+offset imm = slot) (noError : read_err s.machine = .None)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ stores : Arm64CiliumCallerGOTWrite.Stores before wordCells tagCells,
      InternalRun ge 90 (.State procedure Arm64CiliumCallerMOVPendingCaller.rest k (allocation m).1 le before)
        (.State procedure Arm64CiliumCallerGOTSource.rest k (allocation m).1
          (Arm64CiliumCallerGOTSource.resultEnv le) stores.after) ∧
      Reference.AArch64.step s = ⟨after s profile slot,[observation s profile slot],none⟩ ∧
      Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
        stores.after.nextblock stores.after (.Vptr entry.block 0) (after s profile slot) := by
  have wordRoot := headerReads 0 (by decide)
  have tagRoot := headerReads 1 (by decide)
  have wordBlock : sources.block 0 = words.block := Arm64CiliumCallerGPRView.table_blocks sources false words
  have tagBlock : sources.block 1 = tags.block := Arm64CiliumCallerGPRView.table_blocks sources true tags
  rw [wordBlock] at wordRoot
  rw [tagBlock] at tagRoot
  change CC.Mem.load .Mint64 before entry.block 0 = some (.Vptr words.block 0) at wordRoot
  change CC.Mem.load .Mint64 before entry.block 8 = some (.Vptr tags.block 0) at tagRoot
  obtain ⟨stores,sourceRun⟩ := Arm64CiliumCallerGOTWrite.execute entered entry words tags sp oldSP
    spPointer spRead wordRoot (wordSlots 8) tagRoot (tagSlots 8) wordRight tagRight h le k
  have base : Reference.AArch64.gpr s 8+offset imm = slot := by rw [h.native8];exact geometry
  exact ⟨stores,sourceRun,
    Arm64CiliumCallerNativeConfigGOT.at_site origin s profile loaded imm slot shape pc fetched base profileRead readable noError,
    Arm64CiliumCallerGOTRegisters.represents stores entry sources words tags headerReads wordSlots tagSlots
      vectors pointers s profile slot configAddress gotPage h profileRead readable slotValue⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerGOTPair
