import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigLdp
import KProgFormal.ClightRefinement.Arm64AddImmediateNative

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigAdd

def index : Fin 24 := 9
def fields : Add_sub_imm_cls := {sf := 1,op := 0,S := 0,sh := 0,imm12 := 14,Rn := 9,Rd := 12}

/-- The actual unchanged ADD X12,X9,#14 word at offset 0x24. -/
theorem decoded : (Arm64CiliumCallerNativeCode.instruction index).decoded = .DPI (.Add_sub_imm fields) := by
  decide +kernel
theorem unchanged : Arm64CiliumCallerNativeCode.unaffected index := by
  unfold Arm64CiliumCallerNativeCode.unaffected
  decide +kernel

def after (s : Reference.AArch64.State) : Reference.AArch64.State :=
  Arm64Nop.atCursor (read_pc s.machine + 4#64)
    (Arm64RegisterWrite.nativeUpdate s 12 (Reference.AArch64.gpr s 9 + 14#64) false)

theorem execute (s : Reference.AArch64.State) :
    DPI.exec_add_sub_imm fields s.machine = (after s).machine := by
  have g9 : Reference.AArch64.gpr s 9 = r (.GPR 9#5) s.machine := rfl
  simp +decide [fields,after,DPI.exec_add_sub_imm,fst_AddWithCarry_eq_add,read_gpr,write_gpr_zr,write_gpr,
    Arm64Nop.atCursor,Arm64RegisterWrite.nativeUpdate,Arm64RegisterWrite.written,g9,
    write_pc,w,write_base_pc,write_base_gpr]
  rfl

theorem native_step (s : Reference.AArch64.State)
    (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some (Arm64CiliumCallerNativeCode.instruction index).encoding) :
    stepi_checked s.machine = (after s).machine := by
  have decode := (Arm64CiliumCallerNativeCode.instruction index).valid.trans (congrArg some decoded)
  simpa [stepi_checked,stepi,noError,fetched,decode,exec_inst] using execute s

/-- ADD X12,X9,#14: only X12 and PC change, no event, no fault. -/
theorem reference_step (s : Reference.AArch64.State)
    (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some (Arm64CiliumCallerNativeCode.instruction index).encoding) :
    Reference.AArch64.step s = ⟨after s,[],none⟩ := by
  have history : read_memory_accesses (after s).machine = read_memory_accesses s.machine := by
    simp [after,Arm64Nop.atCursor,Arm64RegisterWrite.nativeUpdate,read_memory_accesses,write_pc,w,write_base_pc,write_base_gpr]
  have afterError : read_err (after s).machine = .None := by
    simpa [after,Arm64Nop.atCursor,Arm64RegisterWrite.nativeUpdate,read_err,write_pc,r_of_w_different] using noError
  simp only [Reference.AArch64.step,native_step s noError fetched,history,List.drop_length,afterError,noError]
  rfl

/-- Reaching offset 0x24 in unchanged code fetches the actual word. -/
theorem at_site (origin : BitVec 64) (s : Reference.AArch64.State)
    (pc : Reference.AArch64.pc s = origin+BitVec.ofNat 64 (4*index.val))
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (noError : read_err s.machine = .None) :
    Reference.AArch64.step s = ⟨after s,[],none⟩ := by
  apply reference_step s noError
  change fetch_inst (Reference.AArch64.pc s) s.machine = _
  rw [pc]
  exact code index unchanged

/-- X12 receives X9 + 14, every other GPR is unchanged. -/
theorem gprs (s : Reference.AArch64.State) (j : Reference.AArch64.Gpr) :
    Reference.AArch64.gpr (after s) j =
      if j = 12 then Reference.AArch64.gpr s 9 + 14#64 else Reference.AArch64.gpr s j := by
  have cursor : Reference.AArch64.gpr (after s) j =
      Reference.AArch64.gpr (Arm64RegisterWrite.nativeUpdate s 12 (Reference.AArch64.gpr s 9 + 14#64) false) j := by
    simp [after,Arm64Nop.atCursor,Reference.AArch64.gpr,write_pc,r_of_w_different]
  rw [cursor,Arm64RegisterWrite.native_gpr]
  rfl

theorem pc (s : Reference.AArch64.State) : read_pc (after s).machine = read_pc s.machine + 4#64 := by
  simp [after,Arm64Nop.atCursor,write_pc,read_pc,r_of_w_same]

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigAdd
