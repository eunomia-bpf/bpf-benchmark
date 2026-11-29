import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMOVProgram

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVAllocation
open Arm64CiliumCallerLink (procedure allocation initialTemps)
open Arm64CiliumCallerLinkedMOVProgram (ge)

/-- Check every original caller local against the CURRENT three-unit layouts.
This says nothing about global symbol blocks or external-call interpretations. -/
theorem local_layouts : ∀ row ∈ procedure.fn_vars,
    CC.sizeof ge.genv_cenv row.2 = CC.sizeof Arm64CiliumCallerLink.ge.genv_cenv row.2 ∧
    CC.alignof ge.genv_cenv row.2 = CC.alignof Arm64CiliumCallerLink.ge.genv_cenv row.2 := by
  decide +kernel

private theorem allocate_sizes (first second : CC.CompositeEnv) (vars : List (CC.Ident × CC.Ty))
    (sizes : ∀ row ∈ vars,CC.sizeof first row.2 = CC.sizeof second row.2)
    (env : CC.Env) (memory : CC.Mem) :
    CC.doAllocVariables first env memory vars = CC.doAllocVariables second env memory vars := by
  induction vars generalizing env memory with
  | nil => rfl
  | cons head rest ih =>
      simp only [CC.doAllocVariables]
      rw [sizes head List.mem_cons_self]
      apply ih
      intro row member
      exact sizes row (List.mem_cons_of_mem _ member)

/-- Only the allocator is related through checked sizes. The full global
environment, old two-unit executions and providers are not transported. -/
theorem current_allocation (m : CC.Mem) :
    CC.doAllocVariables ge.genv_cenv CC.emptyEnv m procedure.fn_vars = allocation m :=
  allocate_sizes _ _ _ (fun row member => (local_layouts row member).1) _ _

theorem allocated (m : CC.Mem) :
    CC.AllocVariables ge.genv_cenv CC.emptyEnv m procedure.fn_vars (allocation m).1 (allocation m).2 := by
  apply CC.doAllocVariables_sound
  rw [current_allocation]

/-- Reuse only syntactic distinctness and parameter binding from the original
caller; its actual allocation relation is now proved in the current world. -/
theorem entry_valid (m : CC.Mem) (context : CC.Val) :
    CC.FunctionEntry2 ge procedure [context] m
      (allocation m).1 (initialTemps context) (allocation m).2 := by
  cases Arm64CiliumCallerLink.entry_valid m context with
  | intro vars params disjoint _ bind =>
      exact .intro vars params disjoint (allocated m) bind

/-- Actual Clight entry transition for any incoming context value and
continuation; no external outcome or later source state is assumed. -/
theorem entry_step (m : CC.Mem) (context : CC.Val) (k : CC.Cont) :
    CC.Step2 ge (.Callstate (.Internal procedure) [context] k m) CC.E0
      (.State procedure procedure.fn_body k (allocation m).1 (initialTemps context) (allocation m).2) :=
  .internal_function _ _ _ _ _ _ _ (entry_valid m context)

/-- Current allocation derives distinct fresh blocks and declared Freeable
ranges for all bound locals, without prescribing their initial bytes. -/
theorem storage (m : CC.Mem) :
    (∀ id value,(allocation m).1.get id = some value →
      m.nextblock.toNat ≤ value.1.toNat ∧ value.1.toNat < (allocation m).2.nextblock.toNat ∧
      CC.Mem.rangePerm (allocation m).2 value.1 0 (CC.sizeof ge.genv_cenv value.2) .Cur .Freeable = true) ∧
    (∀ i j v w,(allocation m).1.get i = some v → (allocation m).1.get j = some w → i ≠ j → v.1 ≠ w.1) :=
  allocated_local_storage (allocated m)

/-- Every old byte and Cur/Max permission remains exact through entry. -/
theorem caller_frame (m : CC.Mem) :
    m.nextblock.toNat ≤ (allocation m).2.nextblock.toNat ∧ FrameBelow m.nextblock m (allocation m).2 :=
  FrameBelow.allocVariables (allocated m) m.nextblock (Nat.le_refl _)

/-- Global callees remain unshadowed because of the real local allocation,
independently of their current linked symbol block or provider semantics. -/
theorem unshadowed (m : CC.Mem) (id : CC.Ident) (outside : id ∉ CC.varNames procedure.fn_vars) :
    (allocation m).1.get id = none := by
  simpa only [CC.emptyEnv,CC.PTree.gempty] using CC.allocVariables_env_other (allocated m) outside

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVAllocation
