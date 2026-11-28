import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackTagEntry
import KProgFormal.ClightRefinement.Arm64CiliumCallerEntryScalars

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedEntryScalars
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerEntryScalars
  (declaration row ty rhs chunk value inputValue after row_source Locals writable locals_separate first_source chain)

private theorem modes : ∀ i : Fin 2,CC.accessMode (ty i) = .By_value (chunk i) ∧
    CC.sizeof ge.genv_cenv (ty i) = CC.sizeChunk (chunk i) := by decide +kernel

private theorem constants (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) : ∀ i : Fin 2,
    CC.doEvalExpr ge e le m (rhs i) = some (inputValue i) ∧
    CC.Cop.semCast (inputValue i) (CC.typeof (rhs i)) (ty i) m = some (value i) ∧
    CC.Val.loadResult (chunk i) (value i) = value i := by
  simp only [Fin.forall_fin_succ,Fin.forall_fin_zero]
  repeat' apply And.intro
  all_goals first | rfl | trivial

/-- Each actual SP/is_xdp assignment derives its successful store from the
same real local allocation;all other blocks remain untouched. -/
theorem store_row {m before : CC.Mem} (locals : Locals m) (i : Fin 2)
    (access : before.access = (allocation m).2.access) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ finalMem,
      InternalRun ge 1 (.State procedure (row i) k (allocation m).1 le before)
        (.State procedure .Sskip k (allocation m).1 le finalMem) ∧
      CC.Mem.store (chunk i) before (locals.block i) 0 (value i) = some finalMem ∧
      CC.Mem.load (chunk i) finalMem (locals.block i) 0 = some (value i) ∧
      (∀ b,b ≠ locals.block i → ∀ c o,CC.Mem.load c finalMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧
      finalMem.nextblock = before.nextblock := by
  have valid := writable locals i access
  obtain ⟨finalMem,stored⟩ : ∃ finalMem,CC.Mem.store (chunk i) before (locals.block i) 0
      (value i) = some finalMem := by
    simp only [CC.Mem.store,valid,ite_true]
    exact ⟨_,rfl⟩
  have assigned : CC.doAssignLoc ge.genv_cenv (ty i) before (locals.block i) 0 .Full (value i) =
      some finalMem := by
    simp only [CC.doAssignLoc,(modes i).1]
    exact stored
  have step : CC.Step2 ge (.State procedure (row i) k (allocation m).1 le before) CC.E0
      (.State procedure .Sskip k (allocation m).1 le finalMem) := by
    rw [row_source]
    apply CC.Step.assign
    · exact .Evar_local _ _ _ (locals.binding i)
    · exact CC.doEvalExpr_sound _ _ _ _ _ _ (constants (allocation m).1 le before i).1
    · exact (constants (allocation m).1 le before i).2.1
    · exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ assigned
  have internal : InternalState (.State procedure (row i) k (allocation m).1 le before) := by
    rw [row_source];trivial
  have fresh := ((allocated_local_storage (Arm64CiliumCallerLink.allocated m)).1 _ _ (locals.binding i)).1
  have read : CC.Mem.load (chunk i) finalMem (locals.block i) 0 = some (value i) := by
    have h := CC.Mem.load_store_same stored
    rw [(constants (allocation m).1 le before i).2.2] at h
    exact h
  exact ⟨finalMem,.step internal step (.refl _),stored,read,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩


private theorem visit {m before : CC.Mem} (locals : Locals m) (i : Fin 2)
    (access : before.access = (allocation m).2.access) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ afterMem,
      InternalRun ge 3 (.State procedure (declaration i).stage k (allocation m).1 le before)
        (.State procedure (declaration i).next k (allocation m).1 le afterMem) ∧
      CC.Mem.load (chunk i) afterMem (locals.block i) 0 = some (value i) ∧
      (∀ b,b ≠ locals.block i → ∀ c o,CC.Mem.load c afterMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before afterMem ∧ afterMem.access = before.access ∧
      afterMem.nextblock = before.nextblock := by
  obtain ⟨afterMem,assigned,stored,read,other,frame,rights,frontier⟩ :=
    store_row locals i access le (.Kseq (declaration i).next k)
  have body : (declaration i).assign = row i := rfl
  have run : InternalRun ge 3
      (.State procedure (declaration i).stage k (allocation m).1 le before)
      (.State procedure (declaration i).next k (allocation m).1 le afterMem) := by
    rw [(declaration i).stage_source,body]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (assigned.trans (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))
  exact ⟨afterMem,run,read,other,frame,rights,frontier⟩

/-- Original signed64 SPzero then uchar is_xdp=1, on the same current heap. -/
theorem execute {m before : CC.Mem} (locals : Locals m)
    (access : before.access = (allocation m).2.access) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ finalMem,
      InternalRun ge 6 (.State procedure Arm64CiliumCallerStackTags.afterStackTags k (allocation m).1 le before)
        (.State procedure after k (allocation m).1 le finalMem) ∧
      (∀ i : Fin 2,CC.Mem.load (chunk i) finalMem (locals.block i) 0 = some (value i)) ∧
      (∀ b,b ≠ locals.block 0 → b ≠ locals.block 1 → ∀ c o,
        CC.Mem.load c finalMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧
      finalMem.nextblock = before.nextblock := by
  obtain ⟨middle,spRun,spRead,spOther,spFrame,spAccess,spNext⟩ := visit locals 0 access le k
  obtain ⟨finalMem,xdpRun,xdpRead,xdpOther,xdpFrame,xdpAccess,xdpNext⟩ :=
    visit locals 1 (spAccess.trans access) le k
  have different : (0 : Fin 2) ≠ 1 := by decide
  have readSP := (xdpOther (locals.block 0) (locals_separate locals different) (chunk 0) 0).trans spRead
  refine ⟨finalMem,?_,?_,?_,spFrame.trans xdpFrame,xdpAccess.trans spAccess,xdpNext.trans spNext⟩
  · rw [chain] at spRun
    simpa only [first_source,after] using spRun.trans xdpRun
  · intro i
    by_cases zero : i=0
    · subst i;exact readSP
    · have one : i=1 := Fin.ext (by omega)
      subst i;exact xdpRead
  · intro b notSP notXDP c o
    exact (xdpOther b notXDP c o).trans (spOther b notSP c o)

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedEntryScalars
