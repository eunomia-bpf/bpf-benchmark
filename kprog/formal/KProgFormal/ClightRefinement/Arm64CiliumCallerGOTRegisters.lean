import KProgFormal.ClightRefinement.Arm64CiliumCallerGOTFrames
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigGOT

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerGOTRegisters
open Arm64CiliumCallerGOTWrite (Stores)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerNativeConfigGOT (after)
open Arm64CiliumCallerMOVADRPSource (symbolBlock)

private theorem native_other : ∀ i : Fin 31,i ≠ 8 →
    StateField.GPR (BitVec.ofNat 5 i.val) ≠ .GPR (8#5) := by decide +kernel

/-- The actual GOT load closes the intermediate resource at the original
complete register relation. The source pointer is never equated to GOT page. -/
theorem represents {m before : CC.Mem} {wordCells : Cells false m} {tagCells : Cells true m}
    (stores : Stores before wordCells tagCells) (entry : Header m) (sources : Sources m)
    (words : Table false m) (tags : Table true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0))
    (vectors : Arm64CiliumCallerVectorSource.Storage m)
    (pointers : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors before 32)
    {labels addresses origins} (s : Reference.AArch64.State) (profile : MemoryProfile)
    (slot configAddress gotPage : BitVec 64)
    (h : Arm64CiliumCallerMOVADRPPending.Pending labels addresses origins before (.Vptr entry.block 0) s configAddress gotPage)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable slot 8 = true)
    (slotValue : read_mem_bytes 8 slot s.machine = configAddress) :
    Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      stores.after.nextblock stores.after (.Vptr entry.block 0) (after s profile slot) := by
  rcases Arm64CiliumCallerNativeConfigGOT.frame s profile slot profileRead readable with
    ⟨_,_,_,fields,_,_,_,program,_,_,_⟩
  have gprs (i : Fin 31) (different : i ≠ 8) : Reference.AArch64.gpr (after s profile slot) i =
      Reference.AArch64.gpr s i := fields (.GPR (BitVec.ofNat 5 i.val))
        (by intro impossible;cases impossible) (native_other i different)
  have stack : Reference.AArch64.sp (after s profile slot) = Reference.AArch64.sp s :=
    fields (.GPR (31#5)) (by decide +kernel) (by decide +kernel)
  have vector (i : Fin 32) : Reference.AArch64.readVector (after s profile slot) i = Reference.AArch64.readVector s i :=
    fields (.SFP (BitVec.ofNat 5 i.val)) (by intro impossible;cases impossible) (by intro impossible;cases impossible)
  have bits (flag : PFlag) : read_flag flag (after s profile slot).machine = read_flag flag s.machine := by
    change r (.FLAG flag) (after s profile slot).machine = r (.FLAG flag) s.machine
    exact fields (.FLAG flag) (by intro impossible;cases impossible) (by intro impossible;cases impossible)
  refine ⟨?_,?_,?_,?_⟩
  · intro i
    by_cases selected : i = 8
    · subst i
      refine ⟨.Vptr symbolBlock 0,configAddress,6#8,?_,Arm64CiliumCallerMOVADRPPending.source_value h,?_⟩
      · exact Arm64CiliumCallerGOTFrames.gpr8 stores entry sources words tags headerReads wordSlots tagSlots
      · simpa [Arm64CodeRegisters.Coordinate,Reference.Provenance.AArch64.materialize] using
          Arm64CiliumCallerNativeConfigGOT.value s profile slot configAddress profileRead readable slotValue
    · obtain ⟨value,raw,tag,read,valueRep,coordinate⟩ := h.gpr i selected
      refine ⟨value,raw,tag,?_,valueRep,?_⟩
      · rw [Arm64CiliumCallerGOTFrames.other_gpr stores entry sources words tags headerReads wordSlots tagSlots i selected]
        exact read
      · rw [gprs i selected]
        exact Arm64CodeRegisters.coordinate_transport program coordinate
  · obtain ⟨offset,read,coordinate⟩ := h.sp
    refine ⟨offset,?_,stack.trans coordinate⟩
    rw [Arm64CiliumCallerGOTFrames.sp stores entry sources headerReads]
    exact read
  · intro i
    rw [Arm64CiliumCallerGOTFrames.vectors stores entry vectors pointers i,vector i]
    exact h.vectors i
  · have flags := h.flags
    unfold Arm64Nop.FlagsRepresent at flags ⊢
    rw [Arm64CiliumCallerGOTFrames.flags stores entry sources headerReads]
    simpa only [bits] using flags

end KProgFormal.ClightRefinement.Arm64CiliumCallerGOTRegisters
