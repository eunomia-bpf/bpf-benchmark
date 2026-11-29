import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigByte

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigCBZ

def fields : Compare_branch_cls := {sf := 0,op := 0,imm19 := 18,Rt := 9}
theorem decoded : (Arm64CiliumCallerNativeCode.instruction 6).decoded = .BR (.Compare_branch fields) := by decide +kernel
def zero (s : Reference.AArch64.State) : Prop := (Reference.AArch64.gpr s 9).setWidth 32 = 0#32
instance (s : Reference.AArch64.State) : Decidable (zero s) := inferInstanceAs (Decidable ((Reference.AArch64.gpr s 9).setWidth 32 = 0#32))
def nextPC (s : Reference.AArch64.State) : BitVec 64 :=
  if zero s then Reference.AArch64.pc s+72#64 else Reference.AArch64.pc s+4#64
def after (s : Reference.AArch64.State) : Reference.AArch64.State := {s with machine := write_pc (nextPC s) s.machine}

private theorem execute (s : Reference.AArch64.State) :
    BR.exec_compare_branch fields s.machine = (after s).machine := by
  have sourceReg : BitVec.ofNat 5 ((9 : Fin 31).val) = (9#5) := by decide +kernel
  have gpr9 : Reference.AArch64.gpr s 9 = r (.GPR (9#5)) s.machine :=
    congrArg (fun index : BitVec 5 => r (.GPR index) s.machine) sourceReg
  simp +decide [BR.exec_compare_branch,BR.Compare_branch_inst.condition_holds,
    BR.Compare_branch_inst.branch_taken_pc,fields,after,nextPC,zero,gpr9,Reference.AArch64.pc,
    read_gpr_zr,read_gpr]

theorem reference_step (s : Reference.AArch64.State) (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some (Arm64CiliumCallerNativeCode.instruction 6).encoding) :
    Reference.AArch64.step s = ⟨after s,[],none⟩ := by
  have rawDecode := (Arm64CiliumCallerNativeCode.instruction 6).valid.trans (congrArg some decoded)
  have native : stepi_checked s.machine = (after s).machine := by
    simpa [stepi_checked,stepi,noError,fetched,rawDecode,exec_inst] using execute s
  have history : read_memory_accesses (after s).machine = read_memory_accesses s.machine := by
    simp [after,read_memory_accesses,write_pc,w,write_base_pc]
  have error : read_err (after s).machine = .None := by
    simpa [after,read_err,write_pc,r_of_w_different] using noError
  simp only [Reference.AArch64.step,native,history,List.drop_length,noError,error]
  rfl

theorem at_site (origin : BitVec 64) (s : Reference.AArch64.State)
    (pc : Reference.AArch64.pc s = origin+24#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (noError : read_err s.machine = .None) :
    Reference.AArch64.step s = ⟨after s,[],none⟩ := by
  apply reference_step s noError
  change fetch_inst (Reference.AArch64.pc s) s.machine = _
  rw [pc]
  exact code 6 (by unfold Arm64CiliumCallerNativeCode.unaffected;decide)

/-- This branch changes PC alone: all registers/flags, memory, profile,
event history and code/monitor state remain the same actual values. -/
theorem frame (s : Reference.AArch64.State) :
    Reference.AArch64.pc (after s) = nextPC s ∧
    (after s).extraFlags = s.extraFlags ∧
    (∀ field,field ≠ .PC → r field (after s).machine = r field s.machine) ∧
    (after s).machine.mem = s.machine.mem ∧
    (after s).machine.memoryProfile = s.machine.memoryProfile ∧
    (after s).machine.memoryAccesses = s.machine.memoryAccesses ∧
    (after s).machine.program = s.machine.program ∧
    (after s).machine.exclusive = s.machine.exclusive ∧
    (after s).machine.atomicAccesses = s.machine.atomicAccesses ∧
    (after s).machine.threadPointerInputs = s.machine.threadPointerInputs := by
  refine ⟨?_,rfl,?_,?_,?_,?_,?_,?_,?_,?_⟩
  · simp [after,Reference.AArch64.pc,read_pc,write_pc,r_of_w_same]
  · intro field notPC
    simp [after,write_pc,r_of_w_different notPC]
  all_goals simp [after,write_pc,w,write_base_pc]

/-- Both actual branch outcomes: zero takes offset96; nonzero falls through
to the second LDRB atoffset28. No selected outcome is an admission premise. -/
theorem targets (origin : BitVec 64) (s : Reference.AArch64.State)
    (pc : Reference.AArch64.pc s = origin+24#64) :
    Reference.AArch64.pc (after s) = if zero s then origin+96#64 else origin+28#64 := by
  rw [(frame s).1]
  by_cases h : zero s
  · simp only [nextPC,h,ite_true,pc]
    rw [BitVec.add_assoc]
    rfl
  · simp only [nextPC,h,ite_false,pc]
    rw [BitVec.add_assoc]
    rfl

private theorem byte_zero (value : BitVec 8) :
    (value.setWidth 64).setWidth 32 = (0#32) ↔ value = (0#8) := by
  constructor
  · intro h
    have small := congrArg (fun x : BitVec 32 => x.setWidth 8) h
    rw [BitVec.setWidth_setWidth_of_le (value.setWidth 64) (show 8 ≤ 32 by decide),
      BitVec.setWidth_setWidth_of_le value (show 8 ≤ 64 by decide),BitVec.setWidth_eq,BitVec.setWidth_zero] at small
    exact small
  · intro h
    subst value
    rfl

/-- The actual first LDRB derives the tested W9 byte, PC, noError and fetch
binding for CBZ. Its loaded byte, not a repeated source provider, decides PC. -/
theorem after_byte (origin : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64)
    (pc : Reference.AArch64.pc s = origin+20#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (base : Reference.AArch64.gpr s 8 = address)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable address 1 = true)
    (noError : read_err s.machine = .None) :
    Reference.AArch64.step s =
      ⟨Arm64CiliumCallerNativeConfigByte.after s 0 profile address,
        [Arm64CiliumCallerNativeConfigByte.observation s profile address],none⟩ ∧
    Reference.AArch64.step (Arm64CiliumCallerNativeConfigByte.after s 0 profile address) =
      ⟨after (Arm64CiliumCallerNativeConfigByte.after s 0 profile address),[],none⟩ ∧
    Reference.AArch64.pc (after (Arm64CiliumCallerNativeConfigByte.after s 0 profile address)) =
      if read_mem_bytes 1 address s.machine = (0#8) then origin+96#64 else origin+28#64 := by
  rcases Arm64CiliumCallerNativeConfigByte.frame s 0 profile address profileRead readable with
    ⟨currentPC,currentValue,extra,fields,mem,profileSame,history,program,exclusive,atomic,thread⟩
  have pc24 : Reference.AArch64.pc (Arm64CiliumCallerNativeConfigByte.after s 0 profile address) = origin+24#64 := by
    rw [currentPC,pc,BitVec.add_assoc]
    rfl
  have currentCode : Arm64CiliumCallerNativeCode.UnaffectedCode origin
      (Arm64CiliumCallerNativeConfigByte.after s 0 profile address).machine := by
    intro i unchanged
    unfold fetch_inst
    rw [program]
    simpa only [fetch_inst] using code i unchanged
  have currentError : read_err (Arm64CiliumCallerNativeConfigByte.after s 0 profile address).machine = .None :=
    (fields .ERR (by decide) (by decide)).trans noError
  have value9 : Reference.AArch64.gpr (Arm64CiliumCallerNativeConfigByte.after s 0 profile address) 9 =
      (read_mem_bytes 1 address s.machine).setWidth 64 := currentValue
  have guard : zero (Arm64CiliumCallerNativeConfigByte.after s 0 profile address) ↔ read_mem_bytes 1 address s.machine = 0#8 := by
    unfold zero
    rw [value9]
    exact byte_zero _
  refine ⟨Arm64CiliumCallerNativeConfigByte.at_site origin s 0 profile address pc code base profileRead readable noError,
    at_site origin _ pc24 currentCode currentError,?_⟩
  simpa only [guard] using targets origin (Arm64CiliumCallerNativeConfigByte.after s 0 profile address) pc24

theorem context (addresses : Arm64Registers.PointerOrigins) (block : CC.Block) (ofs : CC.Integers.Ptrofs)
    (s : Reference.AArch64.State)
    (input : Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr s 19)) :
    Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr (after s) 19) := by
  have current : Reference.AArch64.gpr (after s) 19 = Reference.AArch64.gpr s 19 :=
    (frame s).2.2.1 (.GPR (19#5)) (by decide)
  rw [current]
  exact input

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigCBZ
