import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeCode
import KProgFormal.ClightRefinement.Arm64Registers

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigNext

def index : Fin 24 := 13
def fields : Add_sub_imm_cls := {sf := 1,op := 0,S := 0,sh := 0,imm12 := 34,Rn := 9,Rd := 11}

/-- The actual unchanged ADD X11,X9,#34 word at offset 0x34. -/
theorem decoded : (Arm64CiliumCallerNativeCode.instruction index).decoded = .DPI (.Add_sub_imm fields) := by
  decide +kernel
theorem unchanged : Arm64CiliumCallerNativeCode.unaffected index := by
  unfold Arm64CiliumCallerNativeCode.unaffected
  decide +kernel

def after (s : Reference.AArch64.State) : Reference.AArch64.State :=
  {s with machine := write_pc (read_pc s.machine + 4#64) (write_gpr_zr 64 (11#5) (Reference.AArch64.gpr s 9 + 34#64) s.machine)}

theorem execute (s : Reference.AArch64.State) :
    DPI.exec_add_sub_imm fields s.machine = (after s).machine := by
  have g9 : Reference.AArch64.gpr s 9 = r (.GPR 9#5) s.machine := rfl
  simp +decide [fields,after,DPI.exec_add_sub_imm,fst_AddWithCarry_eq_add,read_gpr,write_gpr_zr,write_gpr,
    g9,
    write_pc,w,write_base_pc,write_base_gpr]

theorem native_step (s : Reference.AArch64.State)
    (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some (Arm64CiliumCallerNativeCode.instruction index).encoding) :
    stepi_checked s.machine = (after s).machine := by
  have decode := (Arm64CiliumCallerNativeCode.instruction index).valid.trans (congrArg some decoded)
  simpa [stepi_checked,stepi,noError,fetched,decode,exec_inst] using execute s

/-- ADD X11,X9,#34: only X11 and PC change, no event, no fault. -/
theorem reference_step (s : Reference.AArch64.State)
    (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine = some (Arm64CiliumCallerNativeCode.instruction index).encoding) :
    Reference.AArch64.step s = ⟨after s,[],none⟩ := by
  have history : read_memory_accesses (after s).machine = read_memory_accesses s.machine := by
    simp [after,write_gpr_zr,write_gpr,read_memory_accesses,write_pc,w,write_base_pc,write_base_gpr]
  have afterError : read_err (after s).machine = .None := by
    simpa [after,write_gpr_zr,write_gpr,read_err,write_pc,r_of_w_different] using noError
  simp only [Reference.AArch64.step,native_step s noError fetched,history,List.drop_length,afterError,noError]
  rfl

/-- Reaching offset 0x34 in unchanged code fetches the actual word. -/
theorem at_site (origin : BitVec 64) (s : Reference.AArch64.State)
    (pc : Reference.AArch64.pc s = origin+BitVec.ofNat 64 (4*index.val))
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (noError : read_err s.machine = .None) :
    Reference.AArch64.step s = ⟨after s,[],none⟩ := by
  apply reference_step s noError
  change fetch_inst (Reference.AArch64.pc s) s.machine = _
  rw [pc]
  exact code index unchanged

/-- X11 receives the same 64-bit addition used by the source arithmetic. -/
theorem result (s : Reference.AArch64.State) :
    Reference.AArch64.gpr (after s) 11 = Reference.AArch64.gpr s 9 + 34#64 := by
  change r (.GPR (11#5)) (after s).machine = _
  simp [after,write_pc,write_gpr_zr,write_gpr,r_of_w_different,r_of_w_same]

theorem frame (s : Reference.AArch64.State) (field : StateField)
    (notPC : field ≠ .PC) (notDest : field ≠ .GPR (11#5)) :
    r field (after s).machine = r field s.machine := by
  simp [after,write_pc,write_gpr_zr,write_gpr,r_of_w_different notPC,r_of_w_different notDest]

theorem pc (s : Reference.AArch64.State) : read_pc (after s).machine = read_pc s.machine + 4#64 := by
  simp [after,write_pc,read_pc,r_of_w_same]

/-- The actual native ADD preserves an explicitly bound pointer origin and
adds 34 to its full offset, including modular wraparound. -/
theorem pointer_result (s : Reference.AArch64.State) (addresses : Arm64Registers.PointerOrigins)
    (block : CC.Block) (offset : CC.Integers.Ptrofs)
    (represented : Arm64Registers.ValueRep addresses (.Vptr block offset) (Reference.AArch64.gpr s 9)) :
    Arm64Registers.ValueRep addresses (.Vptr block (offset+34))
      (Reference.AArch64.gpr (after s) 11) := by
  obtain ⟨base,binding,bits⟩ := represented
  refine ⟨base,binding,?_⟩
  rw [result,bits]
  have resize (value : CC.Integers.Ptrofs) : value.setWidth 64 = value :=
    BitVec.setWidth_eq value
  rw [resize,resize]
  exact BitVec.add_assoc base offset (34#64)

/-- The fetched instruction carries that same pointer observation through the
checked native step at the original code offset. -/
theorem pointer_step (origin : BitVec 64) (s : Reference.AArch64.State)
    (addresses : Arm64Registers.PointerOrigins) (block : CC.Block) (offset : CC.Integers.Ptrofs)
    (represented : Arm64Registers.ValueRep addresses (.Vptr block offset) (Reference.AArch64.gpr s 9))
    (pc : Reference.AArch64.pc s = origin+BitVec.ofNat 64 (4*index.val))
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (noError : read_err s.machine = .None) :
    Reference.AArch64.step s = ⟨after s,[],none⟩ ∧
      Arm64Registers.ValueRep addresses (.Vptr block (offset+34)) (Reference.AArch64.gpr (after s) 11) :=
  ⟨at_site origin s pc code noError,pointer_result s addresses block offset represented⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigNext
