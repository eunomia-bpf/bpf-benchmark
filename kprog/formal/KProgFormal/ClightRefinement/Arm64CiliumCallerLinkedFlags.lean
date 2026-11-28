import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedTableEntry
import KProgFormal.ClightRefinement.Arm64CiliumCallerFlags

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedFlags
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerFlags (declaration stage continuation Store store)

private theorem unshadowed (m : CC.Mem) :
    (allocation m).1.get Arm64Entry._native_lab_entry_input = none := by
  have absent : Arm64Entry._native_lab_entry_input ∉ CC.varNames procedure.fn_vars := by decide +kernel
  simpa only [CC.emptyEnv,CC.PTree.gempty] using
    CC.allocVariables_env_other (Arm64CiliumCallerLink.allocated m) absent

/-- Three original internal steps reach the actual global input callee. -/
theorem call_ready {m before : CC.Mem} (i : Fin 4) (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 3 (.State procedure (stage i) k (allocation m).1 le before)
      (.Callstate Arm64OriginCache.inputFunction [.Vint (6#32)]
        (continuation (m := m) i le k) before) := by
  obtain ⟨block,symbol,function⟩ := Arm64CiliumCallerLinkedGPR.callee_lookup
  have run := Arm64Producer.flag_call_body ge procedure (allocation m).1 block ⟨symbol,function⟩
    (declaration i) before le k (unshadowed m)
  rw [Arm64CiliumCallerFlags.source]
  exact internalRun_of_steps run.2 run.1

/-- The mature four-step return/store body runs with the actual caller env. -/
theorem writeback {m supplied : CC.Mem} (i : Fin 4) (value : BitVec 64)
    (access : supplied.access = (allocation m).2.access) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Store m supplied i value,
      InternalRun ge 4 (.Returnstate (.Vlong value) (continuation (m := m) i le k) supplied)
        (.State procedure (declaration i).rest k (allocation m).1
          (le.set (declaration i).inputTemp (.Vlong value)) writes.after) := by
  obtain ⟨writes⟩ := store i value access
  have run := Arm64Producer.flag_return_body ge procedure (allocation m).1 (declaration i)
    supplied writes.after le k value writes.block writes.binding writes.stored
  exact ⟨writes,internalRun_of_steps run.2 run.1⟩

/-- A SAME actual call,explicit external outcome and actual byte store;
the full trace and supplied heap are retained rather than replaced. -/
theorem input_returns {m before supplied : CC.Mem} (i : Fin 4) (value : BitVec 64) (trace : CC.Trace)
    (provider : CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv
      [.Vint (6#32)] before trace (.Vlong value) supplied)
    (access : supplied.access = (allocation m).2.access) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Store m supplied i value,
      CC.Star (CC.Step2 ge) (.State procedure (stage i) k (allocation m).1 le before)
        trace (.State procedure (declaration i).rest k (allocation m).1
          (le.set (declaration i).inputTemp (.Vlong value)) writes.after) := by
  obtain ⟨writes,suffix⟩ := writeback i value access le k
  have externalStep : CC.Star (CC.Step2 ge)
      (.Callstate Arm64OriginCache.inputFunction [.Vint (6#32)] (continuation (m := m) i le k) before)
      trace (.Returnstate (.Vlong value) (continuation (m := m) i le k) supplied) :=
    .step _ _ _ _ _ _ (.external_function _ _ _ _ _ _ _ _ _ _ provider) (.refl _)
      (by simp [CC.E0,CC.Eapp])
  refine ⟨writes,?_⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using
    star_trans (call_ready i le k).sound (star_trans externalStep suffix.sound)

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedFlags
