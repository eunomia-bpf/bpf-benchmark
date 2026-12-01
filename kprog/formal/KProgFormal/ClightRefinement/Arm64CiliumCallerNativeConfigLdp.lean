import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigByte
import KProgFormal.ClightRefinement.Arm64KernelMemcpyPairRead

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigLdp
abbrev Read := Arm64KernelMemcpyReadMemory.after

def index : Fin 24 := 8
def fields : Reg_pair_signed_offset_cls :=
  {opc := 2,V := 0,L := 1,imm7 := 0,Rn := 19,Rt := 9,Rt2 := 8}

/-- The actual unchanged LDP X9,X8,[X19] word at offset 0x20. -/
theorem decoded : (Arm64CiliumCallerNativeCode.instruction index).decoded =
    .LDST (.Reg_pair_signed_offset fields) := by decide +kernel
private theorem unchanged : Arm64CiliumCallerNativeCode.unaffected index := by
  unfold Arm64CiliumCallerNativeCode.unaffected
  decide +kernel
private theorem ordinary : fields.Rt ≠ 31#5 ∧ fields.Rt2 ≠ 31#5 := by decide +kernel

def loaded (s : Reference.AArch64.State) (low high : BitVec 64) (readState : ArmState) : Reference.AArch64.State :=
  {s with machine := write_pc (read_pc s.machine+4#64) (write_gpr_zr 64 fields.Rt2 high (write_gpr_zr 64 fields.Rt low readState))}

def middle (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) := Read s.machine profile 8 address

def splitAfter (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) : Reference.AArch64.State :=
  loaded s (read_mem_bytes 8 address s.machine) (read_mem_bytes 8 (address+8#64) (middle s profile address))
    (Read (middle s profile address) profile 8 (address+8#64))

def singleAfter (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) : Reference.AArch64.State :=
  let value := read_mem_bytes 16 address s.machine
  loaded s (value.extractLsb' 0 64) (value.extractLsb' 64 64) (Read s.machine profile 16 address)

def after (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) : Reference.AArch64.State :=
  if profile.pairSingleAccess then singleAfter s profile address else splitAfter s profile address

def events (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) : List Reference.Event :=
  if profile.pairSingleAccess then [Arm64KernelMemcpyPairRead.observation s profile 16 address]
  else [Arm64KernelMemcpyPairRead.observation s profile 8 address,
        Arm64KernelMemcpyPairRead.observation s profile 8 (address+8#64)]

private theorem execute_split (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile) (mode : profile.pairSingleAccess = false)
    (address : BitVec 64) (low high : BitVec 64) (middle readState : ArmState)
    (base : Reference.AArch64.gpr s 19 = address)
    (readLow : MemoryMode.read .checked 8 address s.machine = .ok (low,middle))
    (readHigh : MemoryMode.read .checked 8 (address+8#64) middle = .ok (high,readState))
    (afterError : read_err readState = .None) :
    LDST.exec_reg_pair_signed_offset fields s.machine .checked = (loaded s low high readState).machine := by
  change r .ERR readState = .None at afterError
  change r (.GPR (19#5)) s.machine = address at base
  simp +decide [LDST.exec_reg_pair_signed_offset,LDST.exec_reg_pair_common,LDST.reg_pair_operation,
      LDST.reg_pair_constrain_unpredictable,fields] at ⊢
  simp +decide [read_gpr,base,profileRead,mode,readLow,readHigh,MemoryMode.finish,ldst_write,
      Bind.bind,Pure.pure,Except.bind,Except.pure,Functor.map,Except.map,loaded,fields,
      read_err,write_gpr_zr,write_gpr,r_of_w_different,afterError,BitVec.cast_eq] <;> rfl

private theorem execute_single (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile) (mode : profile.pairSingleAccess = true)
    (address : BitVec 64) (value : BitVec 128) (readState : ArmState)
    (base : Reference.AArch64.gpr s 19 = address)
    (read : MemoryMode.read .checked 16 address s.machine = .ok (value,readState))
    (afterError : read_err readState = .None) :
    LDST.exec_reg_pair_signed_offset fields s.machine .checked =
      (loaded s (value.extractLsb' 0 64) (value.extractLsb' 64 64) readState).machine := by
  change r .ERR readState = .None at afterError
  change r (.GPR (19#5)) s.machine = address at base
  simp +decide [LDST.exec_reg_pair_signed_offset,LDST.exec_reg_pair_common,LDST.reg_pair_operation,
      LDST.reg_pair_constrain_unpredictable,fields] at ⊢
  simp +decide [read_gpr,base,profileRead,mode,read,MemoryMode.finish,ldst_write,
      Bind.bind,Pure.pure,Except.bind,Except.pure,Functor.map,Except.map,loaded,fields,
      read_err,write_gpr_zr,write_gpr,r_of_w_different,afterError,BitVec.cast_eq]

private theorem native (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some (Arm64CiliumCallerNativeCode.instruction index).encoding)
    (noError : read_err s.machine = .None) (body : LDST.exec_reg_pair_signed_offset fields s.machine .checked = X) :
    stepi_checked s.machine = X := by
  have actual := (Arm64CiliumCallerNativeCode.instruction index).valid.trans (congrArg some decoded)
  simpa [stepi_checked,stepi,noError,fetched,actual,exec_inst,profileRead] using body

/-- Original16byte read permission derives both actual LDP X9,X8,[X19] access
modes, all primitive read states and the exact Reference events. -/
theorem reference_step (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile) (address : BitVec 64)
    (base : Reference.AArch64.gpr s 19 = address)
    (readable : MemoryMode.permitted profile.readable address 16 = true)
    (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some (Arm64CiliumCallerNativeCode.instruction index).encoding) :
    Reference.AArch64.step s = ⟨after s profile address,events s profile address,none⟩ := by
  have lowNZ := ordinary.1
  have highNZ := ordinary.2
  cases mode : profile.pairSingleAccess with
  | false =>
    have lowPerm : MemoryMode.permitted profile.readable address 8 = true := by
      simpa using Arm64KernelMemcpyPairRead.permitted_part profile.readable address 16 0 8 readable (by decide)
    have highPerm := Arm64KernelMemcpyPairRead.permitted_part profile.readable address 16 8 8 readable (by decide)
    have low := Arm64KernelMemcpyReadMemory.execute s.machine profile 8 address profileRead lowPerm
    have middleProfile : read_memory_profile (middle s profile address) = some profile := by
      simpa only [middle,Read,Arm64KernelMemcpyReadMemory.after,record_memory_access,read_memory_profile] using profileRead
    have high := Arm64KernelMemcpyReadMemory.execute (middle s profile address) profile 8 (address+8#64) middleProfile highPerm
    have rawError : read_err (Read (middle s profile address) profile 8 (address+8#64)) = .None :=
      (high.fields .ERR).trans ((low.fields .ERR).trans noError)
    have body := execute_split s profile profileRead mode address
      (read_mem_bytes 8 address s.machine) (read_mem_bytes 8 (address+8#64) (middle s profile address))
      (middle s profile address) (Read (middle s profile address) profile 8 (address+8#64))
      base low.checked high.checked rawError
    have native := native s profile profileRead fetched noError body
    change stepi_checked s.machine = (splitAfter s profile address).machine at native
    have error : read_err (splitAfter s profile address).machine = .None := by
      simpa [splitAfter,loaded,read_err,write_pc,write_gpr_zr,fields,
        write_gpr,r_of_w_different] using rawError
    have history : read_memory_accesses (splitAfter s profile address).machine = read_memory_accesses s.machine ++
        [Arm64KernelMemcpyReadMemory.event s.machine profile 8 address,
         Arm64KernelMemcpyReadMemory.event s.machine profile 8 (address+8#64)] := by
      simp [splitAfter,loaded,write_pc,write_gpr_zr,write_gpr,fields,
        read_memory_accesses,w,write_base_pc,write_base_gpr,Read,middle,Arm64KernelMemcpyReadMemory.after,
        Arm64KernelMemcpyReadMemory.event,record_memory_access,read_mem,List.append_assoc]
    simp only [after,events,mode,ite_false]
    simp only [Reference.AArch64.step,native,history,List.drop_left,noError,error]
    rfl
  | true =>
    have read := Arm64KernelMemcpyReadMemory.execute s.machine profile 16 address profileRead readable
    have rawError : read_err (Read s.machine profile 16 address) = .None := (read.fields .ERR).trans noError
    have body := execute_single s profile profileRead mode address
      (read_mem_bytes 16 address s.machine) (Read s.machine profile 16 address) base read.checked rawError
    have native := native s profile profileRead fetched noError body
    change stepi_checked s.machine = (singleAfter s profile address).machine at native
    have error : read_err (singleAfter s profile address).machine = .None := by
      simpa [singleAfter,loaded,read_err,write_pc,write_gpr_zr,fields,
        write_gpr,r_of_w_different] using rawError
    have history : read_memory_accesses (singleAfter s profile address).machine = read_memory_accesses s.machine ++
        [Arm64KernelMemcpyReadMemory.event s.machine profile 16 address] := by
      simp [singleAfter,loaded,write_pc,write_gpr_zr,write_gpr,fields,
        read_memory_accesses,w,write_base_pc,write_base_gpr,Read,Arm64KernelMemcpyReadMemory.after,record_memory_access]
    simp only [after,events,mode,ite_true]
    simp only [Reference.AArch64.step,native,history,List.drop_left,noError,error]
    rfl

/-- Reaching offset 0x20 in unchanged code fetches the actual word. -/
theorem at_site (origin : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64)
    (pc : Reference.AArch64.pc s = origin+BitVec.ofNat 64 (4*index.val))
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (profileRead : read_memory_profile s.machine = some profile)
    (base : Reference.AArch64.gpr s 19 = address)
    (readable : MemoryMode.permitted profile.readable address 16 = true)
    (noError : read_err s.machine = .None) :
    Reference.AArch64.step s = ⟨after s profile address,events s profile address,none⟩ := by
  apply reference_step s profile profileRead address base readable noError
  change fetch_inst (Reference.AArch64.pc s) s.machine = _
  rw [pc]
  exact code index unchanged

private theorem read_fields (s : ArmState) (profile : MemoryProfile) (bytes : Nat) (address : BitVec 64) (field : StateField) :
    r field (Read s profile bytes address) = r field s := by
  cases field <;> simp [Read,Arm64KernelMemcpyReadMemory.after,record_memory_access,r,
    read_base_gpr,read_base_sfp,read_base_pc,read_base_flag,read_base_error]

/-- Both platform access modes preserve the full physical frame; only X9, X8
and PC change. -/
theorem frame (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) :
    read_pc (after s profile address).machine = read_pc s.machine+4#64 ∧
    (after s profile address).extraFlags = s.extraFlags ∧
    (∀ field : StateField, field ≠ .PC → field ≠ .GPR fields.Rt → field ≠ .GPR fields.Rt2 →
      r field (after s profile address).machine = r field s.machine) ∧
    (after s profile address).machine.mem = s.machine.mem ∧
    (after s profile address).machine.memoryProfile = s.machine.memoryProfile ∧
    (after s profile address).machine.program = s.machine.program ∧
    (after s profile address).machine.exclusive = s.machine.exclusive ∧
    (after s profile address).machine.atomicAccesses = s.machine.atomicAccesses ∧
    (after s profile address).machine.threadPointerInputs = s.machine.threadPointerInputs := by
  have lowNZ := ordinary.1
  have highNZ := ordinary.2
  refine ⟨?_,?_,?_,?_,?_,?_,?_,?_,?_⟩
  · cases mode : profile.pairSingleAccess <;>
      simp [after,mode,singleAfter,splitAfter,loaded,
        read_pc,write_pc,write_gpr_zr,write_gpr,lowNZ,highNZ,r_of_w_same,r_of_w_different]
  · cases mode : profile.pairSingleAccess <;> simp [after,mode,singleAfter,splitAfter,loaded]
  · intro field notPC notLow notHigh
    cases mode : profile.pairSingleAccess <;>
      simp [after,mode,ite_false,ite_true,singleAfter,splitAfter,
        loaded,write_pc,write_gpr_zr,lowNZ,highNZ,write_gpr,
        r_of_w_different notPC,r_of_w_different notLow,r_of_w_different notHigh,read_fields,middle]
  all_goals
    cases mode : profile.pairSingleAccess <;>
      simp [after,mode,singleAfter,splitAfter,loaded,
        write_pc,write_gpr_zr,write_gpr,lowNZ,highNZ,w,write_base_pc,write_base_gpr,
        Read,middle,Arm64KernelMemcpyReadMemory.after,record_memory_access]

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigLdp
