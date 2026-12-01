import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddResult

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddWrite
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpAddCalls (entryArg entryType call_into args9)
open Arm64CiliumCallerConfigLdpAddResult (ptrCall writeCall gatesEnv)
open Arm64CiliumCallerConfigLdpWrite (Stores)

noncomputable def writeArgs : List CC.Expr :=
  [entryArg,.Econst_int (CC.Integers.Int.repr 12) CC.tuint,
    .Ecast (.Ecast (.Ebinop .Oadd (.Ecast (.Ecast (.Etempvar _t'1285 (CC.tptr CC.tvoid)) CC.tulong) CC.tulong)
      (.Ecast (.Etempvar ___a64_alu_rhs CC.tulong) CC.tulong) CC.tulong) CC.tulong) (CC.tptr CC.tuchar),
    .Etempvar ___a64_alu_src_tag CC.tuchar]

theorem source : ptrCall = .Scall (some _t'1285)
      (.Evar _kprog_arm64_program_pointer (.Tfunction [CC.tptr entryType,CC.tulong] (CC.tptr CC.tvoid) CC.cc_default))
      [entryArg,.Econst_int (CC.Integers.Int.repr 9) CC.tuint] ∧
    writeCall = .Scall none (.Evar _kprog_arm64_program_write_pointer Arm64CiliumCallerConfigLdpWrite.functionType) writeArgs :=
  ⟨rfl,rfl⟩

private noncomputable def cellComposite : CC.Composite := by
  run_tac do
    let term ← Lean.Elab.Term.elabTerm (← `(Arm64RegisterReads.program_layout.cell)) none
    let type ← Lean.Meta.inferType term
    let rhs := type.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "original reader cell composite absent"
    Lean.Elab.Tactic.closeMainGoal `original_checked_reader_cell rhs.getAppArgs[1]!
private theorem pointer_layout :
    CC.unionFieldOffset ge.genv_cenv Arm64Program._ptr cellComposite.co_members = .OK (0,.Full) := by
  decide +kernel

/-- The pointer path of the ADD: the original pointer read of register 9 returns the numeric
value `x` observed in the entry, and the original pointer writer stores `x + 14` with the
source tag into the cells of register 12. -/
theorem pointer_write_run {frontier : CC.Block} (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (x : BitVec 64) (addresses : Arm64Registers.PointerOrigins)
    (entry sp wordTable tagTable wordCell tagCell : CC.Block) (oldSP : CC.Val)
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (freePointer : e.get _kprog_arm64_program_pointer = none)
    (freeWrite : e.get _kprog_arm64_program_write_pointer = none)
    (rhs : le.get ___a64_alu_rhs = some (.Vlong 14))
    (srcTag : le.get ___a64_alu_src_tag = some (.Vint 2))
    (observed : Arm64EntryMemory.gpr frontier m (.Vptr entry 0) 9 = some (.Vlong x,.Vint 2))
    (effect : Stores m wordCell tagCell (.Vlong (x+14)) 2)
    (spPointer : CC.Mem.load .Mint64 m entry 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 m sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 m entry 0 = some (.Vptr wordTable 0))
    (wordSlot : CC.Mem.load .Mint64 m wordTable 96 = some (.Vptr wordCell 0))
    (tagRoot : CC.Mem.load .Mint64 m entry 8 = some (.Vptr tagTable 0))
    (tagSlot : CC.Mem.load .Mint64 m tagTable 96 = some (.Vptr tagCell 0))
    (wordHeader : entry ≠ wordCell) (wordTableOther : tagTable ≠ wordCell) :
    ∃ n, InternalRun ge n (.State procedure ptrCall (.Kseq writeCall k) e le m)
      (.State procedure .Sskip k e (le.set _t'1285 (.Vlong x)) effect.after) := by
  have observed' : Arm64EntryMemory.gpr frontier m (.Vptr entry 0) (9 : Fin 31).val =
      some (.Vlong x,.Vint ((2#8).setWidth 32)) := observed
  have read := (Arm64RegisterReads.gpr_calls_bound ge Arm64CiliumCallerMOVReaders.layout pointer_layout addresses frontier entry 0 9 m
    (.Kcall (some _t'1285) procedure e le (.Kseq writeCall k)) (.Vlong x) x 2 observed' rfl).2.2
  have first : InternalRun ge (1 + 28 + 1) (.State procedure ptrCall (.Kseq writeCall k) e le m)
      (.State procedure .Sskip (.Kseq writeCall k) e (le.set _t'1285 (.Vlong x)) m) := by
    rw [(source).1]
    exact call_into e le m _ _ _ 28 (.Vlong x) freePointer Arm64CiliumCallerLinkedMOVProgram.pointer_lookup rfl
      (args9 e le m entry entryBinding) read
  have skip : InternalRun ge 1 (.State procedure .Sskip (.Kseq writeCall k) e (le.set _t'1285 (.Vlong x)) m)
      (.State procedure writeCall k e (le.set _t'1285 (.Vlong x)) m) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have argsEval : CC.doEvalExprlist ge e (le.set _t'1285 (.Vlong x)) m writeArgs
      [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tptr CC.tvoid,CC.tuchar] =
      some (Arm64PointerWrite.valueArguments entry 12 (.Vlong (x+14)) 2) := by
    have ids : _t'1285 ≠ ___a64_alu_rhs := by decide +kernel
    have ids' : _t'1285 ≠ ___a64_alu_src_tag := by decide +kernel
    simp only [writeArgs,entryType,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,entryBinding,
      CC.PTree.gss,CC.PTree.gso _ _ _ _ ids,CC.PTree.gso _ _ _ _ ids',rhs,srcTag,entryArg]
    simp [CC.Cop.semBinaryOperation,CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semBinarith,CC.Cop.classifyBinarith,
      CC.Cop.binarithType,CC.Cop.semCast,CC.Cop.classifyCast,CC.tulong,CC.typeconv,CC.removeAttributes,CC.tattr,CC.typeof,
      CC.tptr,CC.tuchar,CC.tuint,CC.tvoid,Arm64PointerWrite.valueArguments,rhs,srcTag,CC.PTree.gss]
    exact ⟨rfl,rfl,rfl,rfl⟩
  have body := Arm64CiliumCallerConfigLdpWrite.helper effect entry sp wordTable tagTable oldSP 12 spPointer spRead wordRoot
    wordSlot tagRoot tagSlot wordHeader wordTableOther (fun _ => rfl) (.Kcall none procedure e (le.set _t'1285 (.Vlong x)) k) rfl
  have call := Arm64CiliumCallerConfigLdpWrite.call_run e (le.set _t'1285 (.Vlong x)) m effect.after k writeArgs _ 53 freeWrite argsEval body
  rw [(source).2]
  exact ⟨_,first.trans (skip.trans call)⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddWrite
