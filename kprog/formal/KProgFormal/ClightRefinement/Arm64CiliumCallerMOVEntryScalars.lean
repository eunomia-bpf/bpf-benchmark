import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVStackTags
import KProgFormal.ClightRefinement.Arm64CiliumCallerEntryScalars

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVEntryScalars
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerEntryScalars (Locals declaration row name ty rhs after narrow chunk value inputValue)

private theorem modes : ∀ i : Fin 2,CC.accessMode (ty i) = .By_value (chunk i) := by decide +kernel
private theorem constants (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) : ∀ i : Fin 2,
    CC.doEvalExpr ge e le m (rhs i) = some (inputValue i) ∧
    CC.Cop.semCast (inputValue i) (CC.typeof (rhs i)) (ty i) m = some (value i) ∧
    CC.Val.loadResult (chunk i) (value i) = value i := by
  simp only [Fin.forall_fin_succ,Fin.forall_fin_zero]
  repeat' apply And.intro
  all_goals first | rfl | trivial

/-- The current795allocator supplies the original two local bindings. -/
theorem resources (m : CC.Mem) : Nonempty (Locals m) := by
  have names : CC.listNorepet (CC.varNames procedure.fn_vars) := by
    cases Arm64CiliumCallerMOVAllocation.entry_valid m .Vundef with
    | intro hn _ _ _ _ => exact hn
  have witness : ∀ i,∃ block,(allocation m).1.get (name i) = some (block,ty i) :=
    fun i => allocated_local_binding (Arm64CiliumCallerMOVAllocation.allocated m) names
      (Arm64CiliumCallerEntryScalars.declared i)
  exact ⟨⟨fun i => Classical.choose (witness i),fun i => Classical.choose_spec (witness i)⟩⟩

theorem locals_separate {m : CC.Mem} (locals : Locals m) {i j : Fin 2} (different : i ≠ j) :
    locals.block i ≠ locals.block j :=
  (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _ (locals.binding i) (locals.binding j)
    (Arm64CiliumCallerEntryScalars.names_distinct i j different)

theorem store_row {m before : CC.Mem} (locals : Locals m) (i : Fin 2)
    (writable : CC.Mem.validAccess before (chunk i) (locals.block i) 0 .Writable = true) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ finalMem,
      InternalRun ge 1 (.State procedure (row i) k (allocation m).1 le before)
        (.State procedure .Sskip k (allocation m).1 le finalMem) ∧
      CC.Mem.store (chunk i) before (locals.block i) 0 (value i) = some finalMem ∧
      CC.Mem.load (chunk i) finalMem (locals.block i) 0 = some (value i) ∧
      (∀ b,b ≠ locals.block i → ∀ c o,CC.Mem.load c finalMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧
      finalMem.nextblock = before.nextblock := by
  have valid := writable
  obtain ⟨finalMem,stored⟩ : ∃ finalMem,CC.Mem.store (chunk i) before (locals.block i) 0
      (value i) = some finalMem := by
    simp only [CC.Mem.store,valid,ite_true]
    exact ⟨_,rfl⟩
  have assigned : CC.doAssignLoc ge.genv_cenv (ty i) before (locals.block i) 0 .Full (value i) =
      some finalMem := by
    simp only [CC.doAssignLoc,modes i]
    exact stored
  have step : CC.Step2 ge (.State procedure (row i) k (allocation m).1 le before) CC.E0
      (.State procedure .Sskip k (allocation m).1 le finalMem) := by
    rw [Arm64CiliumCallerEntryScalars.row_source]
    apply CC.Step.assign
    · exact .Evar_local _ _ _ (locals.binding i)
    · exact CC.doEvalExpr_sound _ _ _ _ _ _ (constants (allocation m).1 le before i).1
    · exact (constants (allocation m).1 le before i).2.1
    · exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ assigned
  have internal : InternalState (.State procedure (row i) k (allocation m).1 le before) := by
    rw [Arm64CiliumCallerEntryScalars.row_source];trivial
  have fresh := ((Arm64CiliumCallerMOVAllocation.storage m).1 _ _ (locals.binding i)).1
  have read : CC.Mem.load (chunk i) finalMem (locals.block i) 0 = some (value i) := by
    have h := CC.Mem.load_store_same stored
    rw [(constants (allocation m).1 le before i).2.2] at h
    exact h
  exact ⟨finalMem,.step internal step (.refl _),stored,read,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩

private theorem visit {m before : CC.Mem} (locals : Locals m) (i : Fin 2)
    (writable : CC.Mem.validAccess before (chunk i) (locals.block i) 0 .Writable = true) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ afterMem,
      InternalRun ge 3 (.State procedure (declaration i).stage k (allocation m).1 le before)
        (.State procedure (declaration i).next k (allocation m).1 le afterMem) ∧
      CC.Mem.store (chunk i) before (locals.block i) 0 (value i) = some afterMem ∧
      CC.Mem.load (chunk i) afterMem (locals.block i) 0 = some (value i) ∧
      (∀ b,b ≠ locals.block i → ∀ c o,CC.Mem.load c afterMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before afterMem ∧ afterMem.access = before.access ∧
      afterMem.nextblock = before.nextblock := by
  obtain ⟨afterMem,assigned,stored,read,other,frame,rights,frontier⟩ :=
    store_row locals i writable le (.Kseq (declaration i).next k)
  have body : (declaration i).assign = row i := rfl
  have run : InternalRun ge 3
      (.State procedure (declaration i).stage k (allocation m).1 le before)
      (.State procedure (declaration i).next k (allocation m).1 le afterMem) := by
    rw [(declaration i).stage_source,body]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (assigned.trans (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))
  exact ⟨afterMem,run,stored,read,other,frame,rights,frontier⟩

/-- Signed64 SPzero and uchar is_xdp1 execute on the SAME actual heap. -/
theorem execute {m before : CC.Mem} (locals : Locals m)
    (rights : ∀ i : Fin 2,CC.Mem.validAccess before (chunk i) (locals.block i) 0 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ finalMem,
      InternalRun ge 6 (.State procedure Arm64CiliumCallerStackTags.afterStackTags k (allocation m).1 le before)
        (.State procedure after k (allocation m).1 le finalMem) ∧
      (∀ i : Fin 2,CC.Mem.load (chunk i) finalMem (locals.block i) 0 = some (value i)) ∧
      (∀ b,b ≠ locals.block 0 → b ≠ locals.block 1 → ∀ c o,
        CC.Mem.load c finalMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧
      finalMem.nextblock = before.nextblock := by
  obtain ⟨middle,spRun,spStored,spRead,spOther,spFrame,spAccess,spNext⟩ := visit locals 0 (rights 0) le k
  have nextRight := (CC.Mem.validAccess_store_eq spStored (chunk 1) (locals.block 1) 0 .Writable).trans (rights 1)
  obtain ⟨finalMem,xdpRun,xdpStored,xdpRead,xdpOther,xdpFrame,xdpAccess,xdpNext⟩ :=
    visit locals 1 nextRight le k
  have different : (0 : Fin 2) ≠ 1 := by decide
  have readSP := (xdpOther (locals.block 0) (locals_separate locals different) (chunk 0) 0).trans spRead
  refine ⟨finalMem,?_,?_,?_,spFrame.trans xdpFrame,xdpAccess.trans spAccess,xdpNext.trans spNext⟩
  · rw [Arm64CiliumCallerEntryScalars.chain] at spRun
    simpa only [Arm64CiliumCallerEntryScalars.first_source,after] using spRun.trans xdpRun
  · intro i
    by_cases zero : i=0
    · subst i;exact readSP
    · have one : i=1 := Fin.ext (by omega)
      subst i;exact xdpRead
  · intro b notSP notXDP c o
    exact (xdpOther b notXDP c o).trans (spOther b notSP c o)

/-- Follow the actual eight stack-tag stores with both scalar assignments. -/
theorem from_tags {m before : CC.Mem} (tags : Arm64CiliumCallerStackTags.StackTagLocal m) (locals : Locals m)
    (tagRights : ∀ i : Fin 8,CC.Mem.validAccess before .Mint8unsigned tags.block (i.val : Int) .Writable = true)
    (rights : ∀ i : Fin 2,CC.Mem.validAccess before (chunk i) (locals.block i) 0 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ finalMem,
      InternalRun ge 30 (.State procedure Arm64CiliumCallerVectorSource.after k (allocation m).1 le before)
        (.State procedure after k (allocation m).1 le finalMem) ∧
      (∀ i : Fin 2,CC.Mem.load (chunk i) finalMem (locals.block i) 0 = some (value i)) ∧
      (∀ i : Fin 8,CC.Mem.load .Mint8unsigned finalMem tags.block (i.val : Int) = some (.Vint (0#32))) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧
      finalMem.nextblock = before.nextblock := by
  obtain ⟨middle,tagRun,tagReads,tagBlocks,tagFrame,tagAccess,tagNext⟩ :=
    Arm64CiliumCallerMOVStackTags.execute tags tagRights le k
  have middleRights : ∀ i : Fin 2,CC.Mem.validAccess middle (chunk i) (locals.block i) 0 .Writable = true := by
    intro i
    unfold CC.Mem.validAccess
    have range : CC.Mem.rangePerm middle (locals.block i) 0 (0+CC.sizeChunk (chunk i)) .Cur .Writable =
        CC.Mem.rangePerm before (locals.block i) 0 (0+CC.sizeChunk (chunk i)) .Cur .Writable :=
      CC.Mem.rangePerm_congr (fun position => by simp only [CC.Mem.perm,tagAccess])
    rw [range]
    exact rights i
  obtain ⟨finalMem,run,reads,blocks,frame,access,frontier⟩ := execute locals middleRights le k
  have names : ∀ i : Fin 2,Arm64CiliumCallerUnit.___a64_stack_tag ≠ name i := by decide +kernel
  have separate (i : Fin 2) := (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _
    tags.binding (locals.binding i) (names i)
  exact ⟨finalMem,tagRun.trans run,reads,
    (fun i => (blocks tags.block (separate 0) (separate 1) .Mint8unsigned _).trans (tagReads i)),
    tagFrame.trans frame,access.trans tagAccess,frontier.trans tagNext⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVEntryScalars
