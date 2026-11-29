import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeCode

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeContextMOV

/-- Actual retained word3, MOV X19,X0 (ORR X19,XZR,X0), before the context LDP. -/
def fields : Logical_shifted_reg_cls :=
  {sf := 1,opc := 1,shift := 0,N := 0,Rm := 0,imm6 := 0,Rn := 31,Rd := 19}

theorem decoded : (Arm64CiliumCallerNativeCode.instruction 3).decoded =
    .DPR (.Logical_shifted_reg fields) := by decide +kernel

def after (s : Reference.AArch64.State) : Reference.AArch64.State :=
  {s with machine := write_pc (read_pc s.machine+4#64) (write_gpr_zr 64 (19#5) (Reference.AArch64.gpr s 0) s.machine)}

private theorem execute (s : Reference.AArch64.State) :
    DPR.exec_logical_shifted_reg fields s.machine = (after s).machine := by
  change write_gpr_zr 64 (19#5)
    (read_gpr_zr 64 (31#5) s.machine ||| (read_gpr_zr 64 (0#5) s.machine <<< 0))
    (write_pc (read_pc s.machine+4#64) s.machine) = _
  simp +decide [read_gpr_zr,read_gpr,write_gpr_zr,write_gpr,after,Reference.AArch64.gpr,
    read_pc,write_pc,w,write_base_pc,write_base_gpr]

/-- Current real fetch and mature execution establish the actual move step.
No prior R19 value, native context word or final register relation is input. -/
theorem reference_step (s : Reference.AArch64.State)
    (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some (Arm64CiliumCallerNativeCode.instruction 3).encoding) :
    Reference.AArch64.step s = ⟨after s,[],none⟩ := by
  have rawDecode := (Arm64CiliumCallerNativeCode.instruction 3).valid.trans (congrArg some decoded)
  have native : stepi_checked s.machine = (after s).machine := by
    simpa [stepi_checked,stepi,noError,fetched,rawDecode,exec_inst] using execute s
  have history : read_memory_accesses (after s).machine = read_memory_accesses s.machine := by
    simp [after,read_memory_accesses,write_pc,write_gpr_zr,write_gpr,w,write_base_pc,write_base_gpr]
  have error : read_err (after s).machine = .None := by
    simpa [after,read_err,write_pc,write_gpr_zr,write_gpr,r_of_w_different] using noError
  simp only [Reference.AArch64.step,native,history,List.drop_length,noError,error]
  rfl

theorem at_site (origin : BitVec 64) (s : Reference.AArch64.State)
    (pc : Reference.AArch64.pc s = origin+12#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (noError : read_err s.machine = .None) :
    Reference.AArch64.step s = ⟨after s,[],none⟩ := by
  apply reference_step s noError
  change fetch_inst (Reference.AArch64.pc s) s.machine = _
  rw [pc]
  exact code 3 (by unfold Arm64CiliumCallerNativeCode.unaffected;decide)

/-- Real R19 is copied from CURRENT X0; every other field and all memory,
permissions, event history and monitor metadata are unchanged. -/
theorem frame (s : Reference.AArch64.State) :
    read_pc (after s).machine = read_pc s.machine+4#64 ∧
    Reference.AArch64.gpr (after s) 19 = Reference.AArch64.gpr s 0 ∧
    (after s).extraFlags = s.extraFlags ∧
    (∀ field : StateField,field ≠ .PC → field ≠ .GPR (19#5) → r field (after s).machine = r field s.machine) ∧
    (after s).machine.mem = s.machine.mem ∧
    (after s).machine.memoryProfile = s.machine.memoryProfile ∧
    (after s).machine.memoryAccesses = s.machine.memoryAccesses ∧
    (after s).machine.program = s.machine.program ∧
    (after s).machine.exclusive = s.machine.exclusive ∧
    (after s).machine.atomicAccesses = s.machine.atomicAccesses ∧
    (after s).machine.threadPointerInputs = s.machine.threadPointerInputs := by
  change _ ∧ r (.GPR 19#5) (after s).machine = Reference.AArch64.gpr s 0 ∧ _
  refine ⟨?_,?_,rfl,?_,?_,?_,?_,?_,?_,?_,?_⟩
  · simp [after,read_pc,write_pc,r_of_w_same]
  · simp [after,write_pc,write_gpr_zr,write_gpr,r_of_w_different,r_of_w_same]
  · intro field notPC notR19
    simp [after,write_pc,write_gpr_zr,write_gpr,r_of_w_different notPC,r_of_w_different notR19]

  all_goals simp [after,write_pc,write_gpr_zr,write_gpr,w,write_base_pc,write_base_gpr]

/-- An incoming defined context pointer represented in CURRENT X0 is carried
to R19 by the real move, including its full bound block origin and offset. -/
theorem context (addresses : Arm64Registers.PointerOrigins) (block : CC.Block)
    (ofs : CC.Integers.Ptrofs) (s : Reference.AArch64.State)
    (input : Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr s 0)) :
    Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr (after s) 19) := by
  rw [(frame s).2.1]
  exact input

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeContextMOV
