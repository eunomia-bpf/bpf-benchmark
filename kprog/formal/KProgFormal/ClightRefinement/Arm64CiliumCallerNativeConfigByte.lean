import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigGOT

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigByte
abbrev Read := Arm64KernelMemcpyReadMemory.after

def register (i : Fin 2) : Fin 31 := if i.val = 0 then 9 else 10
def index (i : Fin 2) : Fin 24 := if i.val = 0 then 5 else 7
def bits (i : Fin 2) : BitVec 5 := BitVec.ofNat 5 (register i).val
def fields (i : Fin 2) : Reg_unsigned_imm_cls :=
  {size := 0,V := 0,opc := 1,imm12 := 0,Rn := 8,Rt := bits i}
/-- Both actual unchanged LDRB W9/W10,[X8] words, at offsets20 and28. -/
theorem decoded : ∀ i : Fin 2,(Arm64CiliumCallerNativeCode.instruction (index i)).decoded =
    .LDST (.Reg_unsigned_imm (fields i)) := by decide +kernel
private theorem unchanged : ∀ i : Fin 2,Arm64CiliumCallerNativeCode.unaffected (index i) := by
  unfold Arm64CiliumCallerNativeCode.unaffected
  decide +kernel
private theorem notZR : ∀ i : Fin 2,bits i ≠ (31#5) := by decide +kernel
private theorem notContext : ∀ i : Fin 2,bits i ≠ (19#5) := by decide +kernel
private def loaded (s : Reference.AArch64.State) (i : Fin 2) (value : BitVec 8) (readState : ArmState) : Reference.AArch64.State :=
  {s with machine := write_pc (read_pc s.machine+4#64) (write_gpr_zr 32 (bits i) (value.setWidth 32) readState)}
def after (s : Reference.AArch64.State) (i : Fin 2) (profile : MemoryProfile) (address : BitVec 64) : Reference.AArch64.State :=
  loaded s i (read_mem_bytes 1 address s.machine) (Read s.machine profile 1 address)
def observation (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) : Reference.Event :=
  .memory .read address ((List.range 1).map (fun j => read_mem (address+BitVec.ofNat 64 j) s.machine))
    (MemoryMode.permitted profile.initialized address 1)

private theorem execute (s : Reference.AArch64.State) (i : Fin 2) (address : BitVec 64) (value : BitVec 8)
    (readState : ArmState) (base : Reference.AArch64.gpr s 8 = address)
    (read : MemoryMode.read .checked 1 address s.machine = .ok (value,readState))
    (noError : read_err readState = .None) :
    LDST.exec_reg_imm_unsigned_offset (fields i) s.machine .checked = (loaded s i value readState).machine := by
  change r (.GPR (8#5)) s.machine = address at base
  change r .ERR readState = .None at noError
  have cases : ∀ i : Fin 2,i = 0 ∨ i = 1 := by decide +kernel
  rcases cases i with rfl | rfl <;>
    simp +decide [LDST.exec_reg_imm_unsigned_offset,fields,bits,register,LDST.exec_reg_imm_common,
      LDST.exec_reg_imm_common_offset,LDST.reg_imm_operation,read_gpr,base,read,
      MemoryMode.finish,Functor.map,Except.map,loaded,read_err,write_gpr_zr,write_gpr,r_of_w_different,noError]

/-- Current1-byte permission derives either real checked load, its arbitrary
byte, zero-extended register and actual initialization/event; no reader oracle. -/
theorem reference_step (s : Reference.AArch64.State) (i : Fin 2) (profile : MemoryProfile) (address : BitVec 64)
    (base : Reference.AArch64.gpr s 8 = address)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable address 1 = true)
    (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine =
      some (Arm64CiliumCallerNativeCode.instruction (index i)).encoding) :
    Reference.AArch64.step s = ⟨after s i profile address,[observation s profile address],none⟩ := by
  have actual := Arm64KernelMemcpyReadMemory.execute s.machine profile 1 address profileRead readable
  have readError : read_err (Read s.machine profile 1 address) = .None := (actual.fields .ERR).trans noError
  have body := execute s i address (read_mem_bytes 1 address s.machine) (Read s.machine profile 1 address)
    base actual.checked readError
  have rawDecode := (Arm64CiliumCallerNativeCode.instruction (index i)).valid.trans (congrArg some (decoded i))
  have native : stepi_checked s.machine = (after s i profile address).machine := by
    simpa [stepi_checked,stepi,noError,fetched,rawDecode,exec_inst,profileRead,after] using body
  have error : read_err (after s i profile address).machine = .None := by
    simpa [after,loaded,read_err,write_pc,write_gpr_zr,write_gpr,notZR i,r_of_w_different] using readError
  have history : read_memory_accesses (after s i profile address).machine = read_memory_accesses s.machine ++
      [Arm64KernelMemcpyReadMemory.event s.machine profile 1 address] := by
    simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR i,w,write_base_pc,write_base_gpr,read_memory_accesses]
      using actual.history
  simp only [Reference.AArch64.step,native,history,List.drop_left,noError,error]
  rfl

/-- The selected site must actually be reached. In particular offset28 is
not claimed reachable until the original CBZ falls through. -/
theorem at_site (origin : BitVec 64) (s : Reference.AArch64.State) (i : Fin 2) (profile : MemoryProfile) (address : BitVec 64)
    (pc : Reference.AArch64.pc s = origin+BitVec.ofNat 64 (4*(index i).val))
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (base : Reference.AArch64.gpr s 8 = address)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable address 1 = true)
    (noError : read_err s.machine = .None) :
    Reference.AArch64.step s = ⟨after s i profile address,[observation s profile address],none⟩ := by
  apply reference_step s i profile address base profileRead readable noError
  change fetch_inst (Reference.AArch64.pc s) s.machine = _
  rw [pc]
  exact code (index i) (unchanged i)

/-- W9/W10 writes zero the upper32bits; the result is the full64-bit zero
extension of the actual byte. Other fields/memory/profile/code are retained. -/
theorem frame (s : Reference.AArch64.State) (i : Fin 2) (profile : MemoryProfile) (address : BitVec 64)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable address 1 = true) :
    Reference.AArch64.pc (after s i profile address) = Reference.AArch64.pc s+4#64 ∧
    Reference.AArch64.gpr (after s i profile address) (register i) = (read_mem_bytes 1 address s.machine).setWidth 64 ∧
    (after s i profile address).extraFlags = s.extraFlags ∧
    (∀ field,field ≠ .PC → field ≠ .GPR (bits i) → r field (after s i profile address).machine = r field s.machine) ∧
    (after s i profile address).machine.mem = s.machine.mem ∧
    (after s i profile address).machine.memoryProfile = s.machine.memoryProfile ∧
    read_memory_accesses (after s i profile address).machine = read_memory_accesses s.machine ++
      [Arm64KernelMemcpyReadMemory.event s.machine profile 1 address] ∧
    (after s i profile address).machine.program = s.machine.program ∧
    (after s i profile address).machine.exclusive = s.machine.exclusive ∧
    (after s i profile address).machine.atomicAccesses = s.machine.atomicAccesses ∧
    (after s i profile address).machine.threadPointerInputs = s.machine.threadPointerInputs := by
  have actual := Arm64KernelMemcpyReadMemory.execute s.machine profile 1 address profileRead readable
  refine ⟨?_,?_,rfl,?_,?_,?_,?_,?_,?_,?_,?_⟩
  · simp [after,loaded,Reference.AArch64.pc,read_pc,write_pc,r_of_w_same]
  · change r (.GPR (bits i)) (after s i profile address).machine = _
    simp [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR i,r_of_w_different,r_of_w_same]
  · intro field notPC notDest
    simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR i,r_of_w_different notPC,r_of_w_different notDest]
      using actual.fields field
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR i,w,write_base_pc,write_base_gpr] using actual.memory
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR i,w,write_base_pc,write_base_gpr] using actual.profileSame
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR i,w,write_base_pc,write_base_gpr,read_memory_accesses] using actual.history
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR i,w,write_base_pc,write_base_gpr] using actual.program
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR i,w,write_base_pc,write_base_gpr] using actual.exclusive
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR i,w,write_base_pc,write_base_gpr] using actual.atomic
  · simpa [after,loaded,write_pc,write_gpr_zr,write_gpr,notZR i,w,write_base_pc,write_base_gpr] using actual.thread

theorem context (addresses : Arm64Registers.PointerOrigins) (block : CC.Block) (ofs : CC.Integers.Ptrofs)
    (s : Reference.AArch64.State) (i : Fin 2) (profile : MemoryProfile) (address : BitVec 64)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable address 1 = true)
    (input : Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr s 19)) :
    Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr (after s i profile address) 19) := by
  have current : Reference.AArch64.gpr (after s i profile address) 19 = Reference.AArch64.gpr s 19 :=
    (frame s i profile address profileRead readable).2.2.2.1 (.GPR (19#5)) (by decide)
      (by intro same;exact (notContext i) (StateField.GPR.inj same).symm)
  rw [current]
  exact input

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigByte
