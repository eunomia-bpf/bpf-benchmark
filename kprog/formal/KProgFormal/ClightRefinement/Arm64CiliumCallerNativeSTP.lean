import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeFirstSTR
import KProgFormal.ClightRefinement.Arm64KernelMemcpyPairWrite

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeSTP
abbrev Write := Arm64KernelMemcpyWriteMemory.after
abbrev Updated := Arm64KernelMemcpyWriteMemory.updated
abbrev WriteEvent := Arm64KernelMemcpyWriteMemory.event

/-- Retained caller word1, the stack spill immediately after its first STR. -/
def fields : Reg_pair_signed_offset_cls :=
  {opc := 2,V := 0,L := 0,imm7 := 2,Rt2 := 19,Rn := 31,Rt := 20}
theorem decoded : (Arm64CiliumCallerNativeCode.instruction 1).decoded =
    .LDST (.Reg_pair_signed_offset fields) := by decide +kernel

def address (s : Reference.AArch64.State) : BitVec 64 := Reference.AArch64.sp s+16#64
def low (s : Reference.AArch64.State) := Reference.AArch64.gpr s 20
def high (s : Reference.AArch64.State) := Reference.AArch64.gpr s 19
def middle (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) :=
  Write s.machine profile 8 address (low s)
def splitWritten (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) :=
  Write (middle s profile address) (Updated profile 8 address) 8 (address+8#64) (high s)
def singleWritten (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) :=
  Write s.machine profile 16 address (high s ++ low s)
def written (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) :=
  if profile.pairSingleAccess then singleWritten s profile address else splitWritten s profile address
def advance (s : Reference.AArch64.State) (written : ArmState) : Reference.AArch64.State :=
  {s with machine := write_pc (read_pc s.machine+4#64) written}
def after (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) :=
  advance s (written s profile address)
def finalProfile (profile : MemoryProfile) (address : BitVec 64) :=
  if profile.pairSingleAccess then Updated profile 16 address else Updated (Updated profile 8 address) 8 (address+8#64)
def nativeEvents (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) :=
  if profile.pairSingleAccess then [WriteEvent 16 address (high s ++ low s)]
  else [WriteEvent 8 address (low s),WriteEvent 8 (address+8#64) (high s)]
def observation (bytes : Nat) (address : BitVec 64) (value : BitVec (bytes*8)) : Reference.Event :=
  .memory .write address ((List.range bytes).map (fun j => value.extractLsb' (j*8) 8)) true
def events (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) : List Reference.Event :=
  if profile.pairSingleAccess then [observation 16 address (high s ++ low s)]
  else [observation 8 address (low s),observation 8 (address+8#64) (high s)]

private theorem execute_split (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile) (mode : profile.pairSingleAccess = false)
    (address : BitVec 64) (middle written : ArmState)
    (base : Reference.AArch64.sp s+16#64 = address)
    (aligned : MemoryMode.spAligned .checked s.machine)
    (writeLow : MemoryMode.write .checked 8 address (low s) s.machine = .ok middle)
    (writeHigh : MemoryMode.write .checked 8 (address+8#64) (high s) middle = .ok written)
    (afterError : read_err written = .None) :
    LDST.exec_reg_pair_signed_offset fields s.machine .checked = (advance s written).machine := by
  change r .ERR written = .None at afterError
  change r (.GPR 31#5) s.machine+16#64 = address at base
  change MemoryMode.write .checked 8 address (r (.GPR 20#5) s.machine) s.machine = .ok middle at writeLow
  change MemoryMode.write .checked 8 (address+8#64) (r (.GPR 19#5) s.machine) middle = .ok written at writeHigh
  simp +decide [LDST.exec_reg_pair_signed_offset,LDST.exec_reg_pair_common,LDST.reg_pair_operation,
    LDST.reg_pair_constrain_unpredictable,fields]
  simp +decide [read_gpr,read_gpr_zr,base,aligned,profileRead,mode,writeLow,writeHigh,MemoryMode.finish,ldst_read,
    Bind.bind,Pure.pure,Except.bind,Except.pure,advance,read_err,BitVec.cast,afterError]

private theorem execute_single (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile) (mode : profile.pairSingleAccess = true)
    (address : BitVec 64) (written : ArmState)
    (base : Reference.AArch64.sp s+16#64 = address)
    (aligned : MemoryMode.spAligned .checked s.machine)
    (write : MemoryMode.write .checked 16 address (high s ++ low s) s.machine = .ok written)
    (afterError : read_err written = .None) :
    LDST.exec_reg_pair_signed_offset fields s.machine .checked = (advance s written).machine := by
  change r .ERR written = .None at afterError
  change r (.GPR 31#5) s.machine+16#64 = address at base
  change MemoryMode.write .checked 16 address (r (.GPR 19#5) s.machine ++ r (.GPR 20#5) s.machine)
    s.machine = .ok written at write
  simp +decide [LDST.exec_reg_pair_signed_offset,LDST.exec_reg_pair_common,LDST.reg_pair_operation,
    LDST.reg_pair_constrain_unpredictable,fields]
  simp +decide [read_gpr,read_gpr_zr,base,aligned,profileRead,mode,write,MemoryMode.finish,ldst_read,
    Bind.bind,Pure.pure,Except.bind,Except.pure,advance,read_err,BitVec.cast,afterError]
  erw [write]
  simp only [afterError,ite_true]

private theorem checked_dispatch (machine output : ArmState) (profile : MemoryProfile)
    (profileRead : read_memory_profile machine = some profile) (noError : read_err machine = .None)
    (fetched : fetch_inst (read_pc machine) machine = some (Arm64CiliumCallerNativeCode.instruction 1).encoding)
    (body : LDST.exec_reg_pair_signed_offset fields machine .checked = output) :
    stepi_checked machine = output := by
  have rawDecoded := (Arm64CiliumCallerNativeCode.instruction 1).valid.trans (congrArg some decoded)
  unfold stepi_checked stepi
  rw [noError]
  dsimp only
  rw [fetched]
  dsimp only
  rw [rawDecoded]
  change exec_inst (.LDST (.Reg_pair_signed_offset fields)) machine .checked = output
  simpa [exec_inst,profileRead] using body

structure Effects (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) : Prop where
  native : stepi_checked s.machine = (after s profile address).machine
  fields : ∀ field : StateField, r field (written s profile address) = r field s.machine
  profileAfter : read_memory_profile (written s profile address) = some (finalProfile profile address)
  history : read_memory_accesses (written s profile address) = read_memory_accesses s.machine ++ nativeEvents s profile address
  program : (written s profile address).program = s.machine.program
  exclusive : (written s profile address).exclusive = s.machine.exclusive
  atomic : (written s profile address).atomicAccesses = s.machine.atomicAccesses
  thread : (written s profile address).threadPointerInputs = s.machine.threadPointerInputs

/-- One original16byte writable range supplies every actual STP primitive
write, intermediate initialized profile and error result in either mode. -/
theorem effects (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile) (address : BitVec 64)
    (base : Reference.AArch64.sp s+16#64 = address)
    (writable : MemoryMode.permitted profile.writable address 16 = true)
    (aligned : MemoryMode.spAligned .checked s.machine)
    (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some (Arm64CiliumCallerNativeCode.instruction 1).encoding) :
    Effects s profile address := by
  cases mode : profile.pairSingleAccess with
  | false =>
    have lowPerm : MemoryMode.permitted profile.writable address 8 = true := by
      simpa using Arm64KernelMemcpyPairRead.permitted_part profile.writable address 16 0 8 writable (by decide)
    have highPerm := Arm64KernelMemcpyPairRead.permitted_part profile.writable address 16 8 8 writable (by decide)
    have first := Arm64KernelMemcpyWriteMemory.execute s.machine profile 8 address (low s) profileRead lowPerm
    have second := Arm64KernelMemcpyWriteMemory.execute (middle s profile address) (Updated profile 8 address)
      8 (address+8#64) (high s) first.profileAfter highPerm
    have rawError : read_err (splitWritten s profile address) = .None :=
      (second.fields .ERR).trans ((first.fields .ERR).trans noError)
    have body := execute_split s profile profileRead mode address
      (middle s profile address) (splitWritten s profile address) base aligned first.checked second.checked rawError
    have native := checked_dispatch s.machine (advance s (splitWritten s profile address)).machine profile profileRead noError fetched body
    refine ⟨?_,?_,?_,?_,?_,?_,?_,?_⟩
    · simpa only [splitWritten,singleWritten,Write,Updated,WriteEvent,after,written,mode,Bool.false_eq_true,ite_false] using native
    · intro field
      simpa only [splitWritten,singleWritten,Write,Updated,WriteEvent,written,mode,Bool.false_eq_true,ite_false] using (second.fields field).trans (first.fields field)
    · simpa only [splitWritten,singleWritten,Write,Updated,WriteEvent,written,finalProfile,mode,Bool.false_eq_true,ite_false] using second.profileAfter
    · simpa only [splitWritten,singleWritten,Write,Updated,WriteEvent,written,nativeEvents,mode,Bool.false_eq_true,ite_false,List.append_assoc,List.cons_append,List.nil_append] using second.history.trans
        (congrArg (fun xs => xs ++ [WriteEvent 8 (address+8#64) (high s)]) first.history)
    · simpa only [splitWritten,singleWritten,Write,Updated,WriteEvent,written,mode,Bool.false_eq_true,ite_false] using second.program.trans first.program
    · simpa only [splitWritten,singleWritten,Write,Updated,WriteEvent,written,mode,Bool.false_eq_true,ite_false] using second.exclusive.trans first.exclusive
    · simpa only [splitWritten,singleWritten,Write,Updated,WriteEvent,written,mode,Bool.false_eq_true,ite_false] using second.atomic.trans first.atomic
    · simpa only [splitWritten,singleWritten,Write,Updated,WriteEvent,written,mode,Bool.false_eq_true,ite_false] using second.thread.trans first.thread
  | true =>
    have store := Arm64KernelMemcpyWriteMemory.execute s.machine profile 16 address (high s ++ low s) profileRead writable
    have rawError : read_err (singleWritten s profile address) = .None := (store.fields .ERR).trans noError
    have body := execute_single s profile profileRead mode address
      (singleWritten s profile address) base aligned store.checked rawError
    have native := checked_dispatch s.machine (advance s (singleWritten s profile address)).machine profile profileRead noError fetched body
    refine ⟨?_,?_,?_,?_,?_,?_,?_,?_⟩
    · simpa only [splitWritten,singleWritten,Write,Updated,WriteEvent,after,written,mode,ite_true] using native
    · simpa only [splitWritten,singleWritten,Write,Updated,WriteEvent,written,mode,ite_true] using store.fields
    · simpa only [splitWritten,singleWritten,Write,Updated,WriteEvent,written,finalProfile,mode,ite_true] using store.profileAfter
    · simpa only [splitWritten,singleWritten,Write,Updated,WriteEvent,written,nativeEvents,mode,ite_true] using store.history
    · simpa only [splitWritten,singleWritten,Write,Updated,WriteEvent,written,mode,ite_true] using store.program
    · simpa only [splitWritten,singleWritten,Write,Updated,WriteEvent,written,mode,ite_true] using store.exclusive
    · simpa only [splitWritten,singleWritten,Write,Updated,WriteEvent,written,mode,ite_true] using store.atomic
    · simpa only [splitWritten,singleWritten,Write,Updated,WriteEvent,written,mode,ite_true] using store.thread

/-- The actual Reference transition exposes exactly the newly written
bytes, with true initialization and the platform's real pair granularity. -/
theorem reference_step (s : Reference.AArch64.State) (profile : MemoryProfile)
    (address : BitVec 64) (noError : read_err s.machine = .None) (actual : Effects s profile address) :
    Reference.AArch64.step s = ⟨after s profile address,events s profile address,none⟩ := by
  have error : read_err (after s profile address).machine = .None := by
    simpa [after,advance,read_err,write_pc,r_of_w_different] using (actual.fields .ERR).trans noError
  have history : read_memory_accesses (after s profile address).machine = read_memory_accesses s.machine ++ nativeEvents s profile address := by
    simpa [after,advance,write_pc,w,write_base_pc,read_memory_accesses] using actual.history
  simp only [Reference.AArch64.step,actual.native,history,List.drop_left,noError,error]
  cases mode : profile.pairSingleAccess <;>
    simp only [nativeEvents,events,mode] <;> rfl

/-- Original physical permissions derive the same complete Reference step. -/
theorem execute (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile) (address : BitVec 64)
    (base : Reference.AArch64.sp s+16#64 = address)
    (writable : MemoryMode.permitted profile.writable address 16 = true)
    (aligned : MemoryMode.spAligned .checked s.machine)
    (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some (Arm64CiliumCallerNativeCode.instruction 1).encoding) :
    Reference.AArch64.step s = ⟨after s profile address,events s profile address,none⟩ := by
  exact reference_step s profile address noError (effects s profile profileRead address base writable aligned noError fetched)

/-- The actual initialized output profile retains the same access rights
and pair-access mode for the following real STP. -/
theorem permissions (profile : MemoryProfile) (address : BitVec 64) :
    (finalProfile profile address).readable = profile.readable ∧
    (finalProfile profile address).writable = profile.writable ∧
    (finalProfile profile address).pairSingleAccess = profile.pairSingleAccess := by
  cases mode : profile.pairSingleAccess <;> simp [finalProfile,mode,Updated,Arm64KernelMemcpyWriteMemory.updated]

/-- The SAME permission-derived store effects retain every register and
environment field while advancing PC and updating the real memory profile. -/
theorem frame (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64)
    (actual : Effects s profile address) :
    read_pc (after s profile address).machine = read_pc s.machine+4#64 ∧
    (after s profile address).extraFlags = s.extraFlags ∧
    (∀ field : StateField, field ≠ .PC → r field (after s profile address).machine = r field s.machine) ∧
    read_memory_profile (after s profile address).machine = some (finalProfile profile address) ∧
    (after s profile address).machine.program = s.machine.program ∧
    (after s profile address).machine.exclusive = s.machine.exclusive ∧
    (after s profile address).machine.atomicAccesses = s.machine.atomicAccesses ∧
    (after s profile address).machine.threadPointerInputs = s.machine.threadPointerInputs := by
  refine ⟨?_,rfl,?_,?_,?_,?_,?_,?_⟩
  · simp [after,advance,read_pc,write_pc,r_of_w_same]
  · intro field notPC
    simpa only [after,advance,write_pc,r_of_w_different notPC] using actual.fields field
  · simpa [after,advance,write_pc,w,write_base_pc,read_memory_profile] using actual.profileAfter
  · simpa [after,advance,write_pc,w,write_base_pc] using actual.program
  · simpa [after,advance,write_pc,w,write_base_pc] using actual.exclusive
  · simpa [after,advance,write_pc,w,write_base_pc] using actual.atomic
  · simpa [after,advance,write_pc,w,write_base_pc] using actual.thread

/-- Fetch the same unchanged object word at its loaded prologue PC. -/
theorem fetched (origin : BitVec 64) (s : Reference.AArch64.State)
    (pc : Reference.AArch64.pc s = origin+4#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine) :
    fetch_inst (read_pc s.machine) s.machine = some (Arm64CiliumCallerNativeCode.instruction 1).encoding := by
  change fetch_inst (Reference.AArch64.pc s) s.machine = _
  rw [pc]
  exact code 1 (by unfold Arm64CiliumCallerNativeCode.unaffected;decide)

theorem at_site (origin : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (pc : Reference.AArch64.pc s = origin+4#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (address s) 16 = true)
    (aligned : MemoryMode.spAligned .checked s.machine) (noError : read_err s.machine = .None) :
    Reference.AArch64.step s = ⟨after s profile (address s),events s profile (address s),none⟩ :=
  execute s profile profileRead (address s) rfl writable aligned noError (fetched origin s pc code)

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeSTP
