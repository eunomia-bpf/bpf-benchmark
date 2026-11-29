import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPRegisters

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPPair
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerMOVSTPStoreFrames (Stores)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerNativeSTP (after address finalProfile)
open Arm64CiliumCallerNativeSTRBytes (view)
open Arm64CiliumCallerSPPreindex (delta)

/-- The original Clight label4 execution and actual fetched native STP use
one set of source store witnesses. The complete after-register relation and
stack byte region are derived from current incoming invocation resources. -/
theorem execute {m before : CC.Mem} (storage : Storage m)
    (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (entry : Header m) (sources : Sources m) (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) =
      some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) =
      some (.Vptr (tagCells.block i) 0))
    (vectors : Arm64CiliumCallerVectorSource.Storage m)
    (pointers : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors before 32)
    {labels : Arm64CodeRegisters.Labels} {addresses : Arm64Registers.PointerOrigins}
    {origins : Reference.Provenance.AArch64.Origins} (s : Reference.AArch64.State) (profile : MemoryProfile)
    (rep : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      before.nextblock before (.Vptr entry.block 0) s)
    (le : CC.TempEnv) (low high original : BitVec 64)
    (word20 : CC.Mem.load .Mint64 before (wordCells.block 20) 0 = some (.Vlong low))
    (tag20 : CC.Mem.load .Mint8unsigned before (tagCells.block 20) 0 = some (.Vint (0#32)))
    (word19 : CC.Mem.load .Mint64 before (wordCells.block 19) 0 = some (.Vlong high))
    (tag19 : CC.Mem.load .Mint8unsigned before (tagCells.block 19) 0 = some (.Vint (0#32)))
    (abi : CC.Mem.load .Mint8unsigned before (storage.block 6) 0 = some (.Vint (1#32)))
    (sp : CC.Mem.load .Mint64 before (scalars.block 0) 0 = some (.Vlong delta))
    (write16 : CC.Mem.validAccess before .Mint64 (storage.block 0) 16 .Writable = true)
    (write24 : CC.Mem.validAccess before .Mint64 (storage.block 0) 24 .Writable = true)
    (writeTag : CC.Mem.validAccess before .Mint64 (storage.block 2) 0 .Writable = true)
    (currentTag : CC.Mem.load .Mint64 before (storage.block 2) 0 = some (.Vlong original))
    (prior : Arm64CiliumCallerNativeMemory.Region before (view s.machine profile)
      (storage.block 0) 0 (Reference.AArch64.sp s) 32)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (address s) 16 = true)
    (aligned : MemoryMode.spAligned .checked s.machine) (noError : read_err s.machine = .None)
    (origin : BitVec 64) (pc : Reference.AArch64.pc s = origin+4#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine) (k : CC.Cont) :
    ∃ stores : Stores (before := before) storage low high original,
      CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerWidthPrefix.rest k (allocation m).1 le before)
        CC.E0 (.State procedure Arm64CiliumCallerMOVSTPPrefix.rest k (allocation m).1
          (Arm64CiliumCallerMOVSTPSource.resultEnv storage wordCells tagCells le low high original)
          stores.secondTag.after) ∧
      Reference.AArch64.step s =
        ⟨after s profile (address s),Arm64CiliumCallerNativeSTP.events s profile (address s),none⟩ ∧
      Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
        stores.secondTag.after.nextblock stores.secondTag.after (.Vptr entry.block 0)
        (after s profile (address s)) ∧
      Arm64CiliumCallerNativeMemory.Region stores.secondTag.after
        (view (after s profile (address s)).machine (finalProfile profile (address s)))
        (storage.block 0) 0 (Reference.AArch64.sp s) 32 := by
  obtain ⟨firstWord,firstTag,secondWord,secondTag,sourceRun⟩ := Arm64CiliumCallerMOVSTPSource.execute
    storage scalars words tags wordCells tagCells le low high original
    (wordSlots 20) word20 (tagSlots 20) tag20 (wordSlots 19) word19 (tagSlots 19) tag19
    abi sp write16 write24 writeTag currentTag k
  let stores : Stores (before := before) storage low high original := ⟨firstWord,firstTag,secondWord,secondTag⟩
  have pair := Arm64CiliumCallerMOVSTPRegisters.paired stores entry sources words tags wordCells tagCells
    headerReads wordSlots tagSlots vectors pointers s profile rep word20 tag20 word19 tag19
    prior profileRead writable aligned noError origin pc code
  exact ⟨stores,sourceRun,pair⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPPair
