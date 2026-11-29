import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigADRP

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeContextPrefix

def after (s : Reference.AArch64.State) (immhi : BitVec 19) (immlo : BitVec 2) :=
  Arm64CiliumCallerNativeContextMOV.after (Arm64CiliumCallerNativeConfigADRP.after s immhi immlo)

/-- The loaded ADRP's real output supplies the MOV fetch, PC and noError;
no intermediate step or intermediate register value is supplied. -/
theorem steps (origin : BitVec 64) (s : Reference.AArch64.State)
    (loaded : Reference.AArch64.Instruction) (immhi : BitVec 19) (immlo : BitVec 2)
    (shape : loaded.decoded = .DPI (.PC_rel_addressing (Arm64CiliumCallerNativeConfigADRP.fields immhi immlo)))
    (pc : Reference.AArch64.pc s = origin+8#64)
    (binding : fetch_inst (origin+8#64) s.machine = some loaded.encoding)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (noError : read_err s.machine = .None) :
    Reference.AArch64.step s = ⟨Arm64CiliumCallerNativeConfigADRP.after s immhi immlo,[],none⟩ ∧
    Reference.AArch64.step (Arm64CiliumCallerNativeConfigADRP.after s immhi immlo) =
      ⟨after s immhi immlo,[],none⟩ := by
  rcases Arm64CiliumCallerNativeConfigADRP.frame s immhi immlo with
    ⟨nextPC,nextX8,extra,fields,mem,profile,history,program,exclusive,atomic,thread⟩
  have movPC : Reference.AArch64.pc (Arm64CiliumCallerNativeConfigADRP.after s immhi immlo) = origin+12#64 := by
    rw [nextPC,pc,BitVec.add_assoc]
    rfl
  have movError : read_err (Arm64CiliumCallerNativeConfigADRP.after s immhi immlo).machine = .None :=
    (fields .ERR (by decide) (by decide)).trans noError
  have movCode : Arm64CiliumCallerNativeCode.UnaffectedCode origin
      (Arm64CiliumCallerNativeConfigADRP.after s immhi immlo).machine := by
    intro i unchanged
    unfold fetch_inst
    rw [program]
    simpa only [fetch_inst] using code i unchanged
  exact ⟨Arm64CiliumCallerNativeConfigADRP.at_site origin s loaded immhi immlo shape pc binding noError,
    Arm64CiliumCallerNativeContextMOV.at_site origin _ movPC movCode movError⟩

/-- The same real states reach the GOT-load PC with R19=current X0 and X8
bound to the explicitly loaded relocation page. -/
theorem values (origin gotPage : BitVec 64) (s : Reference.AArch64.State)
    (immhi : BitVec 19) (immlo : BitVec 2)
    (pc : Reference.AArch64.pc s = origin+8#64)
    (relocation : Arm64CiliumCallerNativeConfigADRP.result (origin+8#64) immhi immlo = gotPage) :
    Reference.AArch64.pc (after s immhi immlo) = origin+16#64 ∧
    Reference.AArch64.gpr (after s immhi immlo) 19 = Reference.AArch64.gpr s 0 ∧
    Reference.AArch64.gpr (after s immhi immlo) 8 = gotPage := by
  obtain ⟨page,movPC⟩ := Arm64CiliumCallerNativeConfigADRP.target origin gotPage s immhi immlo pc relocation
  rcases Arm64CiliumCallerNativeConfigADRP.frame s immhi immlo with
    ⟨nextPC,nextX8,extra,fields,mem,profile,history,program,exclusive,atomic,thread⟩
  rcases Arm64CiliumCallerNativeContextMOV.frame (Arm64CiliumCallerNativeConfigADRP.after s immhi immlo) with
    ⟨finalPC,context,extra2,fields2,mem2,profile2,history2,program2,exclusive2,atomic2,thread2⟩
  refine ⟨?_,?_,?_⟩
  · change read_pc (Arm64CiliumCallerNativeContextMOV.after _).machine = _
    rw [finalPC]
    change Reference.AArch64.pc (Arm64CiliumCallerNativeConfigADRP.after s immhi immlo)+4#64 = _
    rw [movPC,BitVec.add_assoc]
    rfl
  · exact context.trans (fields (.GPR 0) (by decide) (by decide))
  · exact (fields2 (.GPR 8#5) (by decide) (by decide)).trans page

/-- Aside from PC, X8 and X19, all architectural fields and the whole memory,
profile, event history and code environment are retained through both steps. -/
theorem frame (s : Reference.AArch64.State) (immhi : BitVec 19) (immlo : BitVec 2) :
    (∀ field,field ≠ .PC → field ≠ .GPR (8#5) → field ≠ .GPR (19#5) →
      r field (after s immhi immlo).machine = r field s.machine) ∧
    (after s immhi immlo).extraFlags = s.extraFlags ∧
    (after s immhi immlo).machine.mem = s.machine.mem ∧
    (after s immhi immlo).machine.memoryProfile = s.machine.memoryProfile ∧
    (after s immhi immlo).machine.memoryAccesses = s.machine.memoryAccesses ∧
    (after s immhi immlo).machine.program = s.machine.program ∧
    (after s immhi immlo).machine.exclusive = s.machine.exclusive ∧
    (after s immhi immlo).machine.atomicAccesses = s.machine.atomicAccesses ∧
    (after s immhi immlo).machine.threadPointerInputs = s.machine.threadPointerInputs := by
  rcases Arm64CiliumCallerNativeConfigADRP.frame s immhi immlo with
    ⟨nextPC,nextX8,extra,fields,mem,profile,history,program,exclusive,atomic,thread⟩
  rcases Arm64CiliumCallerNativeContextMOV.frame (Arm64CiliumCallerNativeConfigADRP.after s immhi immlo) with
    ⟨finalPC,context,extra2,fields2,mem2,profile2,history2,program2,exclusive2,atomic2,thread2⟩
  refine ⟨?_,extra2.trans extra,mem2.trans mem,profile2.trans profile,history2.trans history,
    program2.trans program,exclusive2.trans exclusive,atomic2.trans atomic,thread2.trans thread⟩
  intro field notPC notX8 notR19
  exact (fields2 field notPC notR19).trans (fields field notPC notX8)

/-- The original current pointer provenance in X0 reaches the actual R19,
without any assumption about its previous contents or the field-load values. -/
theorem context (addresses : Arm64Registers.PointerOrigins) (block : CC.Block)
    (ofs : CC.Integers.Ptrofs) (s : Reference.AArch64.State) (immhi : BitVec 19) (immlo : BitVec 2)
    (input : Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr s 0)) :
    Arm64Registers.ValueRep addresses (.Vptr block ofs) (Reference.AArch64.gpr (after s immhi immlo) 19) :=
  Arm64CiliumCallerNativeContextMOV.context addresses block ofs _
    (Arm64CiliumCallerNativeConfigADRP.context addresses block ofs s immhi immlo input)

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeContextPrefix
