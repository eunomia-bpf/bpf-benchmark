import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZSelect
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigCBZ

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZPair
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerConfigByteWrite (Stores)

/-- The SAME actual stored scalar observation and full current relation derive
native W9. No independent native-value agreement is supplied. -/
private theorem physical {labels addresses origins frontier memory entry} {byte : BitVec 8}
    (s : Reference.AArch64.State)
    (h : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val) frontier memory entry s)
    (read9 : Arm64EntryMemory.gpr frontier memory entry 9 =
      some (.Vlong (byte.setWidth 64),.Vint (0#32))) :
    Reference.AArch64.gpr s 9 = byte.setWidth 64 := by
  obtain ⟨value,raw,tag,read,bits,coordinate⟩ := h.gpr 9
  have same : (CC.Val.Vlong (byte.setWidth 64),CC.Val.Vint (0#32)) = (value,.Vint (tag.setWidth 32)) :=
    Option.some.inj (read9.symm.trans read)
  have valueEq : CC.Val.Vlong (byte.setWidth 64) = value := congrArg Prod.fst same
  have tagEq := CC.Val.Vint.inj (congrArg Prod.snd same)
  subst value
  have narrow := congrArg (fun word : BitVec 32 => word.setWidth 8) tagEq
  have actualTag : tag = 0#8 := by
    simpa only [BitVec.setWidth_setWidth_of_le _ (by decide : 8 ≤ 32),BitVec.setWidth_eq,
      BitVec.setWidth_zero] using narrow.symm
  have actualRaw := Arm64Registers.valueRep_unique bits (show
      Arm64Registers.ValueRep addresses (.Vlong (byte.setWidth 64)) (byte.setWidth 64) from rfl)
  rw [actualTag,actualRaw] at coordinate
  simpa [Arm64CodeRegisters.Coordinate,Reference.Provenance.AArch64.materialize] using coordinate

private theorem byte_zero : ∀ byte : BitVec 8,
    (byte.setWidth 64).setWidth 32 = (0#32) ↔ byte = (0#8) := by decide +kernel

noncomputable def loopCont (k : CC.Cont) : CC.Cont :=
  .Kloop1 Arm64CiliumCallerConfigByteCBZEntry.body .Sbreak
    (Arm64CiliumCallerConfigByteCBZEntry.landing (CC.callCont k))
noncomputable def resultEnv (le : CC.TempEnv) (byte : BitVec 8) : CC.TempEnv :=
  Arm64CiliumCallerConfigByteCBZSelect.resultEnv
    (Arm64CiliumCallerConfigByteCBZCall.resultEnv
      (Arm64CiliumCallerConfigByteCBZRead.resultEnv le byte) byte)

/-- Actual goto18, current W9 reader, original branch helper and caller dispatch
execute together. BOTH outcomes use the SAME byte stored by the actual LDRB
path. The fetched native CBZ and complete register relation follow at PC24;
zero reaches source goto60/native96, nonzero reaches source skip/native28. -/
theorem execute {m before : CC.Mem} {wordCells : Cells false m} {tagCells : Cells true m} {byte : BitVec 8}
    {args : List CC.Val} {initial heap : CC.Mem} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial (allocation m).1 temps heap)
    (effect : Stores before wordCells tagCells byte) (entry : Header m) (sources : Sources m)
    (words : Table false m) (tags : Table true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0))
    (le : CC.TempEnv) (k : CC.Cont) {labels addresses origins}
    (origin : BitVec 64) (s : Reference.AArch64.State)
    (input : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      effect.after.nextblock effect.after (.Vptr entry.block 0) s)
    (pc : Reference.AArch64.pc s = origin+24#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (noError : read_err s.machine = .None) :
    InternalRun ge 124 (.State procedure (.Sgoto _arm64_l_18) k (allocation m).1 le effect.after)
      (.State procedure (if byte = 0#8 then .Sgoto _arm64_l_60 else .Sskip)
        (loopCont k) (allocation m).1 (resultEnv le byte) effect.after) ∧
    Reference.AArch64.step s = ⟨Arm64CiliumCallerNativeConfigCBZ.after s,[],none⟩ ∧
    Reference.AArch64.pc (Arm64CiliumCallerNativeConfigCBZ.after s) =
      (if byte = 0#8 then origin+96#64 else origin+28#64) ∧
    Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      effect.after.nextblock effect.after (.Vptr entry.block 0) (Arm64CiliumCallerNativeConfigCBZ.after s) ∧
    (Arm64CiliumCallerNativeConfigCBZ.after s).machine.mem = s.machine.mem ∧
    (Arm64CiliumCallerNativeConfigCBZ.after s).machine.memoryProfile = s.machine.memoryProfile ∧
    (Arm64CiliumCallerNativeConfigCBZ.after s).machine.program = s.machine.program := by
  have landed := Arm64CiliumCallerConfigByteCBZEntry.execute (allocation m).1 le effect.after k
  have read := Arm64CiliumCallerConfigByteCBZRead.execute entered effect entry sources words tags
    headerReads wordSlots tagSlots le k
  have called := Arm64CiliumCallerConfigByteCBZCall.execute entered
    (Arm64CiliumCallerConfigByteCBZRead.resultEnv le byte) effect.after (loopCont k) byte
    (Arm64CiliumCallerConfigByteCBZRead.value le byte)
  have selected := Arm64CiliumCallerConfigByteCBZSelect.execute (allocation m).1
    (Arm64CiliumCallerConfigByteCBZCall.resultEnv (Arm64CiliumCallerConfigByteCBZRead.resultEnv le byte) byte)
    effect.after (loopCont k) byte
    (Arm64CiliumCallerConfigByteCBZCall.value (Arm64CiliumCallerConfigByteCBZRead.resultEnv le byte) byte)
  have nativeValue := physical s input
    (Arm64CiliumCallerConfigByteFrames.gpr9 effect entry sources words tags headerReads wordSlots tagSlots)
  have guard : Arm64CiliumCallerNativeConfigCBZ.zero s ↔ byte = 0#8 := by
    unfold Arm64CiliumCallerNativeConfigCBZ.zero
    rw [nativeValue]
    exact byte_zero byte
  have targets := Arm64CiliumCallerNativeConfigCBZ.targets origin s pc
  have related := (Arm64CodeRegisters.cursor effect.after (.Vptr entry.block 0) s
    (Arm64CiliumCallerNativeConfigCBZ.nextPC s)).mpr input
  have frames := Arm64CiliumCallerNativeConfigCBZ.frame s
  refine ⟨?_,Arm64CiliumCallerNativeConfigCBZ.at_site origin s pc code noError,?_,related,
    frames.2.2.2.1,frames.2.2.2.2.1,frames.2.2.2.2.2.2.1⟩
  · exact landed.trans (read.trans (called.trans selected))
  · simpa only [guard] using targets

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZPair
