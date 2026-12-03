import KProgFormal.ClightRefinement.X86CallFrameClearWord

noncomputable section
namespace KProgFormal.ClightRefinement.X86CallFrameClear

export X86CallFrameClearWord (temps stable_temps)

/-- Writable rights construct both shared-word clearing stores. The original
nested loops retain numeric-word and null-pointer readbacks and the memory frame. -/
theorem execute (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (valueLayout : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (function : CC.Function) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem)
    (slot : Fin 6) (binding tagBlock pointerBlock : CC.Block) (tagOffset pointerOffset : CC.Integers.Ptrofs)
    (word : BitVec 64)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (tagRead : CC.Mem.load CC.Mptr memory binding 64 = some (.Vptr tagBlock tagOffset))
    (pointerRead : CC.Mem.load CC.Mptr memory binding
      (CC.Integers.Ptrofs.unsigned (X86CallFrameClearWord.pointerOffset slot)) = some (.Vptr pointerBlock pointerOffset))
    (wordRead : CC.Mem.load .Mint64 memory tagBlock (CC.Integers.Ptrofs.unsigned tagOffset) = some (.Vlong word))
    (notHeader : tagBlock ≠ binding) (different : tagBlock ≠ pointerBlock)
    (tagNonvolatile : ge.genv_genv.toSenv.block_is_volatile tagBlock = false)
    (pointerNonvolatile : ge.genv_genv.toSenv.block_is_volatile pointerBlock = false)
    (tagWritable : CC.Mem.validAccess memory .Mint64 tagBlock (CC.Integers.Ptrofs.unsigned tagOffset) .Writable = true)
    (pointerWritable : CC.Mem.validAccess memory .Mint64 pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset) .Writable = true) :
    ∃ middle after,
    CC.Mem.store .Mint64 memory tagBlock (CC.Integers.Ptrofs.unsigned tagOffset)
      (.Vlong (X86CallFrameClearWord.clearedWord slot word)) = some middle ∧
    CC.Mem.store .Mint64 middle pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset) (.Vlong (0#64)) = some after ∧
    CC.Star (CC.Step2 ge) (.State function (X86CallFrameStages.clear slot) k e le memory) CC.E0
      (.State function .Sskip k e (temps le slot tagBlock pointerBlock tagOffset pointerOffset word) after) ∧
    CC.Mem.load .Mint64 after tagBlock (CC.Integers.Ptrofs.unsigned tagOffset) =
      some (.Vlong (X86CallFrameClearWord.clearedWord slot word)) ∧
    CC.Mem.load .Mint64 after pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset) = some (.Vlong (0#64)) ∧
    after.access = memory.access ∧ after.nextblock = memory.nextblock ∧
    (∀ chunk other offset, other ≠ tagBlock → other ≠ pointerBlock →
      CC.Mem.load chunk after other offset = CC.Mem.load chunk memory other offset) := by
  have firstExists : ∃ middle, CC.Mem.store .Mint64 memory tagBlock
      (CC.Integers.Ptrofs.unsigned tagOffset) (.Vlong (X86CallFrameClearWord.clearedWord slot word)) = some middle := by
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
  · exact X86CallFrameClearWord.execute_stores ge function e le memory middle after k slot
      binding tagBlock pointerBlock tagOffset pointerOffset word layout.bindings valueLayout
      bindingRead tagRead pointerRead wordRead notHeader tagNonvolatile pointerNonvolatile tagStored pointerStored
  · exact (CC.Mem.load_store_other pointerStored .Mint64 tagBlock _ (.inl different)).trans
      (CC.Mem.load_store_same tagStored)
  · intro chunk other offset notTag notPointer
    exact (CC.Mem.load_store_other pointerStored chunk other offset (.inl notPointer)).trans
      (CC.Mem.load_store_other tagStored chunk other offset (.inl notTag))

/-- The actual true guard composes with both nested loops and their volatile
builtins, using stores derived from the initial writable rights. -/
theorem selected (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (valueLayout : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (function : CC.Function) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem)
    (slot : Fin 6) (binding tagBlock pointerBlock : CC.Block) (tagOffset pointerOffset : CC.Integers.Ptrofs)
    (word sp : BitVec 64)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (observedSp : le.get X86_program_profile_bpf.___x86_sv_sp = some (.Vlong sp))
    (decision : X86CallFrameStages.selected slot sp = true)
    (tagRead : CC.Mem.load CC.Mptr memory binding 64 = some (.Vptr tagBlock tagOffset))
    (pointerRead : CC.Mem.load CC.Mptr memory binding
      (CC.Integers.Ptrofs.unsigned (X86CallFrameClearWord.pointerOffset slot)) = some (.Vptr pointerBlock pointerOffset))
    (wordRead : CC.Mem.load .Mint64 memory tagBlock (CC.Integers.Ptrofs.unsigned tagOffset) = some (.Vlong word))
    (notHeader : tagBlock ≠ binding) (different : tagBlock ≠ pointerBlock)
    (tagNonvolatile : ge.genv_genv.toSenv.block_is_volatile tagBlock = false)
    (pointerNonvolatile : ge.genv_genv.toSenv.block_is_volatile pointerBlock = false)
    (tagWritable : CC.Mem.validAccess memory .Mint64 tagBlock (CC.Integers.Ptrofs.unsigned tagOffset) .Writable = true)
    (pointerWritable : CC.Mem.validAccess memory .Mint64 pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset) .Writable = true) :
    ∃ middle after,
    CC.Mem.store .Mint64 memory tagBlock (CC.Integers.Ptrofs.unsigned tagOffset)
      (.Vlong (X86CallFrameClearWord.clearedWord slot word)) = some middle ∧
    CC.Mem.store .Mint64 middle pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset) (.Vlong (0#64)) = some after ∧
    CC.Star (CC.Step2 ge) (.State function (X86CallFrameStages.stage slot) k e le memory) CC.E0
      (.State function .Sskip k e (temps le slot tagBlock pointerBlock tagOffset pointerOffset word) after) ∧
    CC.Mem.load .Mint64 after tagBlock (CC.Integers.Ptrofs.unsigned tagOffset) =
      some (.Vlong (X86CallFrameClearWord.clearedWord slot word)) ∧
    CC.Mem.load .Mint64 after pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset) = some (.Vlong (0#64)) ∧
    after.access = memory.access ∧ after.nextblock = memory.nextblock ∧
    (∀ chunk other offset, other ≠ tagBlock → other ≠ pointerBlock →
      CC.Mem.load chunk after other offset = CC.Mem.load chunk memory other offset) := by
  have chosen := X86CallFrameStages.choose ge function e le k memory slot sp observedSp
  simp only [X86CallFrameStages.arm, decision, ite_true] at chosen
  obtain ⟨middle, after, tagStored, pointerStored, cleared, tagBack, pointerBack, access, frontier, frame⟩ :=
    execute ge layout valueLayout function e le (X86CallFrameStages.continuation slot k) memory slot
      binding tagBlock pointerBlock tagOffset pointerOffset word bindingRead tagRead pointerRead wordRead
      notHeader different tagNonvolatile pointerNonvolatile tagWritable pointerWritable
  have finished := star_trans chosen.sound (star_trans cleared
    (X86CallFrameStages.finish ge function e
      (temps le slot tagBlock pointerBlock tagOffset pointerOffset word) k after slot).sound)
  exact ⟨middle, after, tagStored, pointerStored, finished, tagBack, pointerBack, access, frontier, frame⟩

end KProgFormal.ClightRefinement.X86CallFrameClear
