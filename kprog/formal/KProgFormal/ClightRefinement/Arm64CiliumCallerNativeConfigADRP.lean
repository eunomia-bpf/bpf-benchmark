import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeContextMOV

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigADRP

/-- Word2 is relocated against __config_tracing_ip_option_type's GOT page.
Use the actual loaded decoder result, not the ET_REL object's zero immediate. -/
def fields (immhi : BitVec 19) (immlo : BitVec 2) : PC_rel_addressing_cls :=
  {op := 1,immlo := immlo,immhi := immhi,Rd := 8}
def result (pc : BitVec 64) (immhi : BitVec 19) (immlo : BitVec 2) : BitVec 64 :=
  BitVec.partInstall 0 12 0#12 pc + BitVec.signExtend 64 (immhi ++ immlo ++ (BitVec.zero 12))
def after (s : Reference.AArch64.State) (immhi : BitVec 19) (immlo : BitVec 2) : Reference.AArch64.State :=
  {s with machine := write_pc (read_pc s.machine+4#64) (write_gpr_zr 64 (8#5) (result (read_pc s.machine) immhi immlo) s.machine)}

private theorem execute (s : Reference.AArch64.State) (immhi : BitVec 19) (immlo : BitVec 2) :
    DPI.exec_pc_rel_addressing (fields immhi immlo) s.machine = (after s immhi immlo).machine := by
  simp only [DPI.exec_pc_rel_addressing,fields,after,result]
  rfl

/-- Mature decode-valid loaded instruction and its real current fetch produce
the checked native transition; no successful-step/final-register premise. -/
theorem reference_step (s : Reference.AArch64.State) (loaded : Reference.AArch64.Instruction)
    (immhi : BitVec 19) (immlo : BitVec 2)
    (shape : loaded.decoded = .DPI (.PC_rel_addressing (fields immhi immlo)))
    (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some loaded.encoding) :
    Reference.AArch64.step s = ⟨after s immhi immlo,[],none⟩ := by
  have rawDecode := loaded.valid.trans (congrArg some shape)
  have native : stepi_checked s.machine = (after s immhi immlo).machine := by
    simpa [stepi_checked,stepi,noError,fetched,rawDecode,exec_inst] using execute s immhi immlo
  have history : read_memory_accesses (after s immhi immlo).machine = read_memory_accesses s.machine := by
    simp [after,read_memory_accesses,write_pc,write_gpr_zr,write_gpr,w,write_base_pc,write_base_gpr]
  have error : read_err (after s immhi immlo).machine = .None := by
    simpa [after,read_err,write_pc,write_gpr_zr,write_gpr,r_of_w_different] using noError
  simp only [Reference.AArch64.step,native,history,List.drop_length,noError,error]
  rfl

/-- Offset8 has its OWN loaded word binding. UnaffectedCode deliberately
excludes this relocation site and is never substituted for this premise. -/
theorem at_site (origin : BitVec 64) (s : Reference.AArch64.State)
    (loaded : Reference.AArch64.Instruction) (immhi : BitVec 19) (immlo : BitVec 2)
    (shape : loaded.decoded = .DPI (.PC_rel_addressing (fields immhi immlo)))
    (pc : Reference.AArch64.pc s = origin+8#64)
    (binding : fetch_inst (origin+8#64) s.machine = some loaded.encoding)
    (noError : read_err s.machine = .None) :
    Reference.AArch64.step s = ⟨after s immhi immlo,[],none⟩ := by
  apply reference_step s loaded immhi immlo shape noError
  change fetch_inst (Reference.AArch64.pc s) s.machine = _
  rw [pc]
  exact binding

/-- Only X8/PC change. Current X0, all memory/profile/history and loaded code
are retained for the following actual MOV and GOT loads. -/
theorem frame (s : Reference.AArch64.State) (immhi : BitVec 19) (immlo : BitVec 2) :
    Reference.AArch64.pc (after s immhi immlo) = Reference.AArch64.pc s+4#64 ∧
    Reference.AArch64.gpr (after s immhi immlo) 8 = result (Reference.AArch64.pc s) immhi immlo ∧
    (after s immhi immlo).extraFlags = s.extraFlags ∧
    (∀ field : StateField,field ≠ .PC → field ≠ .GPR (8#5) →
      r field (after s immhi immlo).machine = r field s.machine) ∧
    (after s immhi immlo).machine.mem = s.machine.mem ∧
    (after s immhi immlo).machine.memoryProfile = s.machine.memoryProfile ∧
    (after s immhi immlo).machine.memoryAccesses = s.machine.memoryAccesses ∧
    (after s immhi immlo).machine.program = s.machine.program ∧
    (after s immhi immlo).machine.exclusive = s.machine.exclusive ∧
    (after s immhi immlo).machine.atomicAccesses = s.machine.atomicAccesses ∧
    (after s immhi immlo).machine.threadPointerInputs = s.machine.threadPointerInputs := by
  change _ ∧ r (.GPR 8#5) (after s immhi immlo).machine = result (Reference.AArch64.pc s) immhi immlo ∧ _
  refine ⟨?_,?_,rfl,?_,?_,?_,?_,?_,?_,?_,?_⟩
  · simp [after,Reference.AArch64.pc,read_pc,write_pc,r_of_w_same]
  · simp [after,Reference.AArch64.pc,write_pc,write_gpr_zr,write_gpr,r_of_w_different,r_of_w_same]
  · intro field notPC notX8
    simp [after,write_pc,write_gpr_zr,write_gpr,r_of_w_different notPC,r_of_w_different notX8]
  all_goals simp [after,write_pc,write_gpr_zr,write_gpr,w,write_base_pc,write_base_gpr]

/-- An explicit loaded relocation target-page binding identifies X8. This
binding remains an input, not a proof that the runtime loader resolved it. -/
theorem target (origin gotPage : BitVec 64) (s : Reference.AArch64.State)
    (immhi : BitVec 19) (immlo : BitVec 2)
    (pc : Reference.AArch64.pc s = origin+8#64)
    (relocation : result (origin+8#64) immhi immlo = gotPage) :
    Reference.AArch64.gpr (after s immhi immlo) 8 = gotPage ∧
    Reference.AArch64.pc (after s immhi immlo) = origin+12#64 := by
  obtain ⟨nextPC,nextX8,rest⟩ := frame s immhi immlo
  refine ⟨?_,?_⟩
  · exact nextX8.trans ((congrArg (fun x => result x immhi immlo) pc).trans relocation)
  · rw [nextPC,pc]
    rw [BitVec.add_assoc]
    rfl

/-- Current context-pointer provenance in X0 is unaffected by relocated ADRP. -/
theorem context (addresses : Arm64Registers.PointerOrigins) (block : CC.Block)
    (ofs : CC.Integers.Ptrofs) (s : Reference.AArch64.State) (immhi : BitVec 19) (immlo : BitVec 2)
    (input : Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr s 0)) :
    Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr (after s immhi immlo) 0) := by
  have current : Reference.AArch64.gpr (after s immhi immlo) 0 = Reference.AArch64.gpr s 0 :=
    (frame s immhi immlo).2.2.2.1 (.GPR 0) (by decide) (by decide)
  rw [current]
  exact input

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigADRP
