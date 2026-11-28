import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLR
import KProgFormal.ClightRefinement.Arm64CiliumCallerVectorMemory

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedVectors
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerVectorSource (vectorTag Storage stage temporary rest continuation)
open Arm64CiliumCallerVectorMemory (Store store)

/-- Reuse only original composite data, then check its binding in actual ge. -/
private noncomputable def composite : CC.Composite := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerVectorSource.layout_data
    let lookup := info.type.getAppArgs[0]!
    unless lookup.isAppOfArity ``Eq 3 do throwError "original vector lookup certificate changed"
    let rhs := lookup.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "original vector composite absent"
    Lean.Elab.Tactic.closeMainGoal `original_vector_composite_data rhs.getAppArgs[1]!

private theorem composite_lookup : ge.genv_cenv.get vectorTag = some composite := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

theorem layout_data :
    ge.genv_cenv.get vectorTag = some composite ∧ composite.co_sizeof = 16 ∧
    (∀ i : Fin 64,CC.fieldOffset ge.genv_cenv (Arm64Producer.vectorField i) composite.co_members =
      .OK (Arm64Producer.vectorFieldOffset i,.Full)) := by
  refine ⟨composite_lookup,?_,?_⟩
  · rfl
  · decide +kernel

theorem layout : Nonempty (Arm64Producer.VectorLayout ge vectorTag) :=
  ⟨⟨composite,layout_data.1,layout_data.2.1,layout_data.2.2⟩⟩
/-- Actual ge callee and actual environment reach the original provider
without an old producer allocator or an assumed successful vector read. -/
theorem call_ready {m before : CC.Mem} (i : Fin 64) (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 3 (.State procedure (stage i) k (allocation m).1 le before)
      (.Callstate Arm64OriginCache.inputFunction [.Vint (6#32)]
        (continuation (m := m) i le k) before) := by
  have absent : Arm64Entry._native_lab_entry_input ∉ CC.varNames procedure.fn_vars := by decide +kernel
  have unshadowed : (allocation m).1.get Arm64Entry._native_lab_entry_input = none := by
    simpa only [CC.emptyEnv,CC.PTree.gempty] using
      CC.allocVariables_env_other (Arm64CiliumCallerLink.allocated m) absent
  obtain ⟨block,symbol,function⟩ := Arm64CiliumCallerLinkedGPR.callee_lookup
  have run := Arm64Producer.vector_call_body ge procedure (allocation m).1 block ⟨symbol,function⟩
    vectorTag (temporary i) i (rest i) before le k unshadowed
  rw [Arm64CiliumCallerVectorSource.source]
  exact internalRun_of_steps run.2 run.1

/-- SAME mature four-step return/store body,actual anonymous layout and
actual caller binding;no old producer VectorLocal/allocator is reconstructed. -/
theorem writeback {m supplied : CC.Mem} (storage : Storage m) (i : Fin 64) (value : BitVec 64)
    (access : supplied.access = (allocation m).2.access) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Store storage supplied i value,
      InternalRun ge 4 (.Returnstate (.Vlong value) (continuation (m := m) i le k) supplied)
        (.State procedure (rest i) k (allocation m).1
          (le.set (temporary i) (.Vlong value)) writes.after) := by
  obtain ⟨writes⟩ := store storage i value access
  obtain ⟨shape⟩ := layout
  have storedv : CC.Mem.storev .Mint64 supplied
      (.Vptr storage.block (Arm64Producer.vectorPointerOffset i)) (.Vlong value) = some writes.after := by
    simpa only [CC.Mem.storev,Arm64Producer.vector_offsets] using writes.stored
  have run := Arm64Producer.vector_return_body_stored ge procedure (allocation m).1
    vectorTag (temporary i) i (rest i) supplied writes.after storage.block shape
    storage.binding le k value storedv
  exact ⟨writes,run⟩

/-- One actual call/explicit external outcome/SAME genuine vector store;
the provider's real trace and supplied heap are carried without substitution. -/
theorem input_returns {m before supplied : CC.Mem} (storage : Storage m)
    (i : Fin 64) (value : BitVec 64) (trace : CC.Trace)
    (provider : CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv
      [.Vint (6#32)] before trace (.Vlong value) supplied)
    (access : supplied.access = (allocation m).2.access) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Store storage supplied i value,
      CC.Star (CC.Step2 ge) (.State procedure (stage i) k (allocation m).1 le before)
        trace (.State procedure (rest i) k (allocation m).1
          (le.set (temporary i) (.Vlong value)) writes.after) := by
  obtain ⟨writes,suffix⟩ := writeback storage i value access le k
  have externalStep : CC.Star (CC.Step2 ge)
      (.Callstate Arm64OriginCache.inputFunction [.Vint (6#32)] (continuation (m := m) i le k) before)
      trace (.Returnstate (.Vlong value) (continuation (m := m) i le k) supplied) :=
    .step _ _ _ _ _ _ (.external_function _ _ _ _ _ _ _ _ _ _ provider) (.refl _)
      (by simp [CC.E0,CC.Eapp])
  refine ⟨writes,?_⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using
    star_trans (call_ready i le k).sound (star_trans externalStep suffix.sound)

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedVectors
