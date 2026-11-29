import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigCBZ

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigFlow

def address (s : Reference.AArch64.State) (slot : BitVec 64) := read_mem_bytes 8 slot s.machine
def byte (s : Reference.AArch64.State) (slot : BitVec 64) := read_mem_bytes 1 (address s slot) s.machine
def got (s : Reference.AArch64.State) (profile : MemoryProfile) (slot : BitVec 64) :=
  Arm64CiliumCallerNativeConfigGOT.after s profile slot
def first (s : Reference.AArch64.State) (profile : MemoryProfile) (slot : BitVec 64) :=
  Arm64CiliumCallerNativeConfigByte.after (got s profile slot) 0 profile (address s slot)
def branched (s : Reference.AArch64.State) (profile : MemoryProfile) (slot : BitVec 64) :=
  Arm64CiliumCallerNativeConfigCBZ.after (first s profile slot)
def second (s : Reference.AArch64.State) (profile : MemoryProfile) (slot : BitVec 64) :=
  Arm64CiliumCallerNativeConfigByte.after (branched s profile slot) 1 profile (address s slot)
def gotEvent (s : Reference.AArch64.State) (profile : MemoryProfile) (slot : BitVec 64) :=
  Arm64KernelMemcpyReadMemory.event s.machine profile 8 slot
def byteEvent (s : Reference.AArch64.State) (profile : MemoryProfile) (slot : BitVec 64) :=
  Arm64KernelMemcpyReadMemory.event s.machine profile 1 (address s slot)

/-- Only current BEFORE-state code, loaded relocation shape and permissions.
The config address is the actual raw current GOT word, not a provider result. -/
structure Inputs (origin : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (slot : BitVec 64) (instruction : Reference.AArch64.Instruction) (imm : BitVec 12) : Prop where
  pc : Reference.AArch64.pc s = origin+16#64
  code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine
  shape : instruction.decoded = .LDST (.Reg_unsigned_imm (Arm64CiliumCallerNativeConfigGOT.fields imm))
  binding : fetch_inst (origin+16#64) s.machine = some instruction.encoding
  base : Reference.AArch64.gpr s 8+Arm64CiliumCallerNativeConfigGOT.offset imm = slot
  profileRead : read_memory_profile s.machine = some profile
  gotReadable : MemoryMode.permitted profile.readable slot 8 = true
  byteReadable : MemoryMode.permitted profile.readable (address s slot) 1 = true
  noError : read_err s.machine = .None

structure Prefix (origin : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile) (slot : BitVec 64) : Prop where
  gotStep : Reference.AArch64.step s = ⟨got s profile slot,[Arm64CiliumCallerNativeConfigGOT.observation s profile slot],none⟩
  byteStep : Reference.AArch64.step (got s profile slot) =
    ⟨first s profile slot,[Arm64CiliumCallerNativeConfigByte.observation (got s profile slot) profile (address s slot)],none⟩
  branchStep : Reference.AArch64.step (first s profile slot) = ⟨branched s profile slot,[],none⟩
  pc : Reference.AArch64.pc (branched s profile slot) = if byte s slot = 0#8 then origin+96#64 else origin+28#64
  base : Reference.AArch64.gpr (branched s profile slot) 8 = address s slot
  fields : ∀ field,field ≠ .PC → field ≠ .GPR (8#5) → field ≠ .GPR (9#5) →
    r field (branched s profile slot).machine = r field s.machine
  memory : (branched s profile slot).machine.mem = s.machine.mem
  profileSame : (branched s profile slot).machine.memoryProfile = s.machine.memoryProfile
  profileRead : read_memory_profile (branched s profile slot).machine = some profile
  history : read_memory_accesses (branched s profile slot).machine = read_memory_accesses s.machine ++
    [gotEvent s profile slot,byteEvent s profile slot]
  program : (branched s profile slot).machine.program = s.machine.program
  code : Arm64CiliumCallerNativeCode.UnaffectedCode origin (branched s profile slot).machine
  noError : read_err (branched s profile slot).machine = .None

private theorem transport {before after : ArmState} (origin : BitVec 64)
    (program : after.program = before.program) (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin before) :
    Arm64CiliumCallerNativeCode.UnaffectedCode origin after := by
  intro i unchanged
  unfold fetch_inst
  rw [program]
  simpa only [fetch_inst] using code i unchanged

private theorem event_same (before after : ArmState) (memory : after.mem = before.mem)
    (profile : MemoryProfile) (bytes : Nat) (a : BitVec 64) :
    Arm64KernelMemcpyReadMemory.event after profile bytes a = Arm64KernelMemcpyReadMemory.event before profile bytes a := by
  simp only [Arm64KernelMemcpyReadMemory.event,read_mem,memory]

variable {origin : BitVec 64} {s : Reference.AArch64.State} {profile : MemoryProfile}
  {slot : BitVec 64} {instruction : Reference.AArch64.Instruction} {imm : BitVec 12}

/-- Same actual GOT/LDRB/CBZ states, both branch outcomes and both read events.
Only actual physical read frames relate repeated native memory values. -/
theorem execute (h : Inputs origin s profile slot instruction imm) : Prefix origin s profile slot := by
  rcases Arm64CiliumCallerNativeConfigGOT.frame s profile slot h.profileRead h.gotReadable with
    ⟨pcG,valueG,extraG,fieldsG,memG,profileG,historyG,programG,exclusiveG,atomicG,threadG⟩
  have pc20 : Reference.AArch64.pc (got s profile slot) = origin+20#64 := by
    simpa only [got,h.pc,BitVec.add_assoc,show (16#64)+(4#64) = 20#64 by decide] using pcG
  have baseG : Reference.AArch64.gpr (got s profile slot) 8 = address s slot := valueG
  have errorG : read_err (got s profile slot).machine = .None := (fieldsG .ERR (by decide) (by decide)).trans h.noError
  have readG : read_memory_profile (got s profile slot).machine = some profile := profileG.trans h.profileRead
  have codeG : Arm64CiliumCallerNativeCode.UnaffectedCode origin (got s profile slot).machine := transport origin programG h.code
  obtain ⟨stepB,stepC,pcC⟩ := Arm64CiliumCallerNativeConfigCBZ.after_byte origin (got s profile slot) profile (address s slot)
    pc20 codeG baseG readG h.byteReadable errorG
  rcases Arm64CiliumCallerNativeConfigByte.frame (got s profile slot) 0 profile (address s slot) readG h.byteReadable with
    ⟨pcB,valueB,extraB,fieldsB,memB,profileB,historyB,programB,exclusiveB,atomicB,threadB⟩
  rcases Arm64CiliumCallerNativeConfigCBZ.frame (first s profile slot) with
    ⟨pcBranch,extraC,fieldsC,memC,profileC,historyC,programC,exclusiveC,atomicC,threadC⟩
  have byteSame : read_mem_bytes 1 (address s slot) (got s profile slot).machine = byte s slot :=
    Arm64KernelMemcpyReadMemory.bytes_same s.machine (got s profile slot).machine memG 1 (address s slot)
  have fullFields : ∀ field,field ≠ .PC → field ≠ .GPR (8#5) → field ≠ .GPR (9#5) →
      r field (branched s profile slot).machine = r field s.machine := by
    intro field notPC not8 not9
    have notDest : field ≠ .GPR (Arm64CiliumCallerNativeConfigByte.bits 0) := not9
    exact (fieldsC field notPC).trans ((fieldsB field notPC notDest).trans (fieldsG field notPC not8))
  have memory : (branched s profile slot).machine.mem = s.machine.mem := memC.trans (memB.trans memG)
  have sameProfile : (branched s profile slot).machine.memoryProfile = s.machine.memoryProfile := profileC.trans (profileB.trans profileG)
  have program : (branched s profile slot).machine.program = s.machine.program := programC.trans (programB.trans programG)
  refine {
    gotStep := Arm64CiliumCallerNativeConfigGOT.at_site origin s profile instruction imm slot h.shape h.pc h.binding
      h.base h.profileRead h.gotReadable h.noError
    byteStep := stepB
    branchStep := stepC
    pc := by simpa only [branched,first,byteSame] using pcC
    base := (fieldsC (.GPR (8#5)) (by decide)).trans ((fieldsB (.GPR (8#5)) (by decide) (by decide)).trans baseG)
    fields := fullFields
    memory := memory
    profileSame := sameProfile
    profileRead := sameProfile.trans h.profileRead
    history := ?_
    program := program
    code := transport origin program h.code
    noError := (fullFields .ERR (by decide) (by decide) (by decide)).trans h.noError }
  change read_memory_accesses (branched s profile slot).machine = read_memory_accesses (first s profile slot).machine at historyC
  have gotHistory : read_memory_accesses (got s profile slot).machine = read_memory_accesses s.machine ++ [gotEvent s profile slot] := historyG
  have eventB := event_same s.machine (got s profile slot).machine memG profile 1 (address s slot)
  calc
    read_memory_accesses (branched s profile slot).machine = read_memory_accesses (first s profile slot).machine := historyC
    _ = read_memory_accesses (got s profile slot).machine ++
        [Arm64KernelMemcpyReadMemory.event (got s profile slot).machine profile 1 (address s slot)] := historyB
    _ = (read_memory_accesses s.machine ++ [gotEvent s profile slot]) ++ [byteEvent s profile slot] := by rw [eventB,gotHistory];rfl
    _ = read_memory_accesses s.machine ++ [gotEvent s profile slot,byteEvent s profile slot] := by simp only [List.append_assoc,List.cons_append,List.nil_append]

structure Tail (origin : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile) (slot : BitVec 64) : Prop where
  step : Reference.AArch64.step (branched s profile slot) =
    ⟨second s profile slot,[Arm64CiliumCallerNativeConfigByte.observation (branched s profile slot) profile (address s slot)],none⟩
  pc : Reference.AArch64.pc (second s profile slot) = origin+32#64
  value : Reference.AArch64.gpr (second s profile slot) 10 = (byte s slot).setWidth 64
  fields : ∀ field,field ≠ .PC → field ≠ .GPR (8#5) → field ≠ .GPR (9#5) → field ≠ .GPR (10#5) →
    r field (second s profile slot).machine = r field s.machine
  memory : (second s profile slot).machine.mem = s.machine.mem
  profileSame : (second s profile slot).machine.memoryProfile = s.machine.memoryProfile
  history : read_memory_accesses (second s profile slot).machine = read_memory_accesses s.machine ++
    [gotEvent s profile slot,byteEvent s profile slot,byteEvent s profile slot]
  program : (second s profile slot).machine.program = s.machine.program
  code : Arm64CiliumCallerNativeCode.UnaffectedCode origin (second s profile slot).machine
  noError : read_err (second s profile slot).machine = .None

/-- Only a nonzero actual byte reaches word7. Derive every second-read
condition from the SAME preceding effects, keeping the repeated real event. -/
theorem fallthrough (h : Inputs origin s profile slot instruction imm) (nonzero : byte s slot ≠ 0#8) :
    Tail origin s profile slot := by
  have leading := execute h
  have register1 : Arm64CiliumCallerNativeConfigByte.register (1 : Fin 2) = (10 : Fin 31) := by decide +kernel
  have pc28 : Reference.AArch64.pc (branched s profile slot) = origin+28#64 := by
    simpa only [nonzero,ite_false] using leading.pc
  rcases Arm64CiliumCallerNativeConfigByte.frame (branched s profile slot) 1 profile (address s slot)
      leading.profileRead h.byteReadable with
    ⟨pcT,valueT,extraT,fieldsT,memT,profileT,historyT,programT,exclusiveT,atomicT,threadT⟩
  have sameByte : read_mem_bytes 1 (address s slot) (branched s profile slot).machine = byte s slot :=
    Arm64KernelMemcpyReadMemory.bytes_same s.machine (branched s profile slot).machine leading.memory 1 (address s slot)
  have fullFields : ∀ field,field ≠ .PC → field ≠ .GPR (8#5) → field ≠ .GPR (9#5) → field ≠ .GPR (10#5) →
      r field (second s profile slot).machine = r field s.machine := by
    intro field notPC not8 not9 not10
    have notDest : field ≠ .GPR (Arm64CiliumCallerNativeConfigByte.bits 1) := not10
    exact (fieldsT field notPC notDest).trans (leading.fields field notPC not8 not9)
  have program : (second s profile slot).machine.program = s.machine.program := programT.trans leading.program
  refine {
    step := Arm64CiliumCallerNativeConfigByte.at_site origin (branched s profile slot) 1 profile (address s slot)
      pc28 leading.code leading.base leading.profileRead h.byteReadable leading.noError
    pc := by simpa only [second,pc28,BitVec.add_assoc,show (28#64)+(4#64) = 32#64 by decide] using pcT
    value := by simpa only [second,register1,sameByte] using valueT
    fields := fullFields
    memory := memT.trans leading.memory
    profileSame := profileT.trans leading.profileSame
    history := ?_
    program := program
    code := transport origin program h.code
    noError := (fullFields .ERR (by decide) (by decide) (by decide) (by decide)).trans h.noError }
  have eventT := event_same s.machine (branched s profile slot).machine leading.memory profile 1 (address s slot)
  calc
    read_memory_accesses (second s profile slot).machine = read_memory_accesses (branched s profile slot).machine ++
        [Arm64KernelMemcpyReadMemory.event (branched s profile slot).machine profile 1 (address s slot)] := historyT
    _ = (read_memory_accesses s.machine ++ [gotEvent s profile slot,byteEvent s profile slot]) ++ [byteEvent s profile slot] := by
      rw [eventT,leading.history]
      rfl
    _ = read_memory_accesses s.machine ++ [gotEvent s profile slot,byteEvent s profile slot,byteEvent s profile slot] := by
      simp only [List.append_assoc,List.cons_append,List.nil_append]

/-- Both branch outcomes retain the incoming context pointer's complete
block origin and offset in the real R19, independently of config bytes. -/
theorem context (h : Inputs origin s profile slot instruction imm)
    (addresses : Arm64Registers.PointerOrigins) (block : CC.Block) (ofs : CC.Integers.Ptrofs)
    (input : Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr s 19)) :
    Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr (branched s profile slot) 19) := by
  have current : Reference.AArch64.gpr (branched s profile slot) 19 = Reference.AArch64.gpr s 19 :=
    (execute h).fields (.GPR (19#5)) (by decide) (by decide) (by decide)
  rw [current]
  exact input

/-- Pair the actual conditional second read with the SAME final pointer
provenance; no extra selected-site reader or post-register relation is supplied. -/
theorem fallthrough_context (h : Inputs origin s profile slot instruction imm) (nonzero : byte s slot ≠ 0#8)
    (addresses : Arm64Registers.PointerOrigins) (block : CC.Block) (ofs : CC.Integers.Ptrofs)
    (input : Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr s 19)) :
    Reference.AArch64.step (branched s profile slot) =
      ⟨second s profile slot,[Arm64CiliumCallerNativeConfigByte.observation (branched s profile slot) profile (address s slot)],none⟩ ∧
    Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr (second s profile slot) 19) := by
  refine ⟨(fallthrough h nonzero).step,?_⟩
  exact Arm64CiliumCallerNativeConfigByte.context addresses block ofs (branched s profile slot) 1 profile (address s slot)
    (execute h).profileRead h.byteReadable (context h addresses block ofs input)

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigFlow
