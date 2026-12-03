import KProgFormal.ClightRefinement.X86CallFrameStages

noncomputable section
namespace SharedTagWordClearBoundary
open KProgFormal.ClightRefinement

/-- Primitive statements in source order; the markers retain both loop exits. -/
def primitiveKinds : CC.Stmt → List Nat
  | .Ssequence first rest => primitiveKinds first ++ primitiveKinds rest
  | .Sloop body next => primitiveKinds body ++ primitiveKinds next
  | .Sset _ _ => [0]
  | .Sbuiltin _ (.EF_vload .Mint64) _ _ => [1]
  | .Sbuiltin _ (.EF_vstore .Mint64) _ _ => [2]
  | .Sbreak => [3]
  | _ => [4]

/-- Each current clearing arm contains two volatile stores and a volatile load. -/
theorem all_slot_primitives : ∀ slot : Fin 6,
    primitiveKinds (X86CallFrameStages.clear slot) = [0,1,0,0,0,0,2,3,0,2,3] := by
  decide +kernel

theorem value_size : X86ShiftLeftCarry.valueRecord.co_sizeof = 8 := rfl

theorem value_members : X86ShiftLeftCarry.valueRecord.co_members =
    [.Member_plain X86_program_profile_bpf._pointer (CC.tptr (CC.tvolatile (CC.tptr CC.tvoid)))] := rfl

private def cachePart (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source (some (← Lean.Elab.Tactic.getMainTarget))
  Lean.Elab.Term.synthesizeSyntheticMVarsNoPostponing
  Lean.Elab.Tactic.closeMainGoal `clear_boundary_part
    (← Lean.Meta.withTransparency .all (Lean.Meta.whnf (← Lean.instantiateMVars term)))
private def bindingMembers : List CC.Member := by
  run_tac cachePart (← `(X86ShiftLeftCarry.bindingsRecord.co_members))

theorem tagword_offset (ce : CC.CompositeEnv)
    (layout : ce.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord) :
    CC.fieldOffset ce X86_program_profile_bpf._tagw X86ShiftLeftCarry.bindingsRecord.co_members = .OK (64,.Full) := by
  have aligned : X86ShiftLeftCarry.valueRecord.co_alignof = 8 := rfl
  change CC.fieldOffset ce X86_program_profile_bpf._tagw bindingMembers = _
  simp +decide [bindingMembers,CC.fieldOffset,CC.fieldOffsetRec,CC.layoutField,
    CC.nextField,CC.bitalignof,CC.bitsizeof,CC.alignof,CC.sizeof,CC.alignAttr,
    CC.Ty.attr,CC.align,CC.zdiv,CC.tptr,CC.tarray,CC.noattr,layout,aligned]

theorem pointer_offset (ce : CC.CompositeEnv) :
    CC.fieldOffset ce X86_program_profile_bpf._pointer X86ShiftLeftCarry.valueRecord.co_members = .OK (0,.Full) := by
  rw [value_members]
  simp +decide [CC.fieldOffset,CC.fieldOffsetRec,CC.layoutField,CC.bitalignof,
    CC.alignof,CC.alignAttr,CC.Ty.attr,CC.align,CC.zdiv,CC.tptr,CC.noattr]

theorem values_offset (ce : CC.CompositeEnv)
    (layout : ce.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord) :
    CC.fieldOffset ce X86_program_profile_bpf._values X86ShiftLeftCarry.bindingsRecord.co_members = .OK (16,.Full) := by
  have aligned : X86ShiftLeftCarry.valueRecord.co_alignof = 8 := rfl
  change CC.fieldOffset ce X86_program_profile_bpf._values bindingMembers = _
  simp +decide [bindingMembers,CC.fieldOffset,CC.fieldOffsetRec,CC.layoutField,
    CC.nextField,CC.bitalignof,CC.bitsizeof,CC.alignof,CC.sizeof,CC.alignAttr,
    CC.Ty.attr,CC.align,CC.zdiv,CC.tptr,CC.tarray,CC.noattr,layout,aligned]

#print axioms all_slot_primitives
#print axioms value_size
#print axioms value_members
#print axioms tagword_offset
#print axioms pointer_offset
#print axioms values_offset
end SharedTagWordClearBoundary
