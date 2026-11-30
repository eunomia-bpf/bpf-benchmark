import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFrames
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigByte

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondRegisters
open Arm64CiliumCallerConfigByteSecondWrite (Stores)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerNativeConfigByte (after)

private theorem native_other : ∀ i : Fin 31,i ≠ 10 →
    StateField.GPR (BitVec.ofNat 5 i.val) ≠ .GPR (10#5) := by decide +kernel

/-- The reached second native LDRB and SAME W10 scalar byte stores produce the complete
31-GPR/SP/vector/NZCV/CODE9 relation. The input relation remains explicit;
no successful final relation or unchanged source heap is assumed. -/
theorem represents {m before : CC.Mem} {wordCells : Cells false m} {tagCells : Cells true m}
    (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64)
    (stores : Stores before wordCells tagCells (read_mem_bytes 1 address s.machine))
    (entry : Header m) (sources : Sources m)
    (words : Table false m) (tags : Table true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0))
    (vectors : Arm64CiliumCallerVectorSource.Storage m)
    (pointers : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors before 32)
    {labels addresses origins}
    (h : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      before.nextblock before (.Vptr entry.block 0) s)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable address 1 = true) :
    Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      stores.after.nextblock stores.after (.Vptr entry.block 0) (after s 1 profile address) := by
  rcases Arm64CiliumCallerNativeConfigByte.frame s 1 profile address profileRead readable with
    ⟨_,_,_,fields,_,_,_,program,_,_,_⟩
  have gprs (i : Fin 31) (different : i ≠ 10) : Reference.AArch64.gpr (after s 1 profile address) i =
      Reference.AArch64.gpr s i := fields (.GPR (BitVec.ofNat 5 i.val))
        (by intro impossible;cases impossible) (native_other i different)
  have stack : Reference.AArch64.sp (after s 1 profile address) = Reference.AArch64.sp s :=
    fields (.GPR (31#5)) (by decide +kernel) (by decide +kernel)
  have vector (i : Fin 32) : Reference.AArch64.readVector (after s 1 profile address) i = Reference.AArch64.readVector s i :=
    fields (.SFP (BitVec.ofNat 5 i.val)) (by intro impossible;cases impossible) (by intro impossible;cases impossible)
  have bits (flag : PFlag) : read_flag flag (after s 1 profile address).machine = read_flag flag s.machine := by
    change r (.FLAG flag) (after s 1 profile address).machine = r (.FLAG flag) s.machine
    exact fields (.FLAG flag) (by intro impossible;cases impossible) (by intro impossible;cases impossible)
  refine ⟨?_,?_,?_,?_⟩
  · intro i
    by_cases selected : i = 10
    · subst i
      refine ⟨.Vlong ((read_mem_bytes 1 address s.machine).setWidth 64),
        (read_mem_bytes 1 address s.machine).setWidth 64,0#8,?_,rfl,?_⟩
      · exact Arm64CiliumCallerConfigByteSecondFrames.gpr10 stores entry sources words tags headerReads wordSlots tagSlots
      · simpa [Arm64CodeRegisters.Coordinate,Reference.Provenance.AArch64.materialize,Arm64CiliumCallerNativeConfigByte.register] using
          (Arm64CiliumCallerNativeConfigByte.frame s 1 profile address profileRead readable).2.1
    · obtain ⟨value,raw,tag,read,valueRep,coordinate⟩ := h.gpr i
      refine ⟨value,raw,tag,?_,valueRep,?_⟩
      · rw [Arm64CiliumCallerConfigByteSecondFrames.other_gpr stores entry sources words tags headerReads wordSlots tagSlots i selected]
        exact read
      · rw [gprs i selected]
        exact Arm64CodeRegisters.coordinate_transport program coordinate
  · obtain ⟨offset,read,coordinate⟩ := h.sp
    refine ⟨offset,?_,stack.trans coordinate⟩
    rw [Arm64CiliumCallerConfigByteSecondFrames.sp stores entry sources headerReads]
    exact read
  · intro i
    rw [Arm64CiliumCallerConfigByteSecondFrames.vectors stores entry vectors pointers i,vector i]
    exact h.vectors i
  · have flags := h.flags
    unfold Arm64Nop.FlagsRepresent at flags ⊢
    rw [Arm64CiliumCallerConfigByteSecondFrames.flags stores entry sources headerReads]
    simpa only [bits] using flags

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondRegisters
