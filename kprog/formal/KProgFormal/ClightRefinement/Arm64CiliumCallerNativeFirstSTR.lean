import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeCode
import KProgFormal.ClightRefinement.Arm64ByteStoreNative

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeFirstSTR

/-- The actual relocation-free first instruction of cil_xdp_entry. -/
def fields : Reg_imm_pre_indexed_cls :=
  { size := 3, V := 0, opc := 0, imm9 := 480, Rn := 31, Rt := 30 }
theorem decoded : (Arm64CiliumCallerNativeCode.instruction 0).decoded =
    .LDST (.Reg_imm_pre_indexed fields) := by decide +kernel

def address (s : Reference.AArch64.State) : BitVec 64 := Reference.AArch64.sp s + (-32#64)
def data (s : Reference.AArch64.State) : List (BitVec 8) :=
  (List.range 8).map (fun i => BitVec.extractLsb' (i*8) 8 (Reference.AArch64.gpr s 30))
def event (s : Reference.AArch64.State) : MemoryAccessEvent := .memory .write (address s) (data s) true
def observation (s : Reference.AArch64.State) : Reference.Event := .memory .write (address s) (data s) true

def afterProfile (s : Reference.AArch64.State) (profile : MemoryProfile) : MemoryProfile :=
  { profile with initialized := fun a =>
      if (a-address s).toNat < 8 then true else profile.initialized a }
private def writtenBody (s : Reference.AArch64.State) (profile : MemoryProfile) : ArmState :=
  record_memory_access (event s)
    (write_memory_profile (some (afterProfile s profile))
      (write_mem_bytes 8 (address s) (Reference.AArch64.gpr s 30) s.machine))
/-- A checked value certificate prevents kernel conversion from expanding the
concrete eight-byte update through every subsequent register projection. -/
private opaque writtenPacked (s : Reference.AArch64.State) (profile : MemoryProfile) :
    { machine : ArmState // machine = writtenBody s profile } :=
  ⟨writtenBody s profile,rfl⟩
def written (s : Reference.AArch64.State) (profile : MemoryProfile) : ArmState :=
  (writtenPacked s profile).val
private theorem written_equation (s : Reference.AArch64.State) (profile : MemoryProfile) :
    written s profile = writtenBody s profile := (writtenPacked s profile).property
def after (s : Reference.AArch64.State) (profile : MemoryProfile) : Reference.AArch64.State :=
  { s with machine := (write_pc (read_pc s.machine + 4#64)
      (write_gpr 64 31 (address s) (written s profile))) }

/-- Admission uses current byte permissions; the successful checked write is
constructed by the imported memory operation, not supplied as an oracle. -/
theorem write (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (address s) 8 = true) :
    MemoryMode.write .checked 8 (address s) (Reference.AArch64.gpr s 30) s.machine =
      .ok (written s profile) := by
  simp only [MemoryMode.write,profileRead,writable,ite_true]
  rw [written_equation]
  unfold writtenBody
  rfl

private theorem record_fields (s : ArmState) (e : MemoryAccessEvent) (field : StateField) :
    r field (record_memory_access e s) = r field s := by
  cases field <;> simp only [r,record_memory_access,write_memory_profile,
    read_base_gpr,read_base_sfp,read_base_pc,read_base_flag,read_base_error]
private theorem profile_fields (s : ArmState) (p : Option MemoryProfile) (field : StateField) :
    r field (write_memory_profile p s) = r field s := by
  cases field <;> simp only [r,record_memory_access,write_memory_profile,
    read_base_gpr,read_base_sfp,read_base_pc,read_base_flag,read_base_error]
private theorem written_fields (s : Reference.AArch64.State) (profile : MemoryProfile) (field : StateField) :
    r field (written s profile) = r field s.machine := by
  rw [written_equation,writtenBody,record_fields,profile_fields,r_of_write_mem_bytes]

private theorem after_fields (s : Reference.AArch64.State) (profile : MemoryProfile) (field : StateField)
    (notPC : field ≠ .PC) (notSP : field ≠ .GPR 31) :
    r field (after s profile).machine = r field s.machine := by
  simp only [after,write_pc,write_gpr,BitVec.setWidth_eq]
  rw [r_of_w_different notPC,r_of_w_different notSP,written_fields]

private theorem error (s : Reference.AArch64.State) (profile : MemoryProfile)
    (noError : read_err s.machine = .None) : read_err (after s profile).machine = .None := by
  change r .ERR (after s profile).machine = .None
  rw [after_fields s profile .ERR (by decide) (by decide)]
  exact noError

private def common : LDST.Reg_imm_cls :=
  { size := 3, opc := 0, Rn := 31, Rt := 30, SIMD? := false,
    wback := true, postindex := false, imm := .inr 480 }
private theorem pre_common (machine : ArmState) :
    LDST.exec_reg_imm_pre_indexed fields machine .checked =
      LDST.exec_reg_imm_common_offset common s!"{fields}" (-32#64) machine .checked := by
  rfl

private theorem operation (machine next : ArmState) (text : String)
    (aligned : MemoryMode.spAligned .checked machine)
    (stored : MemoryMode.write .checked 8 (r (.GPR (31#5)) machine + (-32#64))
      (r (.GPR (30#5)) machine) machine = .ok next) :
    LDST.reg_imm_operation text (0#1) true false false 64 (some 64) (31#5) (30#5)
      (-32#64) machine (by decide) false .checked =
      write_gpr 64 (31#5) (r (.GPR (31#5)) machine + (-32#64)) next := by
  have spRead : read_gpr 64 (31#5) machine = r (.GPR (31#5)) machine := by
    exact BitVec.setWidth_eq _
  have lrRead : ldst_read false 64 (30#5) machine = r (.GPR (30#5)) machine := by
    change read_gpr_zr 64 (30#5) machine = _
    unfold read_gpr_zr
    rw [if_pos (by decide)]
    exact BitVec.setWidth_eq _
  unfold LDST.reg_imm_operation
  have safe : ¬ ((31#5) = (31#5) ∧ ¬ MemoryMode.spAligned .checked machine) := by
    intro bad
    exact bad.2 aligned
  rw [if_neg safe,spRead,lrRead]
  change MemoryMode.finish (do
    let current ← MemoryMode.write .checked 8 (r (.GPR (31#5)) machine + (-32#64))
      (r (.GPR (30#5)) machine) machine
    pure (write_gpr 64 (31#5) (r (.GPR (31#5)) machine + (-32#64)) current)) = _
  rw [stored]
  rfl


private theorem execute_written (s : Reference.AArch64.State) (next : ArmState)
    (aligned : MemoryMode.spAligned .checked s.machine)
    (stored : MemoryMode.write .checked 8 (address s) (Reference.AArch64.gpr s 30) s.machine = .ok next)
    (noError : read_err next = .None) :
    LDST.exec_reg_imm_pre_indexed fields s.machine .checked =
      write_pc (read_pc s.machine + 4#64) (write_gpr 64 31 (address s) next) := by
  have sourceReg : BitVec.ofNat 5 ((30 : Fin 31).val) = (30#5) := by decide
  have spReg : (31 : BitVec 5) = (31#5) := by decide
  have addressRaw : address s = r (.GPR (31#5)) s.machine + (-32#64) := by
    unfold address Reference.AArch64.sp
    rw [spReg]
  have dataRaw : Reference.AArch64.gpr s 30 = r (.GPR (30#5)) s.machine := by
    unfold Reference.AArch64.gpr
    rw [sourceReg]
  have storedRaw := stored
  rw [addressRaw,dataRaw] at storedRaw
  have noBack : read_err (write_gpr 64 (31#5) (r (.GPR (31#5)) s.machine + (-32#64)) next) = .None := by
    change r .ERR (w (.GPR (31#5)) _ next) = .None
    rw [r_of_w_different (by decide)]
    exact noError
  rw [pre_common]
  change (let current := (LDST.reg_imm_operation s!"{fields}" (0#1) true false false
      64 (some 64) (31#5) (30#5) (-32#64) s.machine (by decide) false .checked);
    if read_err current = .None then write_pc (read_pc s.machine + 4#64) current else current) = _
  rw [operation s.machine next _ aligned storedRaw]
  dsimp only
  rw [noBack,if_pos rfl]
  rw [addressRaw,spReg]

/-- Execute the actual LNSym pre-indexed STR, including checked admission,
SP alignment, writeback and the real memory-access history. -/
theorem execute (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (address s) 8 = true)
    (aligned : MemoryMode.spAligned .checked s.machine)
    (noError : read_err s.machine = .None) :
    LDST.exec_reg_imm_pre_indexed fields s.machine .checked = (after s profile).machine := by
  have noWritten : read_err (written s profile) = .None := by
    change r .ERR (written s profile) = .None
    rw [written_fields]
    exact noError
  exact execute_written s (written s profile) aligned (write s profile profileRead writable) noWritten

/-- Fetch the same retained object word at its actual loaded entry PC. -/
theorem fetched (origin : BitVec 64) (s : Reference.AArch64.State)
    (pc : Reference.AArch64.pc s = origin)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine) :
    fetch_inst (read_pc s.machine) s.machine =
      some (Arm64CiliumCallerNativeCode.instruction 0).encoding := by
  have h := code 0 (by unfold Arm64CiliumCallerNativeCode.unaffected;decide)
  change fetch_inst (Reference.AArch64.pc s) s.machine = _
  rw [pc]
  change fetch_inst (origin + (0#64)) s.machine = some (Arm64CiliumCallerNativeCode.word 0) at h
  change fetch_inst origin s.machine = some (Arm64CiliumCallerNativeCode.word 0)
  simpa only [BitVec.add_zero] using h


private theorem checked_dispatch (machine output : ArmState) (profile : MemoryProfile)
    (profileRead : read_memory_profile machine = some profile)
    (noError : read_err machine = .None)
    (fetched : fetch_inst (read_pc machine) machine =
      some (Arm64CiliumCallerNativeCode.instruction 0).encoding)
    (body : LDST.exec_reg_imm_pre_indexed fields machine .checked = output) :
    stepi_checked machine = output := by
  have rawDecoded := (Arm64CiliumCallerNativeCode.instruction 0).valid.trans (congrArg some decoded)
  unfold stepi_checked stepi
  rw [noError]
  dsimp only
  rw [fetched]
  dsimp only
  rw [rawDecoded]
  change exec_inst (.LDST (.Reg_imm_pre_indexed fields)) machine .checked = output
  simpa [exec_inst,profileRead] using body

private structure Info where
  program : _root_.Program
  exclusive : ExclusiveState
  atomic : List AtomicAccess
  thread : Option ThreadPointerInputs
  history : List MemoryAccessEvent
@[irreducible] private def info (machine : ArmState) : Info :=
  ⟨machine.program,machine.exclusive,machine.atomicAccesses,machine.threadPointerInputs,machine.memoryAccesses⟩
private theorem info_mem (a : BitVec 64) (v : BitVec 8) (machine : ArmState) :
    info (write_mem a v machine) = info machine := by
  unfold info write_mem
  rfl
private theorem info_bytes (n : Nat) (a : BitVec 64) (v : BitVec (n*8)) (machine : ArmState) :
    info (write_mem_bytes n a v machine) = info machine := by
  induction n generalizing a machine with
  | zero => rfl
  | succ n ih =>
    exact (ih (a+1#64) ((v >>> 8).setWidth (n*8))
      (write_mem a (BitVec.extractLsb' 0 8 v) machine)).trans (info_mem a _ machine)
private theorem info_profile (p : Option MemoryProfile) (machine : ArmState) :
    info (write_memory_profile p machine) = info machine := by
  unfold info write_memory_profile
  rfl
private theorem info_record (e : MemoryAccessEvent) (machine : ArmState) :
    info (record_memory_access e machine) = {info machine with history := (info machine).history ++ [e]} := by
  unfold info record_memory_access
  rfl
private theorem info_w (field : StateField) (v : state_value field) (machine : ArmState) :
    info (w field v machine) = info machine := by
  cases field <;> unfold info w <;> rfl
private theorem info_written (s : Reference.AArch64.State) (p : MemoryProfile) :
    info (written s p) = {info s.machine with history := (info s.machine).history ++ [event s]} := by
  rw [written_equation,writtenBody,info_record]
  simp only [info_profile,info_bytes]
private theorem info_after (s : Reference.AArch64.State) (p : MemoryProfile) :
    info (after s p).machine = {info s.machine with history := (info s.machine).history ++ [event s]} := by
  rw [after,write_pc,info_w,write_gpr,info_w,info_written]
private theorem info_program (machine : ArmState) : (info machine).program = machine.program := by
  unfold info
  rfl
private theorem info_exclusive (machine : ArmState) : (info machine).exclusive = machine.exclusive := by
  unfold info
  rfl
private theorem info_atomic (machine : ArmState) : (info machine).atomic = machine.atomicAccesses := by
  unfold info
  rfl
private theorem info_thread (machine : ArmState) : (info machine).thread = machine.threadPointerInputs := by
  unfold info
  rfl
private theorem info_history (machine : ArmState) : (info machine).history = read_memory_accesses machine := by
  unfold info read_memory_accesses
  rfl
private theorem after_history (s : Reference.AArch64.State) (p : MemoryProfile) :
    read_memory_accesses (after s p).machine = read_memory_accesses s.machine ++ [event s] := by
  simpa only [info_history] using congrArg Info.history (info_after s p)
private theorem after_metadata (s : Reference.AArch64.State) (p : MemoryProfile) :
    (after s p).machine.program = s.machine.program ∧
    (after s p).machine.exclusive = s.machine.exclusive ∧
    (after s p).machine.atomicAccesses = s.machine.atomicAccesses ∧
    (after s p).machine.threadPointerInputs = s.machine.threadPointerInputs := by
  refine ⟨?_,?_,?_,?_⟩
  · simpa only [info_program] using congrArg Info.program (info_after s p)
  · simpa only [info_exclusive] using congrArg Info.exclusive (info_after s p)
  · simpa only [info_atomic] using congrArg Info.atomic (info_after s p)
  · simpa only [info_thread] using congrArg Info.thread (info_after s p)
private theorem transition (s : Reference.AArch64.State) (output : ArmState)
    (a : BitVec 64) (bytes : List (BitVec 8))
    (native : stepi_checked s.machine = output) (beforeError : read_err s.machine = .None)
    (afterError : read_err output = .None)
    (history : read_memory_accesses output = read_memory_accesses s.machine ++ [.memory .write a bytes true]) :
    Reference.AArch64.step s = ⟨{s with machine := output},[.memory .write a bytes true],none⟩ := by
  simp only [Reference.AArch64.step,native,history,List.drop_left,beforeError,afterError]
  rfl

theorem reference_step (s : Reference.AArch64.State) (profile : MemoryProfile)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (address s) 8 = true)
    (aligned : MemoryMode.spAligned .checked s.machine)
    (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine =
      some (Arm64CiliumCallerNativeCode.instruction 0).encoding) :
    Reference.AArch64.step s = ⟨after s profile,[observation s],none⟩ := by
  have native := checked_dispatch s.machine (after s profile).machine profile profileRead noError fetched
    (execute s profile profileRead writable aligned noError)
  change Reference.AArch64.step s =
    ⟨{s with machine := (after s profile).machine},[.memory .write (address s) (data s) true],none⟩
  exact transition s (after s profile).machine (address s) (data s) native noError
    (error s profile noError) (after_history s profile)

private theorem not_sp (i : Fin 31) : BitVec.ofNat 5 i.val ≠ (31#5) := by
  intro same
  have numbers := congrArg BitVec.toNat same
  change i.val % 32 = 31 at numbers
  have small : i.val < 32 := Nat.lt_trans i.isLt (by decide)
  rw [Nat.mod_eq_of_lt small] at numbers
  exact (Nat.ne_of_lt i.isLt) numbers

private theorem after_sp (s : Reference.AArch64.State) (p : MemoryProfile) :
    Reference.AArch64.sp (after s p) = address s := by
  unfold Reference.AArch64.sp after
  rw [write_pc,r_of_w_different (by decide),write_gpr,r_of_w_same]
  exact BitVec.setWidth_eq _
private theorem after_pc (s : Reference.AArch64.State) (p : MemoryProfile) :
    Reference.AArch64.pc (after s p) = Reference.AArch64.pc s + 4#64 := by
  change r .PC (w .PC _ _) = _
  exact r_of_w_same
private theorem after_gpr (s : Reference.AArch64.State) (p : MemoryProfile) (i : Fin 31) :
    Reference.AArch64.gpr (after s p) i = Reference.AArch64.gpr s i := by
  change r (.GPR (BitVec.ofNat 5 i.val)) (after s p).machine = r (.GPR (BitVec.ofNat 5 i.val)) s.machine
  apply after_fields s p (.GPR (BitVec.ofNat 5 i.val)) (by intro h;cases h)
  intro same
  exact not_sp i (StateField.GPR.inj same)
private theorem after_vector (s : Reference.AArch64.State) (p : MemoryProfile) (i : Fin 32) :
    Reference.AArch64.readVector (after s p) i = Reference.AArch64.readVector s i := by
  change r (.SFP (BitVec.ofNat 5 i.val)) (after s p).machine = r (.SFP (BitVec.ofNat 5 i.val)) s.machine
  exact after_fields s p (.SFP (BitVec.ofNat 5 i.val)) (by intro h;cases h) (by intro h;cases h)
private def assembleFlags (extra : BitVec 64) (flags : PFlag → BitVec 1) : BitVec 64 :=
  (extra &&& 0xffffffff0fffffff) |||
  ((flags .N).setWidth 64 <<< 31) ||| ((flags .Z).setWidth 64 <<< 30) |||
  ((flags .C).setWidth 64 <<< 29) ||| ((flags .V).setWidth 64 <<< 28)
private theorem flags_congr (before current : Reference.AArch64.State)
    (extra : current.extraFlags = before.extraFlags)
    (fields : ∀ f,read_flag f current.machine = read_flag f before.machine) :
    Reference.AArch64.flags current = Reference.AArch64.flags before := by
  change assembleFlags current.extraFlags (fun f => read_flag f current.machine) =
    assembleFlags before.extraFlags (fun f => read_flag f before.machine)
  exact (congrArg (fun value => assembleFlags value (fun f => read_flag f current.machine)) extra).trans
    (congrArg (assembleFlags before.extraFlags) (funext fields))
private theorem after_flags (s : Reference.AArch64.State) (p : MemoryProfile) :
    Reference.AArch64.flags (after s p) = Reference.AArch64.flags s := by
  apply flags_congr s (after s p) rfl
  intro f
  change r (.FLAG f) (after s p).machine = r (.FLAG f) s.machine
  exact after_fields s p (.FLAG f) (by intro h;cases h) (by intro h;cases h)

/-- Individual NZCV bits, as observed by the actual borrowed C flag readers. -/
theorem flag_bits (s : Reference.AArch64.State) (profile : MemoryProfile) (flag : PFlag) :
    read_flag flag (after s profile).machine = read_flag flag s.machine := by
  change r (.FLAG flag) (after s profile).machine = r (.FLAG flag) s.machine
  exact after_fields s profile (.FLAG flag) (by intro h;cases h) (by intro h;cases h)

/-- The write changes memory and SP, leaving all31 GPRs, vectors, NZCV and
non-memory architectural metadata intact. -/
theorem observations (s : Reference.AArch64.State) (profile : MemoryProfile) :
    Reference.AArch64.sp (after s profile) = address s ∧
    Reference.AArch64.pc (after s profile) = Reference.AArch64.pc s + 4#64 ∧
    (∀ i,Reference.AArch64.gpr (after s profile) i = Reference.AArch64.gpr s i) ∧
    (∀ i,Reference.AArch64.readVector (after s profile) i = Reference.AArch64.readVector s i) ∧
    Reference.AArch64.flags (after s profile) = Reference.AArch64.flags s ∧
    (after s profile).machine.program = s.machine.program ∧
    (after s profile).machine.exclusive = s.machine.exclusive ∧
    (after s profile).machine.atomicAccesses = s.machine.atomicAccesses ∧
    (after s profile).machine.threadPointerInputs = s.machine.threadPointerInputs := by
  exact ⟨after_sp s profile,after_pc s profile,after_gpr s profile,after_vector s profile,
    after_flags s profile,(after_metadata s profile).1,(after_metadata s profile).2.1,
    (after_metadata s profile).2.2.1,(after_metadata s profile).2.2.2⟩


private theorem written_memory (s : Reference.AArch64.State) (profile : MemoryProfile) :
    (written s profile).mem =
      (write_mem_bytes 8 (address s) (Reference.AArch64.gpr s 30) s.machine).mem := by
  rw [written_equation]
  rfl
private theorem after_memory (s : Reference.AArch64.State) (profile : MemoryProfile) :
    (after s profile).machine.mem = (written s profile).mem := by
  unfold after
  rw [write_pc,ArmState.mem_w_eq_mem,write_gpr,ArmState.mem_w_eq_mem]
private theorem profile_w (field : StateField) (v : state_value field) (machine : ArmState) :
    read_memory_profile (w field v machine) = read_memory_profile machine := by
  cases field <;> unfold w write_base_gpr write_base_sfp write_base_pc write_base_flag write_base_error <;> rfl
private theorem written_profile (s : Reference.AArch64.State) (profile : MemoryProfile) :
    read_memory_profile (written s profile) = some (afterProfile s profile) := by
  rw [written_equation]
  rfl

/-- The actual STR's memory projection is exactly the imported eight-byte
write; profile, history, SP and PC updates do not alter its contents. -/
theorem memory (s : Reference.AArch64.State) (profile : MemoryProfile) :
    (after s profile).machine.mem =
      (write_mem_bytes 8 (address s) (Reference.AArch64.gpr s 30) s.machine).mem :=
  (after_memory s profile).trans (written_memory s profile)

/-- The checked store initializes precisely its eight wrapping byte addresses,
while retaining the input read/write permissions. -/
theorem memory_profile (s : Reference.AArch64.State) (profile : MemoryProfile) :
    read_memory_profile (after s profile).machine = some (afterProfile s profile) := by
  unfold after
  rw [write_pc,profile_w,write_gpr,profile_w,written_profile]

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeFirstSTR
