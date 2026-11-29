import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeEntryContext
import KProgFormal.ClightRefinement.Arm64KernelMemcpyReadMemory

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigGOT
abbrev Read := Arm64KernelMemcpyReadMemory.after

/-- The actual loaded R312 instruction is LDR X8,[X8,#scaledimm12].
Its immediate belongs to the runtime relocation, not the ET_REL zero word. -/
def fields (imm : BitVec 12) : Reg_unsigned_imm_cls :=
  {size := 3,V := 0,opc := 1,imm12 := imm,Rn := 8,Rt := 8}
def offset (imm : BitVec 12) : BitVec 64 := BitVec.zeroExtend 64 imm <<< 3
private def loaded (s : Reference.AArch64.State) (value : BitVec 64) (readState : ArmState) : Reference.AArch64.State :=
  {s with machine := write_pc (read_pc s.machine+4#64) (write_gpr_zr 64 (8#5) value readState)}
def after (s : Reference.AArch64.State) (profile : MemoryProfile) (slot : BitVec 64) : Reference.AArch64.State :=
  loaded s (read_mem_bytes 8 slot s.machine) (Read s.machine profile 8 slot)
def observation (s : Reference.AArch64.State) (profile : MemoryProfile) (slot : BitVec 64) : Reference.Event :=
  .memory .read slot ((List.range 8).map (fun i => read_mem (slot+BitVec.ofNat 64 i) s.machine))
    (MemoryMode.permitted profile.initialized slot 8)

private theorem execute (s : Reference.AArch64.State) (imm : BitVec 12) (slot value : BitVec 64)
    (readState : ArmState) (base : Reference.AArch64.gpr s 8+offset imm = slot)
    (read : MemoryMode.read .checked 8 slot s.machine = .ok (value,readState))
    (noError : read_err readState = .None) :
    LDST.exec_reg_imm_unsigned_offset (fields imm) s.machine .checked = (loaded s value readState).machine := by
  change r (.GPR (8#5)) s.machine+offset imm = slot at base
  change r .ERR readState = .None at noError
  simp +decide [LDST.exec_reg_imm_unsigned_offset,fields,LDST.exec_reg_imm_common,
    LDST.exec_reg_imm_common_offset,LDST.reg_imm_operation,read_gpr,offset] at base ⊢
  simp +decide [base,read,MemoryMode.finish,Functor.map,Except.map,loaded,read_err,
    write_gpr_zr,write_gpr,r_of_w_different,noError]

/-- Real current8-byte permission derives the checked GOT read, exact word
and initialization/event result. No successful-read or final-state oracle. -/
theorem reference_step (s : Reference.AArch64.State) (profile : MemoryProfile)
    (instruction : Reference.AArch64.Instruction) (imm : BitVec 12) (slot : BitVec 64)
    (shape : instruction.decoded = .LDST (.Reg_unsigned_imm (fields imm)))
    (base : Reference.AArch64.gpr s 8+offset imm = slot)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable slot 8 = true)
    (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some instruction.encoding) :
    Reference.AArch64.step s = ⟨after s profile slot,[observation s profile slot],none⟩ := by
  have actual := Arm64KernelMemcpyReadMemory.execute s.machine profile 8 slot profileRead readable
  have readError : read_err (Read s.machine profile 8 slot) = .None := (actual.fields .ERR).trans noError
  have body := execute s imm slot (read_mem_bytes 8 slot s.machine) (Read s.machine profile 8 slot)
    base actual.checked readError
  have rawDecode := instruction.valid.trans (congrArg some shape)
  have native : stepi_checked s.machine = (after s profile slot).machine := by
    simpa [stepi_checked,stepi,noError,fetched,rawDecode,exec_inst,profileRead,after] using body
  have error : read_err (after s profile slot).machine = .None := by
    simpa [after,loaded,read_err,write_pc,write_gpr_zr,write_gpr,r_of_w_different] using readError
  have history : read_memory_accesses (after s profile slot).machine =
      read_memory_accesses s.machine ++ [Arm64KernelMemcpyReadMemory.event s.machine profile 8 slot] := by
    simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,w,write_base_pc,write_base_gpr,read_memory_accesses]
      using actual.history
  simp only [Reference.AArch64.step,native,history,List.drop_left,noError,error]
  rfl

/-- Offset16 has an explicit loaded instruction binding. UnaffectedCode
excludes this relocation site; the original object's imm12 is not substituted. -/
theorem at_site (origin : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (instruction : Reference.AArch64.Instruction) (imm : BitVec 12) (slot : BitVec 64)
    (shape : instruction.decoded = .LDST (.Reg_unsigned_imm (fields imm)))
    (pc : Reference.AArch64.pc s = origin+16#64)
    (binding : fetch_inst (origin+16#64) s.machine = some instruction.encoding)
    (base : Reference.AArch64.gpr s 8+offset imm = slot)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable slot 8 = true)
    (noError : read_err s.machine = .None) :
    Reference.AArch64.step s = ⟨after s profile slot,[observation s profile slot],none⟩ := by
  apply reference_step s profile instruction imm slot shape base profileRead readable noError
  change fetch_inst (Reference.AArch64.pc s) s.machine = _
  rw [pc]
  exact binding

/-- The actual loaded word reaches X8. All other fields, physical bytes,
profile/code/monitor state remain; history appends the actual initialized read. -/
theorem frame (s : Reference.AArch64.State) (profile : MemoryProfile) (slot : BitVec 64)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable slot 8 = true) :
    Reference.AArch64.pc (after s profile slot) = Reference.AArch64.pc s+4#64 ∧
    Reference.AArch64.gpr (after s profile slot) 8 = read_mem_bytes 8 slot s.machine ∧
    (after s profile slot).extraFlags = s.extraFlags ∧
    (∀ field,field ≠ .PC → field ≠ .GPR (8#5) → r field (after s profile slot).machine = r field s.machine) ∧
    (after s profile slot).machine.mem = s.machine.mem ∧
    (after s profile slot).machine.memoryProfile = s.machine.memoryProfile ∧
    read_memory_accesses (after s profile slot).machine = read_memory_accesses s.machine ++
      [Arm64KernelMemcpyReadMemory.event s.machine profile 8 slot] ∧
    (after s profile slot).machine.program = s.machine.program ∧
    (after s profile slot).machine.exclusive = s.machine.exclusive ∧
    (after s profile slot).machine.atomicAccesses = s.machine.atomicAccesses ∧
    (after s profile slot).machine.threadPointerInputs = s.machine.threadPointerInputs := by
  have actual := Arm64KernelMemcpyReadMemory.execute s.machine profile 8 slot profileRead readable
  refine ⟨?_,?_,rfl,?_,?_,?_,?_,?_,?_,?_,?_⟩
  · simp [after,loaded,Reference.AArch64.pc,read_pc,write_pc,r_of_w_same]
  · change r (.GPR (8#5)) (after s profile slot).machine = _
    simp [after,loaded,write_pc,write_gpr_zr,write_gpr,r_of_w_different,r_of_w_same]
  · intro field notPC notX8
    simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,r_of_w_different notPC,r_of_w_different notX8]
      using actual.fields field
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,w,write_base_pc,write_base_gpr] using actual.memory
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,w,write_base_pc,write_base_gpr] using actual.profileSame
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,w,write_base_pc,write_base_gpr,read_memory_accesses] using actual.history
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,w,write_base_pc,write_base_gpr] using actual.program
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,w,write_base_pc,write_base_gpr] using actual.exclusive
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,w,write_base_pc,write_base_gpr] using actual.atomic
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,w,write_base_pc,write_base_gpr] using actual.thread

/-- A current raw GOT-slot word binding identifies the loaded config address.
It is not a source FFI return-value or successful-native-read premise. -/
theorem value (s : Reference.AArch64.State) (profile : MemoryProfile) (slot config : BitVec 64)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable slot 8 = true)
    (slotValue : read_mem_bytes 8 slot s.machine = config) :
    Reference.AArch64.gpr (after s profile slot) 8 = config :=
  (frame s profile slot profileRead readable).2.1.trans slotValue

/-- The preceding actual entry R19 context pointer is retained across this
GOT load; the loaded config word is never confused with that pointer. -/
theorem context (addresses : Arm64Registers.PointerOrigins) (block : CC.Block)
    (ofs : CC.Integers.Ptrofs) (s : Reference.AArch64.State) (profile : MemoryProfile) (slot : BitVec 64)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable slot 8 = true)
    (input : Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr s 19)) :
    Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr (after s profile slot) 19) := by
  have current : Reference.AArch64.gpr (after s profile slot) 19 = Reference.AArch64.gpr s 19 :=
    (frame s profile slot profileRead readable).2.2.2.1 (.GPR 19#5) (by decide) (by decide)
  rw [current]
  exact input

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigGOT
