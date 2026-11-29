import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVStoreReaders
import KProgFormal.ClightRefinement.Arm64CiliumCallerStackBytes

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVFirstSTRRegisters
open Arm64CiliumCallerMOVStoreFrames (Stores)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerNativeFirstSTR (after address afterProfile)

variable {m supplied : CC.Mem} {locals : Arm64CiliumCallerDefaults.Locals m}
  {storage : Arm64CiliumCallerHeaderTailValues.Storage m} {base original : BitVec 64}

/-- Derive the COMPLETE final existing CodeRegisters relation from CURRENT
supplied reader resources and the SAME concrete store results. Initial GPRs,
vectors and flags refer to native BEFORE; the actual source SP preindex is
separate. No final register relation or provider-purity premise is supplied. -/
theorem represents (stores : Stores (supplied := supplied) locals storage base original)
    (entry : Header m) (sources : Sources m) (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources supplied 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 supplied words.block (8*(i.val : Int)) =
      some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 supplied tags.block (8*(i.val : Int)) =
      some (.Vptr (tagCells.block i) 0))
    (vectors : Arm64CiliumCallerVectorSource.Storage m)
    (pointers : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors supplied 32)
    (labels : Arm64CodeRegisters.Labels) (addresses : Arm64Registers.PointerOrigins)
    (origins : Reference.Provenance.AArch64.Origins) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (stack : Reference.AArch64.sp s = origins.stack)
    (currentGPR : ∀ i : Fin 31,∃ value raw kind,
      Arm64EntryMemory.gpr supplied.nextblock supplied (.Vptr entry.block 0) i.val =
        some (value,.Vint (kind.setWidth 32)) ∧
      Arm64Registers.ValueRep addresses value raw ∧
      Arm64CodeRegisters.Coordinate labels origins s raw kind (Reference.AArch64.gpr s i))
    (currentVectors : ∀ i : Fin 32,Arm64EntryMemory.vector supplied.nextblock supplied (.Vptr entry.block 0) i =
      some (.Vlong ((Reference.AArch64.readVector s i).setWidth 64),
        .Vlong (((Reference.AArch64.readVector s i) >>> 64).setWidth 64)))
    (currentFlags : Arm64Nop.FlagsRepresent supplied.nextblock supplied (.Vptr entry.block 0) s)
    (currentSP : Arm64EntryMemory.borrowed supplied.nextblock .Mint64 supplied (.Vptr entry.block 0)
      Arm64Program._sp = some (.Vlong Arm64CiliumCallerSPPreindex.delta)) :
    Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      stores.tags.after.nextblock stores.tags.after (.Vptr entry.block 0) (after s profile) := by
  have obs := Arm64CiliumCallerNativeFirstSTR.observations s profile
  have program := obs.2.2.2.2.2.1
  refine ⟨?_,?_,?_,?_⟩
  · intro i
    obtain ⟨value,raw,kind,read,bits,coordinate⟩ := currentGPR i
    refine ⟨value,raw,kind,?_,bits,?_⟩
    · rw [Arm64CiliumCallerMOVStoreReaders.gpr stores entry sources words tags wordCells tagCells
        headerReads wordSlots tagSlots i]
      exact read
    · rw [obs.2.2.1 i]
      exact Arm64CodeRegisters.coordinate_transport program coordinate
  · refine ⟨Arm64CiliumCallerSPPreindex.delta,?_,?_⟩
    · exact (Arm64CiliumCallerMOVStoreReaders.sp stores entry sources headerReads).trans currentSP
    · have delta : Arm64CiliumCallerSPPreindex.delta = (-32#64) := by decide +kernel
      rw [obs.1,address,stack,delta]
      exact BitVec.add_comm _ _
  · intro i
    rw [Arm64CiliumCallerMOVStoreReaders.vectors stores entry vectors pointers i,obs.2.2.2.1 i]
    exact currentVectors i
  · have old := currentFlags
    unfold Arm64Nop.FlagsRepresent at old ⊢
    rw [Arm64CiliumCallerMOVStoreReaders.flags stores entry sources headerReads]
    simpa only [Arm64CiliumCallerNativeFirstSTR.flag_bits] using old

/-- The SAME actual stores now give both the actual first STR transition,
all31 GPR/SP/32vector/NZCV correspondence, and its32-byte stack Region. -/
theorem paired (stores : Stores (supplied := supplied) locals storage base original)
    (entry : Header m) (sources : Sources m) (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources supplied 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 supplied words.block (8*(i.val : Int)) =
      some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 supplied tags.block (8*(i.val : Int)) =
      some (.Vptr (tagCells.block i) 0))
    (vectors : Arm64CiliumCallerVectorSource.Storage m)
    (pointers : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors supplied 32)
    (labels : Arm64CodeRegisters.Labels) (addresses : Arm64Registers.PointerOrigins)
    (origins : Reference.Provenance.AArch64.Origins) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (stack : Reference.AArch64.sp s = origins.stack)
    (currentGPR : ∀ i : Fin 31,∃ value raw kind,
      Arm64EntryMemory.gpr supplied.nextblock supplied (.Vptr entry.block 0) i.val =
        some (value,.Vint (kind.setWidth 32)) ∧
      Arm64Registers.ValueRep addresses value raw ∧
      Arm64CodeRegisters.Coordinate labels origins s raw kind (Reference.AArch64.gpr s i))
    (currentVectors : ∀ i : Fin 32,Arm64EntryMemory.vector supplied.nextblock supplied (.Vptr entry.block 0) i =
      some (.Vlong ((Reference.AArch64.readVector s i).setWidth 64),
        .Vlong (((Reference.AArch64.readVector s i) >>> 64).setWidth 64)))
    (currentFlags : Arm64Nop.FlagsRepresent supplied.nextblock supplied (.Vptr entry.block 0) s)
    (currentSP : Arm64EntryMemory.borrowed supplied.nextblock .Mint64 supplied (.Vptr entry.block 0)
      Arm64Program._sp = some (.Vlong Arm64CiliumCallerSPPreindex.delta))
    (binding : base = Reference.AArch64.gpr s 30)
    (prior : Arm64CiliumCallerNativeMemory.Region supplied
      (Arm64CiliumCallerNativeSTRBytes.view s.machine profile) (storage.block 0) 0 (address s) 32)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (address s) 8 = true)
    (aligned : MemoryMode.spAligned .checked s.machine) (noError : read_err s.machine = .None)
    (origin : BitVec 64) (pc : Reference.AArch64.pc s = origin)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine) :
    Reference.AArch64.step s = ⟨after s profile,[Arm64CiliumCallerNativeFirstSTR.observation s],none⟩ ∧
    Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      stores.tags.after.nextblock stores.tags.after (.Vptr entry.block 0) (after s profile) ∧
    Arm64CiliumCallerNativeMemory.Region stores.tags.after
      (Arm64CiliumCallerNativeSTRBytes.view (after s profile).machine (afterProfile s profile))
      (storage.block 0) 0 (address s) 32 := by
  obtain ⟨native,region⟩ := Arm64CiliumCallerStackBytes.refines stores.cache storage stores.word stores.payload
    stores.tags s profile binding prior profileRead writable aligned noError
    (Arm64CiliumCallerNativeFirstSTR.fetched origin s pc code)
  exact ⟨native,represents stores entry sources words tags wordCells tagCells headerReads wordSlots tagSlots
    vectors pointers labels addresses origins s profile stack currentGPR currentVectors currentFlags currentSP,region⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVFirstSTRRegisters
