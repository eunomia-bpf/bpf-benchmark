import KProgFormal.ClightRefinement.X86ProducerPushMetadataClearWord

noncomputable section
namespace KProgFormal.ClightRefinement.X86ProducerPushMetadataClear
open X86ProducerLayout (ge)
open X86ProducerPushBody (handler)
export X86ProducerPushMetadataClearWord (temps clearedWord)

/-- Writable rights construct both shared-word clearing stores. The original
nested loops retain numeric-word and null-pointer readbacks and the memory frame. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem)
    (binding tagBlock pointerBlock : CC.Block) (tagOffset pointerOffset : CC.Integers.Ptrofs)
    (word : BitVec 64)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (tagRead : CC.Mem.load CC.Mptr memory binding 64 = some (.Vptr tagBlock tagOffset))
    (pointerRead : CC.Mem.load CC.Mptr memory binding
      (CC.Integers.Ptrofs.unsigned (56#64)) = some (.Vptr pointerBlock pointerOffset))
    (wordRead : CC.Mem.load .Mint64 memory tagBlock (CC.Integers.Ptrofs.unsigned tagOffset) = some (.Vlong word))
    (notHeader : tagBlock ≠ binding) (different : tagBlock ≠ pointerBlock)
    (tagNonvolatile : ge.genv_genv.toSenv.block_is_volatile tagBlock = false)
    (pointerNonvolatile : ge.genv_genv.toSenv.block_is_volatile pointerBlock = false)
    (tagWritable : CC.Mem.validAccess memory .Mint64 tagBlock (CC.Integers.Ptrofs.unsigned tagOffset) .Writable = true)
    (pointerWritable : CC.Mem.validAccess memory .Mint64 pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset) .Writable = true) :
    ∃ middle after,
    CC.Mem.store .Mint64 memory tagBlock (CC.Integers.Ptrofs.unsigned tagOffset)
      (.Vlong (clearedWord word)) = some middle ∧
    CC.Mem.store .Mint64 middle pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset) (.Vlong (0#64)) = some after ∧
    CC.Star (CC.Step2 ge) (.State handler (X86ProducerPushMetadataSource.clear 5) k e le memory) CC.E0
      (.State handler .Sskip k e (temps le tagBlock pointerBlock tagOffset pointerOffset word) after) ∧
    CC.Mem.load .Mint64 after tagBlock (CC.Integers.Ptrofs.unsigned tagOffset) =
      some (.Vlong (clearedWord word)) ∧
    CC.Mem.load .Mint64 after pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset) = some (.Vlong (0#64)) ∧
    after.access = memory.access ∧ after.nextblock = memory.nextblock ∧
    (∀ chunk other offset, other ≠ tagBlock → other ≠ pointerBlock →
      CC.Mem.load chunk after other offset = CC.Mem.load chunk memory other offset) := by
  have firstExists : ∃ middle, CC.Mem.store .Mint64 memory tagBlock
      (CC.Integers.Ptrofs.unsigned tagOffset) (.Vlong (clearedWord word)) = some middle := by
    simp only [CC.Mem.store, tagWritable, ite_true]; exact ⟨_, rfl⟩
  obtain ⟨middle, tagStored⟩ := firstExists
  have nextPermission := (CC.Mem.validAccess_store_eq tagStored .Mint64 pointerBlock
    (CC.Integers.Ptrofs.unsigned pointerOffset) .Writable).trans pointerWritable
  have secondExists : ∃ after, CC.Mem.store .Mint64 middle pointerBlock
      (CC.Integers.Ptrofs.unsigned pointerOffset) (.Vlong (0#64)) = some after := by
    simp only [CC.Mem.store, nextPermission, ite_true]; exact ⟨_, rfl⟩
  obtain ⟨after, pointerStored⟩ := secondExists
  refine ⟨middle, after, tagStored, pointerStored, ?_, ?_, CC.Mem.load_store_same pointerStored,
    (CC.Mem.store_access pointerStored).trans (CC.Mem.store_access tagStored),
    (CC.Mem.store_nextblock pointerStored).trans (CC.Mem.store_nextblock tagStored), ?_⟩
  · exact X86ProducerPushMetadataClearWord.execute_stores handler e le memory middle after k
      binding tagBlock pointerBlock tagOffset pointerOffset word
      bindingRead tagRead pointerRead wordRead notHeader tagNonvolatile pointerNonvolatile tagStored pointerStored
  · exact (CC.Mem.load_store_other pointerStored .Mint64 tagBlock _ (.inl different)).trans
      (CC.Mem.load_store_same tagStored)
  · intro chunk other offset notTag notPointer
    exact (CC.Mem.load_store_other pointerStored chunk other offset (.inl notPointer)).trans
      (CC.Mem.load_store_other tagStored chunk other offset (.inl notTag))

theorem stable (le : CC.TempEnv) (tagBlock pointerBlock : CC.Block)
    (tagOffset pointerOffset : CC.Integers.Ptrofs) (word : BitVec 64) :
    (temps le tagBlock pointerBlock tagOffset pointerOffset word).get X86_program_profile_bpf.___x86_bind = le.get X86_program_profile_bpf.___x86_bind ∧
    (temps le tagBlock pointerBlock tagOffset pointerOffset word).get X86_program_profile_bpf.___x86_sv_index = le.get X86_program_profile_bpf.___x86_sv_index ∧
    (temps le tagBlock pointerBlock tagOffset pointerOffset word).get X86_program_profile_bpf.___x86_sv_width = le.get X86_program_profile_bpf.___x86_sv_width ∧
    (temps le tagBlock pointerBlock tagOffset pointerOffset word).get X86_program_profile_bpf.___x86_l_pp_value = le.get X86_program_profile_bpf.___x86_l_pp_value := by
  simp +decide [temps, X86ProducerPushMetadataClearWord.wordTemps, CC.PTree.gso]

end KProgFormal.ClightRefinement.X86ProducerPushMetadataClear
