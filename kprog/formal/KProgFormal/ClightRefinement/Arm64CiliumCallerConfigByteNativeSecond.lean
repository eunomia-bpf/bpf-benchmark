import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZContinue

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteNativeSecond

/-- The actual first read decides CBZ. ONLY its nonzero outcome reaches the
actual second LDRB. Code/profile/base/error facts are transported through the
first load and branch; no independent PC28 admission or second-byte oracle is
supplied. Real initialization and ordered read observations remain actual. -/
theorem execute (origin : BitVec 64) (s : Reference.AArch64.State)
    (profile : MemoryProfile) (address : BitVec 64)
    (pc : Reference.AArch64.pc s = origin+20#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (base : Reference.AArch64.gpr s 8 = address)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable address 1 = true)
    (noError : read_err s.machine = .None)
    (nonzero : read_mem_bytes 1 address s.machine ≠ (0#8)) :
    let first := Arm64CiliumCallerNativeConfigByte.after s 0 profile address
    let branch := Arm64CiliumCallerNativeConfigCBZ.after first
    let second := Arm64CiliumCallerNativeConfigByte.after branch 1 profile address
    Reference.AArch64.step s =
      ⟨first,[Arm64CiliumCallerNativeConfigByte.observation s profile address],none⟩ ∧
    Reference.AArch64.step first = ⟨branch,[],none⟩ ∧
    Reference.AArch64.pc branch = origin+28#64 ∧
    Reference.AArch64.step branch =
      ⟨second,[Arm64CiliumCallerNativeConfigByte.observation branch profile address],none⟩ ∧
    Reference.AArch64.pc second = origin+32#64 ∧
    Reference.AArch64.gpr second 10 = (read_mem_bytes 1 address s.machine).setWidth 64 ∧
    second.machine.mem = s.machine.mem ∧
    second.machine.memoryProfile = s.machine.memoryProfile ∧
    second.machine.program = s.machine.program := by
  let first := Arm64CiliumCallerNativeConfigByte.after s 0 profile address
  let branch := Arm64CiliumCallerNativeConfigCBZ.after first
  let second := Arm64CiliumCallerNativeConfigByte.after branch 1 profile address
  obtain ⟨stepFirst,stepBranch,target⟩ := Arm64CiliumCallerNativeConfigCBZ.after_byte
    origin s profile address pc code base profileRead readable noError
  have pc28 : Reference.AArch64.pc branch = origin+28#64 := by
    simpa only [nonzero,ite_false] using target
  rcases Arm64CiliumCallerNativeConfigByte.frame s 0 profile address profileRead readable with
    ⟨_,_,_,fieldsFirst,memFirst,profileFirst,_,programFirst,_,_,_⟩
  rcases Arm64CiliumCallerNativeConfigCBZ.frame first with
    ⟨_,_,fieldsBranch,memBranch,profileBranch,_,programBranch,_,_,_⟩
  have baseFirst : Reference.AArch64.gpr first 8 = address := by
    exact (fieldsFirst (.GPR (8#5)) (by decide) (by decide)).trans base
  have baseBranch : Reference.AArch64.gpr branch 8 = address :=
    (fieldsBranch (.GPR (8#5)) (by decide)).trans baseFirst
  have currentProfile : read_memory_profile branch.machine = some profile := by
    exact (profileBranch.trans profileFirst).trans profileRead
  have currentError : read_err branch.machine = .None :=
    (fieldsBranch .ERR (by decide)).trans
      ((fieldsFirst .ERR (by decide) (by decide)).trans noError)
  have currentCode : Arm64CiliumCallerNativeCode.UnaffectedCode origin branch.machine := by
    intro i unchanged
    unfold fetch_inst
    rw [programBranch,programFirst]
    simpa only [fetch_inst] using code i unchanged
  have stepSecond := Arm64CiliumCallerNativeConfigByte.at_site origin branch 1 profile address
    pc28 currentCode baseBranch currentProfile readable currentError
  rcases Arm64CiliumCallerNativeConfigByte.frame branch 1 profile address currentProfile readable with
    ⟨pcSecond,valueSecond,_,_,memSecond,profileSecond,_,programSecond,_,_,_⟩
  refine ⟨stepFirst,stepBranch,pc28,stepSecond,?_,?_,memSecond.trans (memBranch.trans memFirst),
    profileSecond.trans (profileBranch.trans profileFirst),programSecond.trans (programBranch.trans programFirst)⟩
  · rw [pcSecond,pc28,BitVec.add_assoc]
    rfl
  · exact valueSecond.trans (congrArg (BitVec.setWidth 64)
      (Arm64KernelMemcpyReadMemory.bytes_same s.machine branch.machine (memBranch.trans memFirst) 1 address))

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteNativeSecond
