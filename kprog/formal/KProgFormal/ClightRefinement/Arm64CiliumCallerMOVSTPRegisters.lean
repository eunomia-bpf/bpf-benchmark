import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPReaders

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPRegisters
open Arm64CiliumCallerMOVSTPStoreFrames (Stores)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerNativeSTP (after address finalProfile)
open Arm64CiliumCallerNativeSTRBytes (view)

variable {m before : CC.Mem} {storage : Arm64CiliumCallerHeaderTailValues.Storage m}
  {low high original : BitVec 64}

/-- Derive the complete final register relation from the actual source-reader
frames and actual native effects. No final relation is supplied. -/
theorem represents (stores : Stores (before := before) storage low high original)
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
    (actual : Arm64CiliumCallerNativeSTP.Effects s profile (address s)) :
    Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      stores.secondTag.after.nextblock stores.secondTag.after (.Vptr entry.block 0)
      (after s profile (address s)) := by
  have frame := Arm64CiliumCallerNativeSTP.frame s profile (address s) actual
  have fields := frame.2.2.1
  have program := frame.2.2.2.2.1
  have gprs (i : Fin 31) : Reference.AArch64.gpr (after s profile (address s)) i =
      Reference.AArch64.gpr s i := fields (.GPR (BitVec.ofNat 5 i.val)) (by intro impossible;cases impossible)
  have stack : Reference.AArch64.sp (after s profile (address s)) = Reference.AArch64.sp s :=
    fields (.GPR (31#5)) (by decide +kernel)
  have vector (i : Fin 32) : Reference.AArch64.readVector (after s profile (address s)) i =
      Reference.AArch64.readVector s i := fields (.SFP (BitVec.ofNat 5 i.val)) (by intro impossible;cases impossible)
  have bits (flag : PFlag) : read_flag flag (after s profile (address s)).machine = read_flag flag s.machine := by
    change r (.FLAG flag) (after s profile (address s)).machine = r (.FLAG flag) s.machine
    exact fields (.FLAG flag) (by intro impossible;cases impossible)
  refine ⟨?_,?_,?_,?_⟩
  · intro i
    obtain ⟨value,raw,tag,read,valueRep,coordinate⟩ := rep.gpr i
    refine ⟨value,raw,tag,?_,valueRep,?_⟩
    · rw [Arm64CiliumCallerMOVSTPReaders.gpr stores entry sources words tags wordCells tagCells
        headerReads wordSlots tagSlots i]
      exact read
    · rw [gprs i]
      exact Arm64CodeRegisters.coordinate_transport program coordinate
  · obtain ⟨offset,read,coordinate⟩ := rep.sp
    refine ⟨offset,?_,?_⟩
    · rw [Arm64CiliumCallerMOVSTPReaders.sp stores entry sources headerReads]
      exact read
    · exact stack.trans coordinate
  · intro i
    rw [Arm64CiliumCallerMOVSTPReaders.vectors stores entry vectors pointers i,vector i]
    exact rep.vectors i
  · have flags := rep.flags
    unfold Arm64Nop.FlagsRepresent at flags ⊢
    rw [Arm64CiliumCallerMOVSTPReaders.flags stores entry sources headerReads]
    simpa only [bits] using flags

/-- One current permission-derived native transition is paired with the SAME
four actual source stores, complete register relation and32-byte stack region. -/
theorem paired (stores : Stores (before := before) storage low high original)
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
    (word20 : CC.Mem.load .Mint64 before (wordCells.block 20) 0 = some (.Vlong low))
    (tag20 : CC.Mem.load .Mint8unsigned before (tagCells.block 20) 0 = some (.Vint (0#32)))
    (word19 : CC.Mem.load .Mint64 before (wordCells.block 19) 0 = some (.Vlong high))
    (tag19 : CC.Mem.load .Mint8unsigned before (tagCells.block 19) 0 = some (.Vint (0#32)))
    (prior : Arm64CiliumCallerNativeMemory.Region before (view s.machine profile)
      (storage.block 0) 0 (Reference.AArch64.sp s) 32)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (address s) 16 = true)
    (aligned : MemoryMode.spAligned .checked s.machine) (noError : read_err s.machine = .None)
    (origin : BitVec 64) (pc : Reference.AArch64.pc s = origin+4#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine) :
    Reference.AArch64.step s =
      ⟨after s profile (address s),Arm64CiliumCallerNativeSTP.events s profile (address s),none⟩ ∧
    Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      stores.secondTag.after.nextblock stores.secondTag.after (.Vptr entry.block 0)
      (after s profile (address s)) ∧
    Arm64CiliumCallerNativeMemory.Region stores.secondTag.after
      (view (after s profile (address s)).machine (finalProfile profile (address s)))
      (storage.block 0) 0 (Reference.AArch64.sp s) 32 := by
  have actual := Arm64CiliumCallerNativeSTP.effects s profile profileRead (address s) rfl writable aligned noError
    (Arm64CiliumCallerNativeSTP.fetched origin s pc code)
  exact ⟨Arm64CiliumCallerNativeSTP.reference_step s profile (address s) noError actual,
    represents stores entry sources words tags wordCells tagCells headerReads wordSlots tagSlots vectors pointers
      s profile rep actual,
    Arm64CiliumCallerMOVSTPBytes.region stores.firstWord stores.firstTag stores.secondWord stores.secondTag
      entry sources words tags wordCells tagCells headerReads wordSlots tagSlots s profile rep
      word20 tag20 word19 tag19 prior⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPRegisters
