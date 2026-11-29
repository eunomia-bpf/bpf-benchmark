import KProgFormal.ClightRefinement.Arm64CiliumCallerXDPPointer
import KProgFormal.ClightRefinement.Arm64KernelMemcpyPairLoadValues

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeContextPair
abbrev Read := Arm64KernelMemcpyReadMemory.after

def fields : Reg_pair_signed_offset_cls :=
  {opc := 2,V := 0,L := 1,imm7 := 0,Rt2 := 8,Rn := 19,Rt := 9}
theorem decoded : (Arm64CiliumCallerNativeCode.instruction 8).decoded =
    .LDST (.Reg_pair_signed_offset fields) := Arm64CiliumCallerXDPPointer.native_context_pair

def address (s : Reference.AArch64.State) : BitVec 64 := Reference.AArch64.gpr s 19
private def loaded (s : Reference.AArch64.State) (low high : BitVec 64) (readState : ArmState) : Reference.AArch64.State :=
  {s with machine := write_pc (read_pc s.machine+4#64) (write_gpr_zr 64 (8#5) high (write_gpr_zr 64 (9#5) low readState))}
private def middle (s : Reference.AArch64.State) (profile : MemoryProfile) : ArmState :=
  Read s.machine profile 8 (address s)
private def splitAfter (s : Reference.AArch64.State) (profile : MemoryProfile) : Reference.AArch64.State :=
  loaded s (read_mem_bytes 8 (address s) s.machine)
    (read_mem_bytes 8 (address s+8#64) (middle s profile))
    (Read (middle s profile) profile 8 (address s+8#64))
private def singleAfter (s : Reference.AArch64.State) (profile : MemoryProfile) : Reference.AArch64.State :=
  let value := read_mem_bytes 16 (address s) s.machine
  loaded s (value.extractLsb' 0 64) (value.extractLsb' 64 64) (Read s.machine profile 16 (address s))
def after (s : Reference.AArch64.State) (profile : MemoryProfile) : Reference.AArch64.State :=
  if profile.pairSingleAccess then singleAfter s profile else splitAfter s profile

def events (s : Reference.AArch64.State) (profile : MemoryProfile) : List Reference.Event :=
  Arm64KernelMemcpyPairRead.events s profile (address s)

private theorem execute_split (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile) (mode : profile.pairSingleAccess = false)
    (low high : BitVec 64) (mid last : ArmState)
    (readLow : MemoryMode.read .checked 8 (address s) s.machine = .ok (low,mid))
    (readHigh : MemoryMode.read .checked 8 (address s+8#64) mid = .ok (high,last))
    (afterError : read_err last = .None) :
    LDST.exec_reg_pair_signed_offset fields s.machine .checked = (loaded s low high last).machine := by
  change r .ERR last = .None at afterError
  change MemoryMode.read .checked 8 (r (.GPR 19#5) s.machine) s.machine = .ok (low,mid) at readLow
  change MemoryMode.read .checked 8 (r (.GPR 19#5) s.machine+8#64) mid = .ok (high,last) at readHigh
  simp +decide [LDST.exec_reg_pair_signed_offset,LDST.exec_reg_pair_common,LDST.reg_pair_operation,
    LDST.reg_pair_constrain_unpredictable,fields]
  simp +decide [read_gpr,address,Reference.AArch64.gpr,profileRead,mode,readLow,readHigh,
    MemoryMode.finish,ldst_write,Bind.bind,Pure.pure,Except.bind,Except.pure,Functor.map,Except.map,
    loaded,read_err,write_gpr_zr,write_gpr,r_of_w_different,afterError,BitVec.cast_eq]
  rfl

private theorem execute_single (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile) (mode : profile.pairSingleAccess = true)
    (value : BitVec 128) (last : ArmState)
    (read : MemoryMode.read .checked 16 (address s) s.machine = .ok (value,last))
    (afterError : read_err last = .None) :
    LDST.exec_reg_pair_signed_offset fields s.machine .checked =
      (loaded s (value.extractLsb' 0 64) (value.extractLsb' 64 64) last).machine := by
  change r .ERR last = .None at afterError
  change MemoryMode.read .checked 16 (r (.GPR 19#5) s.machine) s.machine = .ok (value,last) at read
  simp +decide [LDST.exec_reg_pair_signed_offset,LDST.exec_reg_pair_common,LDST.reg_pair_operation,
    LDST.reg_pair_constrain_unpredictable,fields]
  simp +decide [read_gpr,address,Reference.AArch64.gpr,profileRead,mode,read,
    MemoryMode.finish,ldst_write,Bind.bind,Pure.pure,Except.bind,Except.pure,Functor.map,Except.map,
    loaded,read_err,write_gpr_zr,write_gpr,r_of_w_different,afterError,BitVec.cast_eq]

private theorem checked_dispatch (machine output : ArmState) (profile : MemoryProfile)
    (profileRead : read_memory_profile machine = some profile)
    (noError : read_err machine = .None)
    (fetched : fetch_inst (read_pc machine) machine = some (Arm64CiliumCallerNativeCode.instruction 8).encoding)
    (body : LDST.exec_reg_pair_signed_offset fields machine .checked = output) :
    stepi_checked machine = output := by
  have rawDecoded := (Arm64CiliumCallerNativeCode.instruction 8).valid.trans (congrArg some decoded)
  unfold stepi_checked stepi
  rw [noError]
  dsimp only
  rw [fetched]
  dsimp only
  rw [rawDecoded]
  change exec_inst (.LDST (.Reg_pair_signed_offset fields)) machine .checked = output
  simpa [exec_inst,profileRead] using body

/-- Construct BOTH real checked pair modes from initial readable permissions.
One16-byte access or two ordered8-byte accesses retain actual initialization
and event granularity; no successful-read or final-state oracle is supplied. -/
theorem reference_step (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable (address s) 16 = true)
    (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some (Arm64CiliumCallerNativeCode.instruction 8).encoding) :
    Reference.AArch64.step s = ⟨after s profile,events s profile,none⟩ := by
  cases mode : profile.pairSingleAccess with
  | false =>
    have lowPerm : MemoryMode.permitted profile.readable (address s) 8 = true := by
      simpa using Arm64KernelMemcpyPairRead.permitted_part profile.readable (address s) 16 0 8 readable (by decide)
    have highPerm := Arm64KernelMemcpyPairRead.permitted_part profile.readable (address s) 16 8 8 readable (by decide)
    have low := Arm64KernelMemcpyReadMemory.execute s.machine profile 8 (address s) profileRead lowPerm
    have midProfile : read_memory_profile (middle s profile) = some profile := by
      simpa only [middle,Read,Arm64KernelMemcpyReadMemory.after,record_memory_access,read_memory_profile] using profileRead
    have high := Arm64KernelMemcpyReadMemory.execute (middle s profile) profile 8 (address s+8#64) midProfile highPerm
    have rawError : read_err (Read (middle s profile) profile 8 (address s+8#64)) = .None :=
      (high.fields .ERR).trans ((low.fields .ERR).trans noError)
    have actual := execute_split s profile profileRead mode _ _ _ _ low.checked high.checked rawError
    have native := checked_dispatch s.machine (splitAfter s profile).machine profile profileRead noError fetched actual
    have error : read_err (splitAfter s profile).machine = .None := by
      simpa [splitAfter,loaded,read_err,write_pc,write_gpr_zr,write_gpr,r_of_w_different] using rawError
    have history : read_memory_accesses (splitAfter s profile).machine = read_memory_accesses s.machine ++
        [Arm64KernelMemcpyReadMemory.event s.machine profile 8 (address s),
         Arm64KernelMemcpyReadMemory.event s.machine profile 8 (address s+8#64)] := by
      simp [splitAfter,loaded,write_pc,write_gpr_zr,write_gpr,read_memory_accesses,w,write_base_pc,write_base_gpr,
        Read,middle,Arm64KernelMemcpyReadMemory.after,Arm64KernelMemcpyReadMemory.event,record_memory_access,read_mem,List.append_assoc]
    simp only [after,events,Arm64KernelMemcpyPairRead.events,mode,ite_false]
    simp only [Reference.AArch64.step,native,history,List.drop_left,noError,error]
    rfl
  | true =>
    have read := Arm64KernelMemcpyReadMemory.execute s.machine profile 16 (address s) profileRead readable
    have rawError : read_err (Read s.machine profile 16 (address s)) = .None := (read.fields .ERR).trans noError
    have actual := execute_single s profile profileRead mode _ _ read.checked rawError
    have native := checked_dispatch s.machine (singleAfter s profile).machine profile profileRead noError fetched actual
    have error : read_err (singleAfter s profile).machine = .None := by
      simpa [singleAfter,loaded,read_err,write_pc,write_gpr_zr,write_gpr,r_of_w_different] using rawError
    have history : read_memory_accesses (singleAfter s profile).machine = read_memory_accesses s.machine ++
        [Arm64KernelMemcpyReadMemory.event s.machine profile 16 (address s)] := by
      simp [singleAfter,loaded,write_pc,write_gpr_zr,write_gpr,read_memory_accesses,w,write_base_pc,write_base_gpr,
        Read,Arm64KernelMemcpyReadMemory.after,record_memory_access]
    simp only [after,events,Arm64KernelMemcpyPairRead.events,mode,ite_true]
    simp only [Reference.AArch64.step,native,history,List.drop_left,noError,error]
    rfl

/-- Initial actual loaded-code binding for object offset0x20, without a
nonwrapping assumption or a fabricated physical helper target. -/
theorem fetched (origin : BitVec 64) (s : Reference.AArch64.State)
    (pc : Reference.AArch64.pc s = origin+32#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine) :
    fetch_inst (read_pc s.machine) s.machine = some (Arm64CiliumCallerNativeCode.instruction 8).encoding := by
  have actual := code 8 (by unfold Arm64CiliumCallerNativeCode.unaffected;decide)
  change fetch_inst (Reference.AArch64.pc s) s.machine = _
  rw [pc]
  exact actual

theorem at_context (origin : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (pc : Reference.AArch64.pc s = origin+32#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable (address s) 16 = true)
    (noError : read_err s.machine = .None) :
    Reference.AArch64.step s = ⟨after s profile,events s profile,none⟩ :=
  reference_step s profile profileRead readable noError (fetched origin s pc code)

private theorem read_fields (s : ArmState) (profile : MemoryProfile) (bytes : Nat) (address : BitVec 64) (field : StateField) :
    r field (Read s profile bytes address) = r field s := by
  cases field <;> simp [Read,Arm64KernelMemcpyReadMemory.after,record_memory_access,r,
    read_base_gpr,read_base_sfp,read_base_pc,read_base_flag,read_base_error]

/-- Preserve all physical memory/profile/program/monitor/history metadata
other than the real access log; only actual GPR9,GPR8 and PC fields change. -/
theorem frame (s : Reference.AArch64.State) (profile : MemoryProfile) :
    read_pc (after s profile).machine = read_pc s.machine+4#64 ∧
    (after s profile).extraFlags = s.extraFlags ∧
    (∀ field : StateField,field ≠ .PC → field ≠ .GPR (9#5) → field ≠ .GPR (8#5) →
      r field (after s profile).machine = r field s.machine) ∧
    (after s profile).machine.mem = s.machine.mem ∧
    (after s profile).machine.memoryProfile = s.machine.memoryProfile ∧
    (after s profile).machine.program = s.machine.program ∧
    (after s profile).machine.exclusive = s.machine.exclusive ∧
    (after s profile).machine.atomicAccesses = s.machine.atomicAccesses ∧
    (after s profile).machine.threadPointerInputs = s.machine.threadPointerInputs := by
  refine ⟨?_,?_,?_,?_,?_,?_,?_,?_,?_⟩
  · cases mode : profile.pairSingleAccess <;>
      simp [after,mode,singleAfter,splitAfter,loaded,read_pc,write_pc,write_gpr_zr,write_gpr,r_of_w_same,r_of_w_different]
  · cases mode : profile.pairSingleAccess <;> simp [after,mode,singleAfter,splitAfter,loaded]
  · intro field notPC notLow notHigh
    cases mode : profile.pairSingleAccess <;>
      simp [after,mode,ite_false,ite_true,singleAfter,splitAfter,loaded,write_pc,write_gpr_zr,write_gpr,
        r_of_w_different notPC,r_of_w_different notLow,r_of_w_different notHigh,read_fields,middle]
  all_goals
    cases mode : profile.pairSingleAccess <;>
      simp [after,mode,singleAfter,splitAfter,loaded,write_pc,write_gpr_zr,write_gpr,w,write_base_pc,write_base_gpr,
        Read,middle,Arm64KernelMemcpyReadMemory.after,record_memory_access]

/-- The SAME original two64-bit memory words reach R9/R8 in BOTH real pair
modes. The imported half theorem includes wrapping addresses and arbitrary data. -/
theorem values (s : Reference.AArch64.State) (profile : MemoryProfile) :
    Reference.AArch64.gpr (after s profile) 9 = read_mem_bytes 8 (address s) s.machine ∧
    Reference.AArch64.gpr (after s profile) 8 = read_mem_bytes 8 (address s+8#64) s.machine := by
  change r (.GPR 9#5) (after s profile).machine = _ ∧ r (.GPR 8#5) (after s profile).machine = _
  have low : (read_mem_bytes 16 (address s) s.machine).extractLsb' 0 64 = read_mem_bytes 8 (address s) s.machine := by
    simpa using Arm64KernelMemcpyPairLoadValues.half s.machine (address s) 0
  have high : (read_mem_bytes 16 (address s) s.machine).extractLsb' 64 64 = read_mem_bytes 8 (address s+8#64) s.machine := by
    simpa using Arm64KernelMemcpyPairLoadValues.half s.machine (address s) 1
  have keep : read_mem_bytes 8 (address s+8#64) (middle s profile) = read_mem_bytes 8 (address s+8#64) s.machine :=
    Arm64KernelMemcpyReadMemory.bytes_same s.machine _ rfl 8 (address s+8#64)
  cases mode : profile.pairSingleAccess <;>
    simp +decide [after,mode,singleAfter,splitAfter,loaded,Reference.AArch64.gpr,write_pc,write_gpr_zr,write_gpr,
      r_of_w_same,r_of_w_different,low,high,keep]

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeContextPair
