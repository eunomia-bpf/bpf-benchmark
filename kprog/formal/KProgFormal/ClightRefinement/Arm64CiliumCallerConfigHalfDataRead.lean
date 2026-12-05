import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfDataPointer
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfCopyRead

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfDataRead
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)

variable (world : CC.CGenv)

private structure Parts where
  setResult : CC.Stmt
  byteBody : CC.Stmt
  setMemory : CC.Stmt
  defaultBody : CC.Stmt
  tail : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "original copied byte continuation changed"
      pure node.getAppArgs
    let pointer ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigHalfDataPointer.continuation CC.Cont.Kstop)) none
    let localCont ← peel pointer ``CC.Cont.Kseq 2
    let byte ← peel localCont[1]! ``CC.Cont.Kloop1 3
    let selected ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigHalfDataSelect.continuation CC.Cont.Kstop)) none
    let next ← peel selected ``CC.Cont.Kseq 2
    let main ← peel next[1]! ``CC.Cont.Kloop1 3
    let tail ← peel main[2]! ``CC.Cont.Kseq 2
    Lean.Elab.Tactic.closeMainGoal `actual_copied_byte_continuation_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[localCont[0]!,byte[0]!,next[0]!,main[0]!,tail[0]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_copied_byte_continuation_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def setResult : CC.Stmt := by run_tac cache (← `(parts.setResult))
private noncomputable def byteBody : CC.Stmt := by run_tac cache (← `(parts.byteBody))
private noncomputable def setMemory : CC.Stmt := by run_tac cache (← `(parts.setMemory))
private noncomputable def defaultBody : CC.Stmt := by run_tac cache (← `(parts.defaultBody))
private noncomputable def tail : CC.Stmt := by run_tac cache (← `(parts.tail))
private theorem continuation_source (k : CC.Cont) :
    Arm64CiliumCallerConfigHalfDataPointer.continuation (Arm64CiliumCallerConfigHalfDataSelect.continuation k) =
      .Kseq setResult (.Kloop1 byteBody .Sbreak
        (.Kseq setMemory (.Kloop1 defaultBody .Sbreak (.Kseq tail k)))) := rfl

theorem source : setResult = .Sset ___a64_mrd_value__6 (.Etempvar ___kprog_a64_lb_value__20 CC.tulong) ∧
    setMemory = .Sset ___a64_memory_value__6 (.Etempvar ___a64_mrd_value__6 CC.tulong) ∧
    tail = .Sset ___a64_load_value__2 (.Etempvar ___a64_memory_value__6 CC.tulong) := ⟨rfl,rfl,rfl⟩
noncomputable def resultEnv (le : CC.TempEnv) (lo hi : CC.Byte) : CC.TempEnv :=
  let copied := Arm64CiliumCallerConfigHalfCopyRead.resultEnv le lo hi
  let actual := copied.set ___a64_mrd_value__6 (.Vlong (Arm64CiliumCallerConfigHalfCopyRead.widened lo hi))
  (actual.set ___a64_memory_value__6 (.Vlong (Arm64CiliumCallerConfigHalfCopyRead.widened lo hi))).set ___a64_load_value__2 (.Vlong (Arm64CiliumCallerConfigHalfCopyRead.widened lo hi))

/-- Actual result temporaries, exposed by definitional equality to prove frames.
The accepted executions and source AST are unchanged. -/
theorem select_env (le : CC.TempEnv) (xdp abi : BitVec 8) :
    Arm64CiliumCallerConfigHalfDataSelect.resultEnv le xdp abi =
      let guarded := (((le.set _t'13689 (.Vint (xdp.setWidth 32))).set _t'1468 (.Vint 0)).set
        _t'13681 (.Vint (abi.setWidth 32))).set _t'1467 (.Vint 0)
      let tagged := (Arm64CiliumCallerConfigHalfReadHead.srcEnv guarded).set ___a64_mrd_tag__6 (.Vint 2)
      let numeric := (tagged.set _t'1466 (.Vint 0)).set _t'1466 (.Vint 0)
      (((numeric.set _t'1464 (.Vint 0)).set _t'1465 (.Vint 0)).set _t'1462 (.Vint 0)).set _t'1463 (.Vint 0) := rfl
theorem pointer_env (le : CC.TempEnv) (cell src : CC.Block) :
    Arm64CiliumCallerConfigHalfDataPointer.resultEnv le cell src =
      ((((((((le.set ___a64_l_reg__214 (.Vlong (9#64))).set _t'13649 (.Vptr cell 0)).set
        _t'13650 (.Vptr src 0)).set _t'1461 (.Vptr src 0)).set _t'1461 (.Vptr src 0)).set
        ___a64_mrd_pointer__27 (.Vptr src 0)).set ___kprog_a64_lb_addr__20 (.Vptr src 0)).set
        ___kprog_a64_lb_width__20 (.Vint (2#32))) := rfl

/-- Execute every ORIGINAL continuation after the real memcpy/local read.
All three scalar assignments and both nested loop exits use the actual
post-copy memory, without a heap identity or a completed LOAD premise. -/
theorem finish (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (lo hi : CC.Byte) :
    InternalRun world 10
      (.State procedure .Sskip
        (Arm64CiliumCallerConfigHalfDataPointer.continuation (Arm64CiliumCallerConfigHalfDataSelect.continuation k))
        e (Arm64CiliumCallerConfigHalfCopyRead.resultEnv le lo hi) memory)
      (.State procedure .Sskip k e (resultEnv le lo hi) memory) := by
  rw [continuation_source]
  run_tac do
    for _ in [:10] do
      let goal ← Lean.Elab.Tactic.getMainGoal
      let target ← Lean.Meta.whnf (← goal.getType)
      let state ← Lean.Meta.withTransparency .all (Lean.Meta.whnf target.getAppArgs[2]!)
      let statement ← Lean.Meta.withTransparency .all (Lean.Meta.whnf state.getAppArgs[1]!)
      let normalizedState := Lean.mkAppN state.getAppFn (state.getAppArgs.set! 1 statement)
      let normalizedType := Lean.mkAppN target.getAppFn (target.getAppArgs.set! 2 normalizedState)
      Lean.Elab.Tactic.liftMetaTactic fun current => do pure [← current.change normalizedType]
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic|
        simp only [CC.doStep,CC.doEvalExpr,Arm64CiliumCallerConfigHalfCopyRead.resultEnv,CC.PTree.gss] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

/-- Compose the original runtime dispatch, X9 pointer read, actual width2
memcpy/read and every original continuation on the same storebytes heap. -/
theorem execute (cell_lookup : world.genv_cenv.get _arm64_sim_gpr =
      some Arm64CiliumCallerConfigHalfDataPointer.cellComposite)
    (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (xdpBlock abiBlock table cell src dst : CC.Block) (xdp abi lo hi : CC.Byte)
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdpBlock,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned memory xdpBlock 0 = some (.Vint (xdp.setWidth 32)))
    (abiBinding : e.get ___a64_sim_abi_kind = some (abiBlock,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned memory abiBlock 0 = some (.Vint (abi.setWidth 32)))
    (tag : le.get ___a64_memory_tag__6 = some (.Vint 2))
    (selected : le.get ___a64_memory_source__6 = some (.Vint 3))
    (binding : e.get ___a64_cells = some (table,CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (slot : CC.Mem.load .Mint64 memory table 72 = some (.Vptr cell 0))
    (stored : CC.Mem.load .Mint64 memory cell 0 = some (.Vptr src 0))
    (width : le.get ___a64_l_width__9 = some (.Vint 2))
    (offset : le.get ___a64_memory_off__6 = some (.Vlong 12))
    (read : CC.Mem.loadbytes memory src 12 2 = some [.Byte lo,.Byte hi])
    (right : CC.Mem.validAccess memory .Mint16unsigned dst 0 .Writable = true)
    (localBinding : e.get ___kprog_c_load_value__89 = some (dst,CC.tushort)) :
    ∃ effect : Arm64CiliumCallerConfigHalfCopy.Stores memory src dst,
      effect.lo = .Byte lo ∧ effect.hi = .Byte hi ∧
      CC.Star (CC.Step2 world)
        (.State procedure Arm64CiliumCallerConfigHalfDataSelect.readTail k e le memory) CC.E0
        (.State procedure .Sskip k e
          (resultEnv (Arm64CiliumCallerConfigHalfDataPointer.resultEnv
            (Arm64CiliumCallerConfigHalfDataSelect.resultEnv le xdp abi) cell src) lo hi) effect.after) := by
  let current := Arm64CiliumCallerConfigHalfDataSelect.resultEnv le xdp abi
  let loaded := Arm64CiliumCallerConfigHalfDataPointer.resultEnv current cell src
  have actualWidth : current.get ___a64_l_width__9 = some (.Vint 2) := by
    simp (disch := decide +kernel) only [current,select_env,Arm64CiliumCallerConfigHalfReadHead.srcEnv,CC.PTree.gso]
    exact width
  have actualOffset : loaded.get ___a64_memory_off__6 = some (.Vlong 12) := by
    simp (disch := decide +kernel) only [loaded,current,pointer_env,select_env,Arm64CiliumCallerConfigHalfReadHead.srcEnv,CC.PTree.gso]
    exact offset
  obtain ⟨_,select⟩ := Arm64CiliumCallerConfigHalfDataSelect.execute world e le memory k xdpBlock abiBlock xdp abi
    xdpBinding xdpRead abiBinding abiRead tag selected
  have pointer := Arm64CiliumCallerConfigHalfDataPointer.execute world cell_lookup e current memory
    (Arm64CiliumCallerConfigHalfDataSelect.continuation k) table cell src binding slot stored actualWidth
  let reachedCont := Arm64CiliumCallerConfigHalfDataPointer.continuation
    (Arm64CiliumCallerConfigHalfDataSelect.continuation k)
  obtain ⟨n,choose⟩ := Arm64CiliumCallerConfigHalfDataPointer.choose_two world e loaded memory reachedCont
    (Arm64CiliumCallerConfigHalfDataPointer.width current cell src)
  obtain ⟨effect,low,high,copy⟩ := Arm64CiliumCallerConfigHalfCopyRead.packet_read world e loaded reachedCont lo hi
    read right localBinding (Arm64CiliumCallerConfigHalfDataPointer.address current cell src) actualOffset
  have final := finish world e loaded effect.after k lo hi
  refine ⟨effect,low,high,?_⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using
    star_trans (select.trans (pointer.trans choose)).sound (star_trans copy final.sound)

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfDataRead
