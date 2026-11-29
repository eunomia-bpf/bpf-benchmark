import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeFirstSTR
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackStoreEntry
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterTail

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVFirstSTRPair
open Arm64CiliumCallerNativeFirstSTR

/-- The actual entry readers and complete code-aware relation derive physical
SP and RETURN10 R30. The source raw zero is not the native LR value. -/
theorem entry_values {before : CC.Mem} {entry ctx : CC.Block} {ctxOfs : CC.Integers.Ptrofs}
    {inputs : Fin 30 → BitVec 64} {flagInputs : Fin 4 → BitVec 64} {vectorInputs : Fin 64 → BitVec 64}
    (reads : Arm64CiliumCallerReaderEntry.Reads before entry ctx ctxOfs inputs flagInputs vectorInputs)
    {labels : Arm64CodeRegisters.Labels} {addresses : Arm64Registers.PointerOrigins}
    {origins : Reference.Provenance.AArch64.Origins} {s : Reference.AArch64.State}
    (rep : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      before.nextblock before (.Vptr entry 0) s) :
    Reference.AArch64.sp s = origins.stack ∧
    Reference.AArch64.gpr s 30 = origins.returnAddress := by
  obtain ⟨offset,spRead,spEq⟩ := rep.sp
  have zero := CC.Val.Vlong.inj (Option.some.inj (spRead.symm.trans reads.sp))
  subst offset
  have stack : Reference.AArch64.sp s = origins.stack := by
    simpa only [BitVec.zero_add] using spEq
  obtain ⟨value,raw,tag,read,bits,coordinate⟩ := rep.gpr 30
  have r30 := reads.gprs 30
  change Arm64EntryMemory.gpr before.nextblock before (.Vptr entry 0) 30 =
    some (.Vlong (0#64),.Vint (10#32)) at r30
  obtain ⟨valueEq,tagEq⟩ := Prod.mk.inj (Option.some.inj (read.symm.trans r30))
  cases valueEq
  have tagBits := CC.Val.Vint.inj tagEq
  have tagSmall : tag = (10#8) := by
    simpa using congrArg (fun x : BitVec 32 => x.setWidth 8) tagBits
  subst tag
  change raw = (0#64) at bits
  subst raw
  refine ⟨stack,?_⟩
  simpa [Arm64CodeRegisters.Coordinate,Reference.Provenance.AArch64.materialize] using coordinate

/-- Pair the actual first native STR with the SAME concrete source stores.
The kind3 base binding is an explicit invocation contract. Native writable
bytes/alignment are current inputs, not a successful-step or final-memory oracle. -/
theorem paired {m supplied before : CC.Mem} {entry ctx : CC.Block} {ctxOfs : CC.Integers.Ptrofs}
    {inputs : Fin 30 → BitVec 64} {flagInputs : Fin 4 → BitVec 64} {vectorInputs : Fin 64 → BitVec 64}
    (reads : Arm64CiliumCallerReaderEntry.Reads before entry ctx ctxOfs inputs flagInputs vectorInputs)
    {labels : Arm64CodeRegisters.Labels} {addresses : Arm64Registers.PointerOrigins}
    {origins : Reference.Provenance.AArch64.Origins} (s : Reference.AArch64.State)
    (rep : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      before.nextblock before (.Vptr entry 0) s)
    {locals : Arm64CiliumCallerDefaults.Locals m} {base original : BitVec 64}
    (cache : Arm64CiliumCallerReturnMemory.Store (supplied := supplied) locals base)
    (storage : Arm64CiliumCallerHeaderTailValues.Storage m)
    (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (word : Arm64CiliumCallerMemoryWriterWord.Store (before := cache.after) storage base)
    (payload : Arm64CiliumCallerMemoryWriterPayload.Store (before := word.after) storage)
    (tags : Arm64CiliumCallerMemoryWriterTag.Store (before := payload.after) storage original)
    (baseBinding : base = origins.returnAddress)
    (sourceSP : CC.Mem.load .Mint64 supplied (scalars.block 0) 0 =
      some (.Vlong Arm64CiliumCallerSPPreindex.delta))
    (profile : MemoryProfile) (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (address s) 8 = true)
    (aligned : MemoryMode.spAligned .checked s.machine) (noError : read_err s.machine = .None)
    (origin : BitVec 64) (pc : Reference.AArch64.pc s = origin)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine) :
    Reference.AArch64.step s = ⟨after s profile,[observation s],none⟩ ∧
    CC.Mem.load .Mint64 tags.after (storage.block 0) 0 = some (.Vlong (Reference.AArch64.gpr s 30)) ∧
    CC.Mem.load .Mint64 tags.after (scalars.block 0) 0 = some (.Vlong Arm64CiliumCallerSPPreindex.delta) ∧
    Reference.AArch64.sp (after s profile) = origins.stack - (32#64) ∧
    Reference.AArch64.pc (after s profile) = origin + (4#64) ∧
    data s = (List.range 8).map (fun i => BitVec.extractLsb' (i*8) 8 base) := by
  obtain ⟨spValue,lrValue⟩ := entry_values reads rep
  have lrBase : Reference.AArch64.gpr s 30 = base := lrValue.trans baseBinding.symm
  have values := Arm64CiliumCallerMOVMemoryWriterTagLoop.data_values word payload tags
  have obs := observations s profile
  refine ⟨reference_step s profile profileRead writable aligned noError (fetched origin s pc code),
    ?_,Arm64CiliumCallerMOVMemoryWriterTail.sp_read cache storage scalars word payload tags sourceSP,?_,?_,?_⟩
  · rw [lrBase];exact values.1
  · simpa only [address,spValue,BitVec.sub_eq_add_neg] using obs.1
  · simpa only [pc] using obs.2.1
  · simp only [data,lrBase]

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVFirstSTRPair
