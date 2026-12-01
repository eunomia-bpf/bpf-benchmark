import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigCmp

set_option Elab.async false
set_option linter.unusedSimpArgs false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigBhi

def index : Fin 24 := 11
def fields : Cond_branch_imm_cls := {imm19 := 6, o0 := 0, cond := 8}

/-- The actual unchanged B.HI word at offset 0x2c, targeting offset 0x44. -/
theorem decoded : (Arm64CiliumCallerNativeCode.instruction index).decoded = .BR (.Cond_branch_imm fields) := by
  decide +kernel
theorem unchanged : Arm64CiliumCallerNativeCode.unaffected index := by
  unfold Arm64CiliumCallerNativeCode.unaffected
  decide +kernel

def nextPC (s : Reference.AArch64.State) : BitVec 64 :=
  if ConditionHolds (8#4) s.machine then Reference.AArch64.pc s + 24#64 else Reference.AArch64.pc s + 4#64
def after (s : Reference.AArch64.State) : Reference.AArch64.State := {s with machine := write_pc (nextPC s) s.machine}

theorem execute (s : Reference.AArch64.State) :
    BR.exec_cond_branch_imm fields s.machine = (after s).machine := by
  simp +decide [BR.exec_cond_branch_imm,BR.Cond_branch_imm_inst.condition_holds,
    BR.Cond_branch_imm_inst.branch_taken_pc,fields,after,nextPC,ConditionHolds,Reference.AArch64.pc]
  split <;> rfl

theorem reference_step (s : Reference.AArch64.State) (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some (Arm64CiliumCallerNativeCode.instruction index).encoding) :
    Reference.AArch64.step s = ⟨after s,[],none⟩ := by
  have rawDecode := (Arm64CiliumCallerNativeCode.instruction index).valid.trans (congrArg some decoded)
  have native : stepi_checked s.machine = (after s).machine := by
    simpa [stepi_checked,stepi,noError,fetched,rawDecode,exec_inst] using execute s
  have history : read_memory_accesses (after s).machine = read_memory_accesses s.machine := by
    simp [after,read_memory_accesses,write_pc,w,write_base_pc]
  have error : read_err (after s).machine = .None := by
    simpa [after,read_err,write_pc,r_of_w_different] using noError
  simp only [Reference.AArch64.step,native,history,List.drop_length,noError,error]
  rfl

theorem at_site (origin : BitVec 64) (s : Reference.AArch64.State)
    (pc : Reference.AArch64.pc s = origin+BitVec.ofNat 64 (4*index.val))
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (noError : read_err s.machine = .None) :
    Reference.AArch64.step s = ⟨after s,[],none⟩ := by
  apply reference_step s noError
  change fetch_inst (Reference.AArch64.pc s) s.machine = _
  rw [pc]
  exact code index unchanged

/-- The branch changes PC alone. -/
theorem frame (s : Reference.AArch64.State) :
    Reference.AArch64.pc (after s) = nextPC s ∧
    (after s).extraFlags = s.extraFlags ∧
    (∀ field,field ≠ .PC → r field (after s).machine = r field s.machine) ∧
    (after s).machine.mem = s.machine.mem ∧
    (after s).machine.memoryProfile = s.machine.memoryProfile ∧
    (after s).machine.memoryAccesses = s.machine.memoryAccesses := by
  refine ⟨?_,rfl,?_,?_,?_,?_⟩
  · simp [after,Reference.AArch64.pc,read_pc,write_pc,r_of_w_same]
  · intro field notPC
    simp [after,write_pc,r_of_w_different notPC]
  all_goals simp [after,write_pc,w,write_base_pc]

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigBhi
