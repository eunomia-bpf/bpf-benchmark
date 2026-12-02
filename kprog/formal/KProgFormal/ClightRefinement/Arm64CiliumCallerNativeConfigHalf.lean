import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeCode
import KProgFormal.ClightRefinement.Arm64KernelMemcpyReadMemory

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigHalf
abbrev Read := Arm64KernelMemcpyReadMemory.after

def index : Fin 24 := 12
def bits : BitVec 5 := 13#5
def fields : Reg_unsigned_imm_cls := {size := 1,V := 0,opc := 1,imm12 := 6,Rn := 9,Rt := 13#5}
/-- The actual unchanged LDRH W13,[X9,#12] word at offset 0x30. -/
theorem decoded : (Arm64CiliumCallerNativeCode.instruction index).decoded =
    .LDST (.Reg_unsigned_imm fields) := by decide +kernel
private theorem unchanged : Arm64CiliumCallerNativeCode.unaffected index := by
  unfold Arm64CiliumCallerNativeCode.unaffected
  decide +kernel
private theorem notZR : bits ≠ (31#5) := by decide +kernel
private def loaded (s : Reference.AArch64.State) (value : BitVec 16) (readState : ArmState) : Reference.AArch64.State :=
  {s with machine := write_pc (read_pc s.machine+4#64) (write_gpr_zr 32 bits (value.setWidth 32) readState)}
def after (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) : Reference.AArch64.State :=
  loaded s (read_mem_bytes 2 address s.machine) (Read s.machine profile 2 address)
def observation (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) : Reference.Event :=
  .memory .read address ((List.range 2).map (fun j => read_mem (address+BitVec.ofNat 64 j) s.machine))
    (MemoryMode.permitted profile.initialized address 2)

private theorem execute (s : Reference.AArch64.State) (address : BitVec 64) (value : BitVec 16)
    (readState : ArmState) (base : Reference.AArch64.gpr s 9 + 12#64 = address)
    (read : MemoryMode.read .checked 2 address s.machine = .ok (value,readState))
    (noError : read_err readState = .None) :
    LDST.exec_reg_imm_unsigned_offset fields s.machine .checked = (loaded s value readState).machine := by
  change r (.GPR (9#5)) s.machine + 12#64 = address at base
  change r .ERR readState = .None at noError
  simp +decide [LDST.exec_reg_imm_unsigned_offset,fields,bits,LDST.exec_reg_imm_common,
      LDST.exec_reg_imm_common_offset,LDST.reg_imm_operation,read_gpr,base,read,
      MemoryMode.finish,Functor.map,Except.map,loaded,read_err,write_gpr_zr,write_gpr,r_of_w_different,noError]

/-- Current 2-byte permission derives the real checked load at X9+12, its arbitrary
halfword, the zero-extended register and the actual initialization/event. -/
theorem reference_step (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64)
    (base : Reference.AArch64.gpr s 9 + 12#64 = address)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable address 2 = true)
    (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine =
      some (Arm64CiliumCallerNativeCode.instruction index).encoding) :
    Reference.AArch64.step s = ⟨after s profile address,[observation s profile address],none⟩ := by
  have actual := Arm64KernelMemcpyReadMemory.execute s.machine profile 2 address profileRead readable
  have readError : read_err (Read s.machine profile 2 address) = .None := (actual.fields .ERR).trans noError
  have body := execute s address (read_mem_bytes 2 address s.machine) (Read s.machine profile 2 address)
    base actual.checked readError
  have rawDecode := (Arm64CiliumCallerNativeCode.instruction index).valid.trans (congrArg some decoded)
  have native : stepi_checked s.machine = (after s profile address).machine := by
    simpa [stepi_checked,stepi,noError,fetched,rawDecode,exec_inst,profileRead,after] using body
  have error : read_err (after s profile address).machine = .None := by
    simpa [after,loaded,read_err,write_pc,write_gpr_zr,write_gpr,notZR,r_of_w_different] using readError
  have history : read_memory_accesses (after s profile address).machine = read_memory_accesses s.machine ++
      [Arm64KernelMemcpyReadMemory.event s.machine profile 2 address] := by
    simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR,w,write_base_pc,write_base_gpr,read_memory_accesses]
      using actual.history
  simp only [Reference.AArch64.step,native,history,List.drop_left,noError,error]
  rfl

/-- Reaching offset 0x30 in unchanged code fetches the actual word. -/
theorem at_site (origin : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64)
    (pc : Reference.AArch64.pc s = origin+BitVec.ofNat 64 (4*index.val))
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (base : Reference.AArch64.gpr s 9 + 12#64 = address)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable address 2 = true)
    (noError : read_err s.machine = .None) :
    Reference.AArch64.step s = ⟨after s profile address,[observation s profile address],none⟩ := by
  apply reference_step s profile address base profileRead readable noError
  change fetch_inst (Reference.AArch64.pc s) s.machine = _
  rw [pc]
  exact code index unchanged

/-- W13 receives the zero-extended halfword; PC advances by 4; every other register,
memory, profile and code are retained. -/
theorem frame (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable address 2 = true) :
    Reference.AArch64.pc (after s profile address) = Reference.AArch64.pc s+4#64 ∧
    Reference.AArch64.gpr (after s profile address) 13 = (read_mem_bytes 2 address s.machine).setWidth 64 ∧
    (after s profile address).extraFlags = s.extraFlags ∧
    (∀ field,field ≠ .PC → field ≠ .GPR bits → r field (after s profile address).machine = r field s.machine) ∧
    (after s profile address).machine.mem = s.machine.mem ∧
    (after s profile address).machine.memoryProfile = s.machine.memoryProfile ∧
    read_memory_accesses (after s profile address).machine = read_memory_accesses s.machine ++
      [Arm64KernelMemcpyReadMemory.event s.machine profile 2 address] ∧
    (after s profile address).machine.program = s.machine.program ∧
    (after s profile address).machine.exclusive = s.machine.exclusive ∧
    (after s profile address).machine.atomicAccesses = s.machine.atomicAccesses ∧
    (after s profile address).machine.threadPointerInputs = s.machine.threadPointerInputs := by
  have actual := Arm64KernelMemcpyReadMemory.execute s.machine profile 2 address profileRead readable
  refine ⟨?_,?_,rfl,?_,?_,?_,?_,?_,?_,?_,?_⟩
  · simp [after,loaded,Reference.AArch64.pc,read_pc,write_pc,r_of_w_same]
  · change r (.GPR (bits)) (after s profile address).machine = _
    simp [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR,r_of_w_different,r_of_w_same]
  · intro field notPC notDest
    simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR,r_of_w_different notPC,r_of_w_different notDest]
      using actual.fields field
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR,w,write_base_pc,write_base_gpr] using actual.memory
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR,w,write_base_pc,write_base_gpr] using actual.profileSame
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR,w,write_base_pc,write_base_gpr,read_memory_accesses] using actual.history
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR,w,write_base_pc,write_base_gpr] using actual.program
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR,w,write_base_pc,write_base_gpr] using actual.exclusive
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR,w,write_base_pc,write_base_gpr] using actual.atomic
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR,w,write_base_pc,write_base_gpr] using actual.thread

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigHalf
