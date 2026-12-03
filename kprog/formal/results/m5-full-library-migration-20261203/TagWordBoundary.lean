import KProgFormal.ClightRefinement.X86CallFrameStages

namespace RetainedTagWordBoundary

theorem value_size : KProgFormal.ClightRefinement.X86ShiftLeftCarry.valueRecord.co_sizeof = 8 := rfl

theorem value_members : KProgFormal.ClightRefinement.X86ShiftLeftCarry.valueRecord.co_members =
    [.Member_plain X86_program_profile_bpf._pointer (CC.tptr (CC.tvolatile (CC.tptr CC.tvoid)))] := rfl

theorem tag_absent (ce : CC.CompositeEnv) :
    CC.fieldOffset ce X86_program_profile_bpf._tag
      KProgFormal.ClightRefinement.X86ShiftLeftCarry.valueRecord.co_members ≠ .OK (0,.Full) := by
  rw [value_members]
  simp +decide [CC.fieldOffset,CC.fieldOffsetRec,CC.Member.name,CC.nextField,
    CC.layoutField,CC.bitalignof,CC.bitsizeof,CC.alignof,CC.sizeof,CC.alignAttr,
    CC.Ty.attr,CC.align,CC.zdiv,CC.tptr,CC.noattr]

#print axioms value_size
#print axioms value_members
#print axioms tag_absent
end RetainedTagWordBoundary
