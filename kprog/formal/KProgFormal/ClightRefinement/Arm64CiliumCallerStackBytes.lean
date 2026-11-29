import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeSTRBytes
import KProgFormal.ClightRefinement.Arm64CiliumCallerWordBytes

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerStackBytes
open Arm64CiliumCallerNativeFirstSTR
open Arm64CiliumCallerNativeSTRBytes

/-- The actual word store establishes all32 source/native stack byte and
permission observations from the CURRENT supplied region, preserving undefined
bytes beyond the write. No final region or successful byte-load premise. -/
theorem word_region {before final : CC.Mem} {block : CC.Block} {value : BitVec 64}
    (s : Reference.AArch64.State) (profile : MemoryProfile)
    (stored : CC.Mem.store .Mint64 before block 0 (.Vlong value) = some final)
    (binding : value = Reference.AArch64.gpr s 30)
    (prior : Arm64CiliumCallerNativeMemory.Region before (view s.machine profile)
      block 0 (address s) 32) :
    Arm64CiliumCallerNativeMemory.Region final
      (view (after s profile).machine (afterProfile s profile)) block 0 (address s) 32 := by
  refine ⟨?_,?_,?_⟩
  · intro i
    change profile.readable _ = CC.Mem.perm final block _ .Cur .Readable
    rw [CC.Mem.perm_store stored]
    exact prior.readable i
  · intro i
    change profile.writable _ = CC.Mem.perm final block _ .Cur .Writable
    rw [CC.Mem.perm_store stored]
    exact prior.writable i
  · intro i readable
    have delta := distance (address s) i
    by_cases small : i.val < 8
    · have loaded := Arm64CiliumCallerWordBytes.load stored ⟨i.val,small⟩
      rw [binding] at loaded
      change CC.Mem.load .Mint8unsigned final block (0+(i.val : Int)) = _
      simp only [Int.zero_add]
      change CC.Mem.load .Mint8unsigned final block (i.val : Int) =
        some (if (if (address s+BitVec.ofNat 64 i.val-address s).toNat < 8 then true
          else profile.initialized _) then .Vint ((read_mem _ (after s profile).machine).setWidth 32) else .Vundef)
      rw [delta,ite_eq_left small,ite_eq_left rfl,written_byte s profile ⟨i.val,small⟩]
      exact loaded
    · let j : Fin 24 := ⟨i.val-8,by omega⟩
      have offset : (i.val : Int) = 8+(j.val : Int) := by dsimp only [j];omega
      have old := prior.bytes i readable
      change CC.Mem.load .Mint8unsigned final block (0+(i.val : Int)) = _
      simp only [Int.zero_add]
      change CC.Mem.load .Mint8unsigned final block (i.val : Int) =
        some (if (if (address s+BitVec.ofNat 64 i.val-address s).toNat < 8 then true
          else profile.initialized _) then .Vint ((read_mem _ (after s profile).machine).setWidth 32) else .Vundef)
      rw [delta,ite_eq_right small,unwritten_byte s profile i (by omega),offset,
        Arm64CiliumCallerWordBytes.tail stored j]
      dsimp only [view,read_mem,read_store] at old ⊢
      simp only [Int.zero_add,offset] at old
      exact old

/-- The SAME returned cache and concrete word/payload/tag stores transport the
supplied private stack binding to the actual first STR state. The provider's
supplied heap is the starting point; no earlier heap is framed across it. -/
theorem stores {m supplied : CC.Mem} {locals : Arm64CiliumCallerDefaults.Locals m}
    {base original : BitVec 64}
    (cache : Arm64CiliumCallerReturnMemory.Store (supplied := supplied) locals base)
    (storage : Arm64CiliumCallerHeaderTailValues.Storage m)
    (word : Arm64CiliumCallerMemoryWriterWord.Store (before := cache.after) storage base)
    (payload : Arm64CiliumCallerMemoryWriterPayload.Store (before := word.after) storage)
    (tags : Arm64CiliumCallerMemoryWriterTag.Store (before := payload.after) storage original)
    (s : Reference.AArch64.State) (profile : MemoryProfile)
    (binding : base = Reference.AArch64.gpr s 30)
    (prior : Arm64CiliumCallerNativeMemory.Region supplied (view s.machine profile)
      (storage.block 0) 0 (address s) 32) :
    Arm64CiliumCallerNativeMemory.Region tags.after
      (view (after s profile).machine (afterProfile s profile)) (storage.block 0) 0 (address s) 32 := by
  have cached := Arm64CiliumCallerLinkedReturnOutcomes.cache_region cache (storage.binding 0)
    (by decide +kernel) (by decide +kernel) _ 0 (address s) 32 prior
  have written := word_region s profile word.stored binding cached
  have payloadRegion := Arm64CiliumCallerNativeStackMemory.transport (storage.block 0) payload.access
    (Arm64CiliumCallerMemoryWriterPayload.bound_frame payload (storage.binding 0) (by decide +kernel))
    _ 0 (address s) 32 written
  exact Arm64CiliumCallerNativeStackMemory.transport (storage.block 0) tags.access
    (Arm64CiliumCallerMemoryWriterTag.bound_frame tags (storage.binding 0) (by decide +kernel))
    _ 0 (address s) 32 payloadRegion

/-- Couple the very same source store results and byte Region with the actual
checked native transition and its actual final machine-memory/profile binding. -/
theorem refines {m supplied : CC.Mem} {locals : Arm64CiliumCallerDefaults.Locals m}
    {base original : BitVec 64}
    (cache : Arm64CiliumCallerReturnMemory.Store (supplied := supplied) locals base)
    (storage : Arm64CiliumCallerHeaderTailValues.Storage m)
    (word : Arm64CiliumCallerMemoryWriterWord.Store (before := cache.after) storage base)
    (payload : Arm64CiliumCallerMemoryWriterPayload.Store (before := word.after) storage)
    (tags : Arm64CiliumCallerMemoryWriterTag.Store (before := payload.after) storage original)
    (s : Reference.AArch64.State) (profile : MemoryProfile)
    (binding : base = Reference.AArch64.gpr s 30)
    (prior : Arm64CiliumCallerNativeMemory.Region supplied (view s.machine profile)
      (storage.block 0) 0 (address s) 32)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (address s) 8 = true)
    (aligned : MemoryMode.spAligned .checked s.machine) (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine =
      some (Arm64CiliumCallerNativeCode.instruction 0).encoding) :
    Reference.AArch64.step s = ⟨after s profile,[observation s],none⟩ ∧
    Arm64CiliumCallerNativeMemory.Region tags.after
      (view (after s profile).machine (afterProfile s profile)) (storage.block 0) 0 (address s) 32 :=
  ⟨reference_step s profile profileRead writable aligned noError fetched,
    stores cache storage word payload tags s profile binding prior⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerStackBytes
