import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigAdd
import KProgFormal.ClightRefinement.Arm64CompareNative

set_option Elab.async false
set_option linter.unusedSimpArgs false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigCmp

def index : Fin 24 := 10
def fields : Add_sub_shifted_reg_cls :=
  {sf := 1, op := 1, S := 1, shift := 0, Rm := 8, imm6 := 0, Rn := 12, Rd := 31}

/-- The actual unchanged CMP X12,X8 word (SUBS XZR,X12,X8) at offset 0x28. -/
theorem decoded : (Arm64CiliumCallerNativeCode.instruction index).decoded = .DPR (.Add_sub_shifted_reg fields) := by
  decide +kernel
theorem unchanged : Arm64CiliumCallerNativeCode.unaffected index := by
  unfold Arm64CiliumCallerNativeCode.unaffected
  decide +kernel

/-- The post state: the NZCV flags of X12 - X8 and PC + 4; no register is written. -/
def after (s : Reference.AArch64.State) : Reference.AArch64.State :=
  let flags := AddWithCarry (Reference.AArch64.gpr s 12) (~~~Reference.AArch64.gpr s 8) (1#1)
  {s with machine := write_pstate flags.snd (write_pc (read_pc s.machine + 4#64) s.machine)}

theorem execute (s : Reference.AArch64.State) :
    DPR.exec_add_sub_shifted_reg fields s.machine = (after s).machine := by
  simp +decide [DPR.exec_add_sub_shifted_reg,fields,after,read_gpr_zr,read_gpr,
    write_gpr_zr,decode_shift,shift_reg,Reference.AArch64.gpr]
  change write_pstate (AddWithCarry (Reference.AArch64.gpr s 12)
    (~~~(Reference.AArch64.gpr s 8 <<< (0 : Nat))) (1#1)).snd
    (write_pc (read_pc s.machine + 4#64) s.machine) = (after s).machine
  rw [BitVec.shiftLeft_zero]
  rfl

theorem native_step (s : Reference.AArch64.State)
    (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some (Arm64CiliumCallerNativeCode.instruction index).encoding) :
    stepi_checked s.machine = (after s).machine := by
  have decode := (Arm64CiliumCallerNativeCode.instruction index).valid.trans (congrArg some decoded)
  simpa [stepi_checked,stepi,noError,fetched,decode,exec_inst] using execute s

/-- CMP X12,X8: only the flags and PC change, no event, no fault. -/
theorem reference_step (s : Reference.AArch64.State)
    (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some (Arm64CiliumCallerNativeCode.instruction index).encoding) :
    Reference.AArch64.step s = ⟨after s,[],none⟩ := by
  have history : read_memory_accesses (after s).machine = read_memory_accesses s.machine := by
    simp [after,read_memory_accesses,write_pstate,write_pc,w,write_base_pc,write_base_flag]
  have afterError : read_err (after s).machine = .None := by
    simpa [after,write_pstate,read_err,write_pc,r_of_w_different] using noError
  simp only [Reference.AArch64.step,native_step s noError fetched,history,List.drop_length,afterError,noError]
  rfl

/-- Reaching offset 0x28 in unchanged code fetches the actual word. -/
theorem at_site (origin : BitVec 64) (s : Reference.AArch64.State)
    (pc : Reference.AArch64.pc s = origin+BitVec.ofNat 64 (4*index.val))
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (noError : read_err s.machine = .None) :
    Reference.AArch64.step s = ⟨after s,[],none⟩ := by
  apply reference_step s noError
  change fetch_inst (Reference.AArch64.pc s) s.machine = _
  rw [pc]
  exact code index unchanged

/-- No general register or the stack pointer is written. -/
theorem registers (s : Reference.AArch64.State) :
    (∀ i, Reference.AArch64.gpr (after s) i = Reference.AArch64.gpr s i) ∧
    Reference.AArch64.sp (after s) = Reference.AArch64.sp s ∧
    (∀ i, Reference.AArch64.readVector (after s) i = Reference.AArch64.readVector s i) ∧
    (after s).extraFlags = s.extraFlags := by
  simp [after,Reference.AArch64.gpr,Reference.AArch64.sp,Reference.AArch64.readVector,
    write_pstate,write_pc,r_of_w_different]

theorem pc (s : Reference.AArch64.State) : read_pc (after s).machine = read_pc s.machine + 4#64 := by
  simp [after,write_pstate,write_pc,read_pc,r_of_w_same,r_of_w_different]

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigCmp
