import KProgFormal.ClightRefinement.X86CallFrameClearWord

noncomputable section
namespace KProgFormal.ClightRefinement.X86CallFrameClear

export X86CallFrameClearWord (temps stable_temps)

/-- Writable rights construct the exported pointer arm's null store and frame. -/
theorem execute (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (valueLayout : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (function : CC.Function) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem)
    (slot : Fin 6) (binding pointerBlock : CC.Block) (pointerOffset : CC.Integers.Ptrofs)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (pointerRead : CC.Mem.load CC.Mptr memory binding
      (CC.Integers.Ptrofs.unsigned (X86CallFrameClearWord.pointerOffset slot)) = some (.Vptr pointerBlock pointerOffset))
    (pointerNonvolatile : ge.genv_genv.toSenv.block_is_volatile pointerBlock = false)
    (pointerWritable : CC.Mem.validAccess memory .Mint64 pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset) .Writable = true) :
    ∃ after,
    CC.Mem.store .Mint64 memory pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset) (.Vlong (0#64)) = some after ∧
    CC.Star (CC.Step2 ge) (.State function (X86CallFrameStages.clear slot) k e le memory) CC.E0
      (.State function .Sskip k e (temps le slot pointerBlock pointerOffset) after) ∧
    CC.Mem.load .Mint64 after pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset) = some (.Vlong (0#64)) ∧
    after.access = memory.access ∧ after.nextblock = memory.nextblock ∧
    (∀ chunk other offset, other ≠ pointerBlock →
      CC.Mem.load chunk after other offset = CC.Mem.load chunk memory other offset) := by
  have existsStore : ∃ after, CC.Mem.store .Mint64 memory pointerBlock
      (CC.Integers.Ptrofs.unsigned pointerOffset) (.Vlong (0#64)) = some after := by
    simp only [CC.Mem.store, pointerWritable, ite_true]; exact ⟨_, rfl⟩
  obtain ⟨after, stored⟩ := existsStore
  refine ⟨after, stored, ?_, CC.Mem.load_store_same stored,
    CC.Mem.store_access stored, CC.Mem.store_nextblock stored, ?_⟩
  · exact X86CallFrameClearWord.execute_stores ge function e le memory after k slot
      binding pointerBlock pointerOffset layout.bindings valueLayout bindingRead pointerRead pointerNonvolatile stored
  · intro chunk other offset different
    exact CC.Mem.load_store_other stored chunk other offset (.inl different)

/-- The actual true guard composes with the exported pointer read and null store. -/
theorem selected (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (valueLayout : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (function : CC.Function) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem)
    (slot : Fin 6) (binding pointerBlock : CC.Block) (pointerOffset : CC.Integers.Ptrofs) (sp : BitVec 64)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (observedSp : le.get X86_program_profile_bpf.___x86_sv_sp = some (.Vlong sp))
    (decision : X86CallFrameStages.selected slot sp = true)
    (pointerRead : CC.Mem.load CC.Mptr memory binding
      (CC.Integers.Ptrofs.unsigned (X86CallFrameClearWord.pointerOffset slot)) = some (.Vptr pointerBlock pointerOffset))
    (pointerNonvolatile : ge.genv_genv.toSenv.block_is_volatile pointerBlock = false)
    (pointerWritable : CC.Mem.validAccess memory .Mint64 pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset) .Writable = true) :
    ∃ after,
    CC.Mem.store .Mint64 memory pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset) (.Vlong (0#64)) = some after ∧
    CC.Star (CC.Step2 ge) (.State function (X86CallFrameStages.stage slot) k e le memory) CC.E0
      (.State function .Sskip k e (temps le slot pointerBlock pointerOffset) after) ∧
    CC.Mem.load .Mint64 after pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset) = some (.Vlong (0#64)) ∧
    after.access = memory.access ∧ after.nextblock = memory.nextblock ∧
    (∀ chunk other offset, other ≠ pointerBlock →
      CC.Mem.load chunk after other offset = CC.Mem.load chunk memory other offset) := by
  have chosen := X86CallFrameStages.choose ge function e le k memory slot sp observedSp
  simp only [X86CallFrameStages.arm, decision, ite_true] at chosen
  obtain ⟨after, stored, cleared, pointerBack, access, frontier, frame⟩ :=
    execute ge layout valueLayout function e le (X86CallFrameStages.continuation slot k) memory slot
      binding pointerBlock pointerOffset bindingRead pointerRead pointerNonvolatile pointerWritable
  have finished := star_trans chosen.sound (star_trans cleared
    (X86CallFrameStages.finish ge function e
      (temps le slot pointerBlock pointerOffset) k after slot).sound)
  exact ⟨after, stored, finished, pointerBack, access, frontier, frame⟩

end KProgFormal.ClightRefinement.X86CallFrameClear
