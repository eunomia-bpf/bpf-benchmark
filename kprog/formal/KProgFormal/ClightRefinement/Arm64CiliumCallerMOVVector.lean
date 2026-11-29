import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVLRPlaceholder
import KProgFormal.ClightRefinement.Arm64CiliumCallerVectorMemory

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVVector
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerVectorSource (Storage vectorTag vectorArrayType stage temporary rest continuation)
open Arm64CiliumCallerVectorMemory (Store)

private noncomputable def composite : CC.Composite := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerVectorSource.layout_data
    let lookup := info.type.getAppArgs[0]!
    unless lookup.isAppOfArity ``Eq 3 do throwError "original vector lookup certificate changed"
    let rhs := lookup.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "original vector composite absent"
    Lean.Elab.Tactic.closeMainGoal `current_vector_composite rhs.getAppArgs[1]!

/-- Kernel-check the actual anonymous vector layout in the current linked world. -/
theorem layout_data :
    ge.genv_cenv.get vectorTag = some composite ∧ composite.co_sizeof = 16 ∧
    (∀ i : Fin 64,CC.fieldOffset ge.genv_cenv (Arm64Producer.vectorField i) composite.co_members =
      .OK (Arm64Producer.vectorFieldOffset i,.Full)) := by decide +kernel

theorem layout : Nonempty (Arm64Producer.VectorLayout ge vectorTag) :=
  ⟨⟨composite,layout_data.1,layout_data.2.1,layout_data.2.2⟩⟩

theorem array_size : CC.sizeof ge.genv_cenv vectorArrayType = 512 := by decide +kernel

/-- Only the original Storage data record is reused; current allocation supplies its evidence. -/
theorem resources (m : CC.Mem) : Nonempty (Storage m) := by
  have names : CC.listNorepet (CC.varNames procedure.fn_vars) := by
    cases Arm64CiliumCallerMOVAllocation.entry_valid m .Vundef with
    | intro hn _ _ _ _ => exact hn
  obtain ⟨block,binding⟩ := allocated_local_binding (Arm64CiliumCallerMOVAllocation.allocated m)
    names Arm64CiliumCallerVectorSource.declared
  have owned := (Arm64CiliumCallerMOVAllocation.storage m).1 _ _ binding
  have range : CC.Mem.rangePerm (allocation m).2 block 0 512 .Cur .Freeable = true := by
    simpa only [array_size] using owned.2.2
  exact ⟨⟨block,binding,owned.1,CC.Mem.rangePerm_implies range
    (by decide : CC.permOrder .Freeable .Writable = true)⟩⟩

/-- Each actual supplied heap needs only the selected Mint64 slot right. -/
theorem store {m supplied : CC.Mem} (storage : Storage m) (i : Fin 64) (value : BitVec 64)
    (writable : CC.Mem.validAccess supplied .Mint64 storage.block (8*(i.val : Int)) .Writable = true) :
    Nonempty (Store storage supplied i value) := by
  obtain ⟨after,stored⟩ : ∃ after,CC.Mem.store .Mint64 supplied storage.block
      (8*(i.val : Int)) (.Vlong value) = some after := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  refine ⟨⟨after,stored,CC.Mem.load_store_same stored,?_,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store storage.fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩⟩
  intro j different
  have ne : j.val ≠ i.val := fun h => different (Fin.ext h)
  have separate : 8*(j.val : Int)+8 ≤ 8*(i.val : Int) ∨
      8*(i.val : Int)+8 ≤ 8*(j.val : Int) := by omega
  exact CC.Mem.load_store_other stored .Mint64 storage.block (8*(j.val : Int)) (.inr separate)

/-- Current symbol lookup and environment execute the original three call steps. -/
theorem call_ready {m before : CC.Mem} (i : Fin 64) (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 3 (.State procedure (stage i) k (allocation m).1 le before)
      (.Callstate Arm64OriginCache.inputFunction [.Vint (6#32)]
        (continuation (m := m) i le k) before) := by
  obtain ⟨block,symbol,function⟩ := Arm64CiliumCallerMOVGPR.callee_lookup
  have hidden := Arm64CiliumCallerMOVAllocation.unshadowed m Arm64Entry._native_lab_entry_input
    (by decide +kernel : Arm64Entry._native_lab_entry_input ∉ CC.varNames procedure.fn_vars)
  have run := Arm64Producer.vector_call_body ge procedure (allocation m).1 block ⟨symbol,function⟩
    vectorTag (temporary i) i (rest i) before le k hidden
  rw [Arm64CiliumCallerVectorSource.source]
  exact internalRun_of_steps run.2 run.1

/-- The mature four-step body uses current layout, actual supplied store and binding. -/
theorem writeback {m supplied : CC.Mem} (storage : Storage m) (i : Fin 64) (value : BitVec 64)
    (writable : CC.Mem.validAccess supplied .Mint64 storage.block (8*(i.val : Int)) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Store storage supplied i value,
      InternalRun ge 4 (.Returnstate (.Vlong value) (continuation (m := m) i le k) supplied)
        (.State procedure (rest i) k (allocation m).1
          (le.set (temporary i) (.Vlong value)) writes.after) := by
  obtain ⟨writes⟩ := store storage i value writable
  obtain ⟨shape⟩ := layout
  have storedv : CC.Mem.storev .Mint64 supplied
      (.Vptr storage.block (Arm64Producer.vectorPointerOffset i)) (.Vlong value) = some writes.after := by
    simpa only [CC.Mem.storev,Arm64Producer.vector_offsets] using writes.stored
  exact ⟨writes,Arm64Producer.vector_return_body_stored ge procedure (allocation m).1
    vectorTag (temporary i) i (rest i) supplied writes.after storage.block shape
    storage.binding le k value storedv⟩

/-- Actual input6 trace/value/supplied effects compose with the genuine current source path. -/
theorem input_returns {m before supplied : CC.Mem} (storage : Storage m)
    (i : Fin 64) (value : BitVec 64) (trace : CC.Trace)
    (provider : CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv
      [.Vint (6#32)] before trace (.Vlong value) supplied)
    (writable : CC.Mem.validAccess supplied .Mint64 storage.block (8*(i.val : Int)) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Store storage supplied i value,
      CC.Star (CC.Step2 ge) (.State procedure (stage i) k (allocation m).1 le before)
        trace (.State procedure (rest i) k (allocation m).1
          (le.set (temporary i) (.Vlong value)) writes.after) := by
  obtain ⟨writes,suffix⟩ := writeback storage i value writable le k
  have externalStep : CC.Star (CC.Step2 ge)
      (.Callstate Arm64OriginCache.inputFunction [.Vint (6#32)] (continuation (m := m) i le k) before)
      trace (.Returnstate (.Vlong value) (continuation (m := m) i le k) supplied) :=
    .step _ _ _ _ _ _ (.external_function _ _ _ _ _ _ _ _ _ _ provider) (.refl _)
      (by simp [CC.E0,CC.Eapp])
  refine ⟨writes,?_⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using
    star_trans (call_ready i le k).sound (star_trans externalStep suffix.sound)

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVVector
