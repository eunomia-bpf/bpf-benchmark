import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVADRPPending

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVADRPPair
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerNativeConfigADRP (after)

/-- Original label8 and the actual fetched native ADRP share the current
invocation. The returned intermediate resource retains the separate symbol
pointer/GOT page; it does not assume the complete final register relation. -/
theorem execute {m before : CC.Mem} (entry : Header m) (sources : Sources m)
    (words : Table false m) (tags : Table true m) (wordCells : Cells false m) (tagCells : Cells true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) =
      some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) =
      some (.Vptr (tagCells.block i) 0))
    (vectors : Arm64CiliumCallerVectorSource.Storage m)
    (pointers : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors before 32)
    {labels : Arm64CodeRegisters.Labels} {addresses : Arm64Registers.PointerOrigins}
    {origins : Reference.Provenance.AArch64.Origins} (s : Reference.AArch64.State)
    (rep : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      before.nextblock before (.Vptr entry.block 0) s)
    (sp : CC.Block) (oldSP : CC.Val)
    (spPointer : CC.Mem.load .Mint64 before entry.block 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 before sp 0 = some oldSP)
    (wordRight : CC.Mem.validAccess before .Mint64 (wordCells.block 8) 0 .Writable = true)
    (tagRight : CC.Mem.validAccess before .Mint8unsigned (tagCells.block 8) 0 .Writable = true)
    (origin configAddress gotPage : BitVec 64) (immhi : BitVec 19) (immlo : BitVec 2)
    (pc : Reference.AArch64.pc s = origin+8#64)
    (symbol : addresses Arm64CiliumCallerMOVADRPSource.symbolBlock = some configAddress)
    (relocation : Arm64CiliumCallerNativeConfigADRP.result (origin+8#64) immhi immlo = gotPage)
    (loaded : Reference.AArch64.Instruction)
    (shape : loaded.decoded = .DPI (.PC_rel_addressing (Arm64CiliumCallerNativeConfigADRP.fields immhi immlo)))
    (fetched : fetch_inst (origin+8#64) s.machine = some loaded.encoding)
    (noError : read_err s.machine = .None) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ stores : Arm64CiliumCallerMOVADRPWrite.Stores before wordCells tagCells,
      InternalRun ge 98 (.State procedure Arm64CiliumCallerMOVSTPPrefix.rest k (allocation m).1 le before)
        (.State procedure Arm64CiliumCallerMOVADRPSource.rest k (allocation m).1
          (Arm64CiliumCallerMOVADRPSource.resultEnv le) stores.after) ∧
      Reference.AArch64.step s = ⟨after s immhi immlo,[],none⟩ ∧
      Arm64CiliumCallerMOVADRPPending.Pending labels addresses origins stores.after (.Vptr entry.block 0)
        (after s immhi immlo) configAddress gotPage := by
  have wordRoot := headerReads 0 (by decide)
  have tagRoot := headerReads 1 (by decide)
  have wordBlock : sources.block 0 = words.block := Arm64CiliumCallerGPRView.table_blocks sources false words
  have tagBlock : sources.block 1 = tags.block := Arm64CiliumCallerGPRView.table_blocks sources true tags
  rw [wordBlock] at wordRoot
  rw [tagBlock] at tagRoot
  change CC.Mem.load .Mint64 before entry.block 0 = some (.Vptr words.block 0) at wordRoot
  change CC.Mem.load .Mint64 before entry.block 8 = some (.Vptr tags.block 0) at tagRoot
  obtain ⟨stores,sourceRun⟩ := Arm64CiliumCallerMOVADRPWrite.execute entry words tags sp oldSP
    spPointer spRead wordRoot (wordSlots 8) tagRoot (tagSlots 8) wordRight tagRight le k
  exact ⟨stores,sourceRun,
    Arm64CiliumCallerNativeConfigADRP.at_site origin s loaded immhi immlo shape pc fetched noError,
    Arm64CiliumCallerMOVADRPPending.pending stores entry sources words tags headerReads wordSlots tagSlots
      vectors pointers s rep origin configAddress gotPage immhi immlo pc symbol relocation⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVADRPPair
