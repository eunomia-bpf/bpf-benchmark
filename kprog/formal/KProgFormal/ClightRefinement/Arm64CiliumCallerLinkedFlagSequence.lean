import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedFlags
import KProgFormal.ClightRefinement.Arm64CiliumCallerFlagSequence

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedFlagSequence
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerFlags (declaration stage)
open Arm64CiliumCallerGPRFrames (localRead LocalFrame)
open Arm64CiliumCallerFlagSequence
  (Initialized Outside stored_frame stored_prefix atSource nextTemps finalTemps next_source)

/-- Actual outcomes at reached initialized prefixes;effect frames stay explicit. -/
structure Outcomes (m : CC.Mem) (inputs : Fin 4 → BitVec 64) : Prop where
  provide : ∀ (i : Fin 4) (before : CC.Mem),
    Initialized m before inputs i.val → before.access = (allocation m).2.access →
    ∃ trace supplied,
      CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv [.Vint (6#32)]
        before trace (.Vlong (inputs i)) supplied ∧
      supplied.access = before.access ∧ supplied.nextblock = before.nextblock ∧
      LocalFrame m before supplied ∧ FrameBelow m.nextblock before supplied

theorem visit {m before : CC.Mem} (inputs : Fin 4 → BitVec 64)
    (outcomes : Outcomes m inputs) (i : Fin 4)
    (access : before.access = (allocation m).2.access)
    (old : Initialized m before inputs i.val) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ trace after,
      CC.Star (CC.Step2 ge) (.State procedure (atSource i.val) k (allocation m).1 le before)
        trace (.State procedure (atSource (i.val+1)) k (allocation m).1
          (nextTemps inputs i.val le) after) ∧
      Initialized m after inputs (i.val+1) ∧
      after.access = before.access ∧ after.nextblock = before.nextblock ∧
      FrameBelow m.nextblock before after ∧
      (∀ id,Outside id → ∀ chunk offset,
        localRead m after id chunk offset = localRead m before id chunk offset) := by
  obtain ⟨trace,supplied,provider,providerAccess,providerNext,effects,callerEffects⟩ :=
    outcomes.provide i before old access
  obtain ⟨writes,run⟩ := Arm64CiliumCallerLinkedFlags.input_returns i (inputs i) trace provider
    (providerAccess.trans access) le k
  have initialized : Initialized m supplied inputs i.val := fun j below =>
    (effects _ _ _).trans (old j below)
  have start : atSource i.val = stage i := by simp only [atSource,dite_eq_left i.isLt]
  have temps : nextTemps inputs i.val le = le.set (declaration i).inputTemp (.Vlong (inputs i)) := by
    simp only [nextTemps,dite_eq_left i.isLt]
  refine ⟨trace,writes.after,?_,stored_prefix writes initialized,writes.access.trans providerAccess,
    writes.frontier.trans providerNext,callerEffects.trans writes.frame,?_⟩
  · rw [start,← next_source i,temps]
    exact run
  · intro id outside chunk offset
    exact (stored_frame writes id (outside i) chunk offset).trans (effects id chunk offset)
/-- Compose actual consecutive visits while retaining their reached heap,
trace and TempEnv;the initializedPrefix invariant feeds each actual next callback. -/
theorem run_from {m before : CC.Mem} (inputs : Fin 4 → BitVec 64)
    (outcomes : Outcomes m inputs) (count n : Nat) (bound : n+count ≤ 4)
    (access : before.access = (allocation m).2.access)
    (old : Initialized m before inputs n) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ trace after,
      CC.Star (CC.Step2 ge) (.State procedure (atSource n) k (allocation m).1 le before)
        trace (.State procedure (atSource (n+count)) k (allocation m).1
          (finalTemps inputs n count le) after) ∧
      Initialized m after inputs (n+count) ∧
      after.access = before.access ∧ after.nextblock = before.nextblock ∧
      FrameBelow m.nextblock before after ∧
      (∀ id,Outside id → ∀ chunk offset,
        localRead m after id chunk offset = localRead m before id chunk offset) := by
  induction count generalizing n before le with
  | zero =>
    exact ⟨CC.E0,before,.refl _,old,rfl,rfl,FrameBelow.refl _ _,fun _ _ _ _ => rfl⟩
  | succ count ih =>
    have below : n < 4 := by omega
    let i : Fin 4 := ⟨n,below⟩
    obtain ⟨first,middle,firstRun,initializedPrefix,middleAccess,middleNext,firstFrame,firstLocals⟩ :=
      visit inputs outcomes i access old le k
    obtain ⟨second,after,secondRun,initialized,afterAccess,afterNext,secondFrame,secondLocals⟩ :=
      ih (n := n+1) (before := middle) (le := nextTemps inputs n le)
        (bound := by omega) (access := middleAccess.trans access) (old := initializedPrefix)
    have total : (n+1)+count = n+(count+1) := by omega
    refine ⟨CC.Eapp first second,after,?_,?_,afterAccess.trans middleAccess,
      afterNext.trans middleNext,firstFrame.trans secondFrame,?_⟩
    · simpa only [finalTemps,total] using star_trans firstRun secondRun
    · simpa only [total] using initialized
    · intro id outside chunk offset
      exact (secondLocals id outside chunk offset).trans (firstLocals id outside chunk offset)

/-- All four actual NZCV sites execute once,through their reached heaps,
exact external traces and TempEnv updates,to the real LR-zero statement. -/
theorem execute {m before : CC.Mem} (inputs : Fin 4 → BitVec 64)
    (outcomes : Outcomes m inputs) (access : before.access = (allocation m).2.access)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ trace after,
      CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerInitializers.afterTables k (allocation m).1 le before)
        trace (.State procedure Arm64CiliumCallerFlags.after k (allocation m).1
          (finalTemps inputs 0 4 le) after) ∧
      Initialized m after inputs 4 ∧
      after.access = before.access ∧ after.nextblock = before.nextblock ∧
      FrameBelow m.nextblock before after ∧
      (∀ id,Outside id → ∀ chunk offset,
        localRead m after id chunk offset = localRead m before id chunk offset) := by
  have empty : Initialized m before inputs 0 := by intro i below;omega
  have first : atSource 0 = Arm64CiliumCallerInitializers.afterTables := Arm64CiliumCallerFlags.first_source
  have last : atSource 4 = Arm64CiliumCallerFlags.after := rfl
  simpa only [Nat.zero_add,first,last] using run_from inputs outcomes 4 0 (by omega) access empty le k

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedFlagSequence
