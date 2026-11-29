import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVADRPFrames
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigADRP

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVADRPPending
open Arm64CiliumCallerMOVADRPWrite (Stores)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerNativeConfigADRP (after)

/-- Intermediate ADRP/GOT resource. X8's source symbol and native GOT page
remain distinct facts until the actual following GOT load. All other full
register clauses remain, including CODE9. The complete endpoint is unchanged. -/
structure Pending (labels : Arm64CodeRegisters.Labels) (addresses : Arm64Registers.PointerOrigins)
    (origins : Reference.Provenance.AArch64.Origins) (memory : CC.Mem) (entry : CC.Val)
    (s : Reference.AArch64.State) (configAddress gotPage : BitVec 64) : Prop where
  gpr : ∀ i : Fin 31,i ≠ 8 → ∃ value raw tag,
    Arm64EntryMemory.gpr memory.nextblock memory entry i.val = some (value,.Vint (tag.setWidth 32)) ∧
    Arm64Registers.ValueRep addresses value raw ∧
    Arm64CodeRegisters.Coordinate labels origins s raw tag (Reference.AArch64.gpr s i)
  sp : ∃ offset,Arm64EntryMemory.borrowed memory.nextblock .Mint64 memory entry Arm64Program._sp =
    some (.Vlong offset) ∧ Reference.AArch64.sp s = offset+origins.stack
  vectors : ∀ i,Arm64EntryMemory.vector memory.nextblock memory entry i = some
    (.Vlong ((Reference.AArch64.readVector s i).setWidth 64),
      .Vlong (((Reference.AArch64.readVector s i) >>> 64).setWidth 64))
  flags : Arm64Nop.FlagsRepresent memory.nextblock memory entry s
  source8 : Arm64EntryMemory.gpr memory.nextblock memory entry 8 =
    some (.Vptr Arm64CiliumCallerMOVADRPSource.symbolBlock 0,.Vint (7#32))
  symbol : addresses Arm64CiliumCallerMOVADRPSource.symbolBlock = some configAddress
  native8 : Reference.AArch64.gpr s 8 = gotPage

private theorem native_other : ∀ i : Fin 31,i ≠ 8 →
    StateField.GPR (BitVec.ofNat 5 i.val) ≠ .GPR (8#5) := by decide +kernel

/-- Construct all intermediate clauses from the SAME two actual stores and
actual ADRP effects. No after relation or symbol-pointer/page equality is given. -/
theorem pending {m before : CC.Mem} {wordCells : Cells false m} {tagCells : Cells true m}
    (stores : Stores before wordCells tagCells) (entry : Header m) (sources : Sources m)
    (words : Table false m) (tags : Table true m)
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
    (origin configAddress gotPage : BitVec 64) (immhi : BitVec 19) (immlo : BitVec 2)
    (pc : Reference.AArch64.pc s = origin+8#64)
    (symbol : addresses Arm64CiliumCallerMOVADRPSource.symbolBlock = some configAddress)
    (relocation : Arm64CiliumCallerNativeConfigADRP.result (origin+8#64) immhi immlo = gotPage) :
    Pending labels addresses origins stores.after (.Vptr entry.block 0) (after s immhi immlo) configAddress gotPage := by
  rcases Arm64CiliumCallerNativeConfigADRP.frame s immhi immlo with
    ⟨_,_,_,fields,_,_,_,program,_,_,_⟩
  have gprs (i : Fin 31) (different : i ≠ 8) : Reference.AArch64.gpr (after s immhi immlo) i =
      Reference.AArch64.gpr s i := fields (.GPR (BitVec.ofNat 5 i.val))
        (by intro impossible;cases impossible) (native_other i different)
  have stack : Reference.AArch64.sp (after s immhi immlo) = Reference.AArch64.sp s :=
    fields (.GPR (31#5)) (by decide +kernel) (by decide +kernel)
  have vector (i : Fin 32) : Reference.AArch64.readVector (after s immhi immlo) i =
      Reference.AArch64.readVector s i := fields (.SFP (BitVec.ofNat 5 i.val))
        (by intro impossible;cases impossible) (by intro impossible;cases impossible)
  have bits (flag : PFlag) : read_flag flag (after s immhi immlo).machine = read_flag flag s.machine := by
    change r (.FLAG flag) (after s immhi immlo).machine = r (.FLAG flag) s.machine
    exact fields (.FLAG flag) (by intro impossible;cases impossible) (by intro impossible;cases impossible)
  refine ⟨?_,?_,?_,?_,?_,symbol,?_⟩
  · intro i different
    obtain ⟨value,raw,tag,read,valueRep,coordinate⟩ := rep.gpr i
    refine ⟨value,raw,tag,?_,valueRep,?_⟩
    · rw [Arm64CiliumCallerMOVADRPFrames.other_gpr stores entry sources words tags
        headerReads wordSlots tagSlots i different]
      exact read
    · rw [gprs i different]
      exact Arm64CodeRegisters.coordinate_transport program coordinate
  · obtain ⟨offset,read,coordinate⟩ := rep.sp
    refine ⟨offset,?_,stack.trans coordinate⟩
    rw [Arm64CiliumCallerMOVADRPFrames.sp stores entry sources headerReads]
    exact read
  · intro i
    rw [Arm64CiliumCallerMOVADRPFrames.vectors stores entry vectors pointers i,vector i]
    exact rep.vectors i
  · have flags := rep.flags
    unfold Arm64Nop.FlagsRepresent at flags ⊢
    rw [Arm64CiliumCallerMOVADRPFrames.flags stores entry sources headerReads]
    simpa only [bits] using flags
  · exact Arm64CiliumCallerMOVADRPFrames.gpr8 stores entry sources words tags headerReads wordSlots tagSlots
  · exact (Arm64CiliumCallerNativeConfigADRP.target origin gotPage s immhi immlo pc relocation).1

/-- The actual source symbol coordinate is available separately from GOT page. -/
theorem source_value {labels addresses origins memory entry s configAddress gotPage}
    (h : Pending labels addresses origins memory entry s configAddress gotPage) :
    Arm64Registers.ValueRep addresses (.Vptr Arm64CiliumCallerMOVADRPSource.symbolBlock 0) configAddress :=
  ⟨configAddress,h.symbol,(BitVec.add_zero _).symm⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVADRPPending
