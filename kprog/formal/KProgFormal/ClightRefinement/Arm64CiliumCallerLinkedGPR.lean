import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedDefaults
import KProgFormal.ClightRefinement.Arm64CiliumCallerGPRFrames
import KProgFormal.ClightRefinement.Arm64CiliumCallerReturnProvider

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedGPR
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerGPRSource (declaration stage continuation inputIndex)
open Arm64CiliumCallerGPRMemory (Stores stores)
open Arm64CiliumCallerGPRFrames
  (localRead LocalFrame value Initialized prefix_frame stored_prefix stored_frame)

/-- Check the mature GPR layout predicate against the actual linked program. -/
theorem layout : Arm64Producer.GprLayout ge := by
  unfold Arm64Producer.GprLayout
  decide +kernel

/-- Resolve the same input function in the actual linked world. -/
theorem callee_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv Arm64Entry._native_lab_entry_input = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some Arm64OriginCache.inputFunction := by
  exact Arm64CiliumCallerReturnProvider.callee_lookup

private theorem unshadowed (m : CC.Mem) :
    (allocation m).1.get Arm64Entry._native_lab_entry_input = none := by
  have absent : Arm64Entry._native_lab_entry_input ∉ CC.varNames procedure.fn_vars := by decide +kernel
  simpa only [CC.emptyEnv,CC.PTree.gempty] using
    CC.allocVariables_env_other (Arm64CiliumCallerLink.allocated m) absent

def inputIndex (i : Fin 30) : Fin 31 := ⟨i.val,by have := i.isLt;omega⟩
noncomputable def continuation {m : CC.Mem} (i : Fin 31) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  let d := declaration i
  .Kcall (some d.inputTemp) procedure (allocation m).1 le
    (.Kseq d.setValue (.Kseq d.storeValue (.Kseq (.Ssequence d.storeTag d.rest) k)))

/-- SAME actual caller environment,original source and actual global callee.
The existing generic Clight lemma supplies5internal steps;no old producer
allocator,successful callback or returned input word is assumed. -/
theorem call_ready {m before : CC.Mem} (i : Fin 30) (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 5
      (.State procedure (stage (inputIndex i)) k (allocation m).1 le before)
      (.Callstate Arm64OriginCache.inputFunction [.Vint (6#32)]
        (continuation (m := m) (inputIndex i) le k) before) := by
  obtain ⟨block,symbol,function⟩ := callee_lookup
  have different : CC.Integers.Int.eq (declaration (inputIndex i)).index (30#32) = false := by
    rw [Arm64CiliumCallerGPRSource.branches]
    exact beq_eq_false_iff_ne.mpr (Nat.ne_of_lt i.isLt)
  rw [Arm64CiliumCallerGPRSource.source]
  have run := Arm64Producer.declaration_call_body ge procedure (allocation m).1
    block ⟨symbol,function⟩ (declaration (inputIndex i)) before le k (unshadowed m) different
  exact internalRun_of_steps run.2 run.1

theorem writeback {m supplied : CC.Mem} (i : Fin 31) (value : BitVec 64)
    (access : supplied.access = (allocation m).2.access) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Stores m supplied i value,
      InternalRun ge 9 (.Returnstate (.Vlong value) (continuation (m := m) i le k) supplied)
        (.State procedure (declaration i).rest k (allocation m).1
          ((declaration i).temps le value) writes.after) := by
  obtain ⟨writes⟩ := stores i value access
  have run := Arm64Producer.declaration_return_body_stored ge procedure (allocation m).1 layout
    (declaration i) supplied writes.middle writes.after le k value writes.wordBlock writes.tagBlock
    writes.storedWord writes.storedTag writes.wordBinding writes.tagBinding
  exact ⟨writes,internalRun_of_steps run.2 run.1⟩

theorem memory_literal_zero {m before : CC.Mem} (access : before.access = (allocation m).2.access)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Stores m before 30 (0#64),
      InternalRun ge 10 (.State procedure (stage 30) k (allocation m).1 le before)
        (.State procedure Arm64CiliumCallerGPRSource.after k (allocation m).1
          (le.set (declaration 30).resultTemp (.Vlong (0#64))) writes.after) := by
  obtain ⟨writes⟩ := stores (m := m) (supplied := before) 30 (0#64) access
  have same : CC.Integers.Int.eq (declaration 30).index (30#32) = true := by
    rw [Arm64CiliumCallerGPRSource.branches]
    rfl
  have run := Arm64Producer.declaration_zero_body_stored ge procedure (allocation m).1 layout
    (declaration 30) before writes.middle writes.after le k same writes.wordBlock writes.tagBlock
    writes.storedWord writes.storedTag writes.wordBinding writes.tagBinding
  refine ⟨writes,?_⟩
  rw [Arm64CiliumCallerGPRSource.source]
  exact internalRun_of_steps run.2 run.1

theorem memory_input_returns {m before supplied : CC.Mem} (i : Fin 30) (value : BitVec 64) (trace : CC.Trace)
    (provider : CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv
      [.Vint (6#32)] before trace (.Vlong value) supplied)
    (access : supplied.access = (allocation m).2.access) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Stores m supplied (inputIndex i) value,
      CC.Star (CC.Step2 ge)
        (.State procedure (stage (inputIndex i)) k (allocation m).1 le before)
        trace (.State procedure (declaration (inputIndex i)).rest k (allocation m).1
          ((declaration (inputIndex i)).temps le value) writes.after) := by
  obtain ⟨writes,suffix⟩ := writeback (inputIndex i) value access le k
  have externalStep : CC.Star (CC.Step2 ge)
      (.Callstate Arm64OriginCache.inputFunction [.Vint (6#32)]
        (continuation (m := m) (inputIndex i) le k) before)
      trace (.Returnstate (.Vlong value) (continuation (m := m) (inputIndex i) le k) supplied) :=
    .step _ _ _ _ _ _ (.external_function _ _ _ _ _ _ _ _ _ _ provider) (.refl _)
      (by simp [CC.E0,CC.Eapp])
  refine ⟨writes,?_⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using
    star_trans (call_ready i le k).sound (star_trans externalStep suffix.sound)

theorem input_returns {m before supplied : CC.Mem} (i : Fin 30) (inputs : Fin 30 → BitVec 64)
    (trace : CC.Trace)
    (provider : CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv
      [.Vint (6#32)] before trace (.Vlong (value inputs (inputIndex i))) supplied)
    (access : supplied.access = (allocation m).2.access)
    (effects : LocalFrame m before supplied)
    (callerEffects : FrameBelow m.nextblock before supplied)
    (old : Initialized m before inputs i.val) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Arm64CiliumCallerGPRMemory.Stores m supplied (inputIndex i) (value inputs (inputIndex i)),
      CC.Star (CC.Step2 ge)
        (.State procedure (stage (inputIndex i)) k (allocation m).1 le before)
        trace (.State procedure (declaration (inputIndex i)).rest k (allocation m).1
          ((declaration (inputIndex i)).temps le (value inputs (inputIndex i))) writes.after) ∧
      Initialized m writes.after inputs (i.val+1) ∧
      FrameBelow m.nextblock before writes.after ∧
      (∀ id,id ≠ (declaration (inputIndex i)).word → id ≠ (declaration (inputIndex i)).tag →
        ∀ chunk offset,localRead m writes.after id chunk offset = localRead m before id chunk offset) := by
  obtain ⟨writes,run⟩ := memory_input_returns i
    (value inputs (inputIndex i)) trace provider access le k
  refine ⟨writes,run,stored_prefix (inputs := inputs) writes (prefix_frame effects old),
    callerEffects.trans writes.frame,?_⟩
  intro id notWord notTag chunk offset
  exact (stored_frame writes id notWord notTag chunk offset).trans (effects id chunk offset)

/-- The actual final literal-zero stage needs no outcome/fairness/purity
premise. SAME writes close prefix30 to31 at the original table initializer. -/
theorem literal_zero {m before : CC.Mem} (inputs : Fin 30 → BitVec 64)
    (access : before.access = (allocation m).2.access)
    (old : Initialized m before inputs 30) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Arm64CiliumCallerGPRMemory.Stores m before 30 (0#64),
      InternalRun ge 10 (.State procedure (stage 30) k (allocation m).1 le before)
        (.State procedure Arm64CiliumCallerGPRSource.after k (allocation m).1
          (le.set (declaration 30).resultTemp (.Vlong (0#64))) writes.after) ∧
      Initialized m writes.after inputs 31 := by
  obtain ⟨writes,run⟩ := memory_literal_zero access le k
  exact ⟨writes,run,stored_prefix (inputs := inputs) writes old⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedGPR
