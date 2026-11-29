import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVVector
import KProgFormal.ClightRefinement.Arm64CiliumCallerVectorSequence

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVVectorSequence
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerVectorSource (Storage stage rest temporary continuation vectorTag)
open Arm64CiliumCallerVectorMemory (Store)
open Arm64CiliumCallerVectorSequence (Initialized atSource next_source nextTemps finalTemps)

/-- Finite actual input6/store data. No source run or provider availability is a field. -/
inductive Visit (m : CC.Mem) (storage : Storage m) (inputs : Fin 64 → BitVec 64) :
    Nat → CC.Mem → CC.Trace → CC.Mem → Type where
  | input (i : Fin 64) (before supplied : CC.Mem) (trace : CC.Trace)
      (provider : CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv [.Vint (6#32)]
        before trace (.Vlong (inputs i)) supplied) (writes : Store storage supplied i (inputs i)) :
      Visit m storage inputs i.val before trace writes.after

/-- Local rights derive the same actual store data, retaining the supplied heap. -/
theorem input_visit {m before supplied : CC.Mem} (storage : Storage m)
    (inputs : Fin 64 → BitVec 64) (i : Fin 64) (trace : CC.Trace)
    (provider : CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv [.Vint (6#32)]
      before trace (.Vlong (inputs i)) supplied)
    (writable : CC.Mem.validAccess supplied .Mint64 storage.block (8*(i.val : Int)) .Writable = true) :
    ∃ writes : Store storage supplied i (inputs i),
      Nonempty (Visit m storage inputs i.val before trace writes.after) := by
  obtain ⟨writes⟩ := Arm64CiliumCallerMOVVector.store storage i (inputs i) writable
  exact ⟨writes,⟨.input i before supplied trace provider writes⟩⟩

/-- Derive each source path from current lookup/layout and the actual outcome/store. -/
theorem visit_run {m : CC.Mem} {storage : Storage m} {inputs : Fin 64 → BitVec 64} {n : Nat}
    {before after : CC.Mem} {trace : CC.Trace} (visit : Visit m storage inputs n before trace after)
    (le : CC.TempEnv) (k : CC.Cont) :
    CC.Star (CC.Step2 ge) (.State procedure (atSource n) k (allocation m).1 le before) trace
      (.State procedure (atSource (n+1)) k (allocation m).1 (nextTemps inputs n le) after) := by
  cases visit with
  | input i before supplied trace provider writes =>
    obtain ⟨shape⟩ := Arm64CiliumCallerMOVVector.layout
    have storedv : CC.Mem.storev .Mint64 supplied
        (.Vptr storage.block (Arm64Producer.vectorPointerOffset i)) (.Vlong (inputs i)) = some writes.after := by
      simpa only [CC.Mem.storev,Arm64Producer.vector_offsets] using writes.stored
    have suffix := Arm64Producer.vector_return_body_stored ge procedure (allocation m).1
      vectorTag (temporary i) i (rest i) supplied writes.after storage.block shape
      storage.binding le k (inputs i) storedv
    have externalStep : CC.Star (CC.Step2 ge)
        (.Callstate Arm64OriginCache.inputFunction [.Vint (6#32)] (continuation (m := m) i le k) before)
        trace (.Returnstate (.Vlong (inputs i)) (continuation (m := m) i le k) supplied) :=
      .step _ _ _ _ _ _ (.external_function _ _ _ _ _ _ _ _ _ _ provider) (.refl _)
        (by simp [CC.E0,CC.Eapp])
    have real := star_trans (Arm64CiliumCallerMOVVector.call_ready (m := m) (before := before) i le k).sound
      (star_trans externalStep suffix.sound)
    have start : atSource i.val = stage i :=
      (show atSource i.val = stage ⟨i.val,i.isLt⟩ from dite_eq_left i.isLt).trans (congrArg stage (Fin.ext rfl))
    have temps : nextTemps inputs i.val le = le.set (temporary i) (.Vlong (inputs i)) :=
      (show nextTemps inputs i.val le = le.set (temporary ⟨i.val,i.isLt⟩)
        (.Vlong (inputs ⟨i.val,i.isLt⟩)) from dite_eq_left i.isLt).trans
        (congrArg (fun j : Fin 64 => le.set (temporary j) (.Vlong (inputs j))) (Fin.ext rfl))
    rw [start,← next_source i,temps]
    simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using real

inductive Chain (m : CC.Mem) (storage : Storage m) (inputs : Fin 64 → BitVec 64) :
    Nat → Nat → CC.Mem → CC.Trace → CC.Mem → Type where
  | nil (n : Nat) (heap : CC.Mem) : Chain m storage inputs n 0 heap CC.E0 heap
  | cons {n count : Nat} {before middle after : CC.Mem} {t u : CC.Trace}
      (visit : Visit m storage inputs n before t middle) (rest : Chain m storage inputs (n+1) count middle u after) :
      Chain m storage inputs n (count+1) before (CC.Eapp t u) after

/-- Exact consecutive source indices, heaps, traces and temporary updates. -/
theorem chain_run {m : CC.Mem} {storage : Storage m} {inputs : Fin 64 → BitVec 64} {n count : Nat}
    {before after : CC.Mem} {trace : CC.Trace} (chain : Chain m storage inputs n count before trace after) :
    ∀ (le : CC.TempEnv) (k : CC.Cont),
    CC.Star (CC.Step2 ge) (.State procedure (atSource n) k (allocation m).1 le before) trace
      (.State procedure (atSource (n+count)) k (allocation m).1 (finalTemps inputs n count le) after) := by
  induction chain with
  | nil n heap => intro le k;exact .refl _
  | @cons n count before middle after t u visit rest ih =>
    intro le k
    have full := star_trans (visit_run visit le k) (ih (nextTemps inputs n le) k)
    simpa only [finalTemps,Nat.add_assoc,Nat.add_comm 1 count] using full

def Visit.Observed {m : CC.Mem} {storage : Storage m} {inputs : Fin 64 → BitVec 64} {n : Nat}
    {before after : CC.Mem} {trace : CC.Trace} : Visit m storage inputs n before trace after → Prop
  | .input i _ supplied _ _ _ => Initialized storage supplied inputs i.val

def Chain.Observed {m : CC.Mem} {storage : Storage m} {inputs : Fin 64 → BitVec 64} {n count : Nat}
    {before after : CC.Mem} {trace : CC.Trace} : Chain m storage inputs n count before trace after → Prop
  | .nil _ _ => True
  | .cons visit rest => visit.Observed ∧ rest.Observed

private theorem visit_initialized {m : CC.Mem} {storage : Storage m} {inputs : Fin 64 → BitVec 64} {n : Nat}
    {before after : CC.Mem} {trace : CC.Trace} (visit : Visit m storage inputs n before trace after)
    (observed : visit.Observed) : Initialized storage after inputs (n+1) := by
  cases visit with
  | input i before supplied trace provider writes =>
    exact Arm64CiliumCallerVectorSequence.stored_prefix writes observed

/-- Initialization uses ACTUAL supplied observations, not a provider frame or endpoint oracle. -/
theorem chain_initialized {m : CC.Mem} {storage : Storage m} {inputs : Fin 64 → BitVec 64} {n count : Nat}
    {before after : CC.Mem} {trace : CC.Trace} (chain : Chain m storage inputs n count before trace after) :
    Initialized storage before inputs n → chain.Observed → Initialized storage after inputs (n+count) := by
  induction chain with
  | nil n heap => intro old _;exact old
  | @cons n count before middle after t u visit rest ih =>
    intro old observed
    have result := ih (visit_initialized visit observed.1) observed.2
    simpa only [Nat.add_assoc,Nat.add_comm 1 count] using result

private theorem first_source : atSource 0 = Arm64CiliumCallerFlags.vectorStart :=
  (show atSource 0 = stage (0 : Fin 64) from
    (show atSource 0 = stage ⟨0,by decide⟩ from dite_eq_left (by decide : 0 < 64)).trans
      (congrArg stage (by decide +kernel : (⟨0,by decide⟩ : Fin 64) = 0))).trans Arm64CiliumCallerVectorSource.first_source
private theorem last_source : atSource 64 = Arm64CiliumCallerVectorSource.after := dite_eq_right (by decide : ¬64 < 64)

/-- All64 original callbacks/stores reach the original untouched successor. -/
theorem whole {m : CC.Mem} {storage : Storage m} {inputs : Fin 64 → BitVec 64}
    {before after : CC.Mem} {trace : CC.Trace} (chain : Chain m storage inputs 0 64 before trace after)
    (le : CC.TempEnv) (k : CC.Cont) :
    CC.Star (CC.Step2 ge) (.State procedure Arm64CiliumCallerFlags.vectorStart k (allocation m).1 le before) trace
      (.State procedure Arm64CiliumCallerVectorSource.after k (allocation m).1 (finalTemps inputs 0 64 le) after) := by
  have run := chain_run chain le k
  rw [first_source,last_source] at run
  exact run

/-- Bind the complete64-chain to the SAME actual four-flag/LR output heap and temporaries. -/
theorem from_lr {m before beforeLR : CC.Mem} {flagInputs : Fin 4 → BitVec 64} {traceFlags : CC.Trace}
    (flags : Arm64CiliumCallerMOVFlags.Chain m flagInputs 0 4 before traceFlags beforeLR)
    (lr : Arm64CiliumCallerLink.LRLocal m)
    (writable : CC.Mem.validAccess beforeLR .Mint64 lr.block 0 .Writable = true)
    (storage : Storage m) (inputs : Fin 64 → BitVec 64) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ beforeVectors,
      CC.Star (CC.Step2 ge) (.State procedure Arm64CiliumCallerInitializers.afterTables k (allocation m).1 le before) traceFlags
        (.State procedure Arm64CiliumCallerFlags.vectorStart k (allocation m).1
          (Arm64CiliumCallerFlagSequence.finalTemps flagInputs 0 4 le) beforeVectors) ∧
      ∀ (after : CC.Mem) (traceVectors : CC.Trace)
        (vectors : Chain m storage inputs 0 64 beforeVectors traceVectors after),
      CC.Star (CC.Step2 ge) (.State procedure Arm64CiliumCallerInitializers.afterTables k (allocation m).1 le before)
        (CC.Eapp traceFlags traceVectors)
        (.State procedure Arm64CiliumCallerVectorSource.after k (allocation m).1
          (finalTemps inputs 0 64 (Arm64CiliumCallerFlagSequence.finalTemps flagInputs 0 4 le)) after) ∧
      (vectors.Observed → Initialized storage after inputs 64) := by
  obtain ⟨beforeVectors,run,read,blocks,frame,access,frontier⟩ :=
    Arm64CiliumCallerMOVLRPlaceholder.from_flags flags lr writable le k
  refine ⟨beforeVectors,run,?_⟩
  intro after traceVectors vectors
  refine ⟨star_trans run (whole vectors _ k),?_⟩
  intro observed
  have empty : Initialized storage beforeVectors inputs 0 := by intro i below;omega
  exact chain_initialized vectors empty observed

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVVectorSequence
