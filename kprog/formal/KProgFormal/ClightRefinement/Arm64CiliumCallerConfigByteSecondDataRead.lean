import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondDataPointer
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondCopyPath

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondDataRead
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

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
    let pointer ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteSecondDataPointer.continuation CC.Cont.Kstop)) none
    let localCont ← peel pointer ``CC.Cont.Kseq 2
    let byte ← peel localCont[1]! ``CC.Cont.Kloop1 3
    let selected ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteSecondDataSelect.continuation CC.Cont.Kstop)) none
    let next ← peel selected ``CC.Cont.Kseq 2
    let main ← peel next[1]! ``CC.Cont.Kloop1 3
    let outer ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteSecondDataTag.continuation CC.Cont.Kstop)) none
    let tail ← peel outer ``CC.Cont.Kseq 2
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
    Arm64CiliumCallerConfigByteSecondDataPointer.continuation (Arm64CiliumCallerConfigByteSecondDataSelect.continuation (Arm64CiliumCallerConfigByteSecondDataTag.continuation k)) =
      .Kseq setResult (.Kloop1 byteBody .Sbreak
        (.Kseq setMemory (.Kloop1 defaultBody .Sbreak (.Kseq tail k)))) := rfl

theorem source : setResult = .Sset ___a64_mrd_value__3 (.Etempvar ___kprog_a64_lb_value__11 CC.tulong) ∧
    setMemory = .Sset ___a64_memory_value__3 (.Etempvar ___a64_mrd_value__3 CC.tulong) ∧
    tail = .Sset ___a64_load_value__1 (.Etempvar ___a64_memory_value__3 CC.tulong) := ⟨rfl,rfl,rfl⟩
noncomputable def resultEnv (le : CC.TempEnv) (value : BitVec 8) : CC.TempEnv :=
  let copied := Arm64CiliumCallerConfigByteSecondCopyRead.resultEnv le value
  let actual := copied.set ___a64_mrd_value__3 (.Vlong (value.setWidth 64))
  (actual.set ___a64_memory_value__3 (.Vlong (value.setWidth 64))).set ___a64_load_value__1 (.Vlong (value.setWidth 64))

/-- Actual result temporaries, exposed by definitional equality to prove frames.
The accepted executions and source AST are unchanged. -/
private theorem select_env (le : CC.TempEnv) (xdp abi : BitVec 8) :
    Arm64CiliumCallerConfigByteSecondDataSelect.resultEnv le xdp abi =
      ((((((le.set ___a64_mrd_tag__3 (.Vint 6)).set _t'870 (.Vint (0#32))).set _t'870 (.Vint (0#32))).set
        _t'868 (.Vint (0#32))).set _t'869 (.Vint (0#32))).set
        _t'866 (.Vint (0#32))).set _t'867 (.Vint (0#32)) := rfl
private theorem pointer_env (le : CC.TempEnv) (cell src : CC.Block) :
    Arm64CiliumCallerConfigByteSecondDataPointer.resultEnv le cell src =
      ((((((((le.set ___a64_l_reg__122 (.Vlong (8#64))).set _t'14051 (.Vptr cell 0)).set
        _t'14052 (.Vptr src 0)).set _t'865 (.Vptr src 0)).set _t'865 (.Vptr src 0)).set
        ___a64_mrd_pointer__15 (.Vptr src 0)).set ___kprog_a64_lb_addr__11 (.Vptr src 0)).set
        ___kprog_a64_lb_width__11 (.Vint (1#32))) := rfl

/-- Execute every ORIGINAL continuation after the real memcpy/local read.
All three scalar assignments and both nested loop exits use the actual
post-copy memory, without a heap identity or a completed LOAD premise. -/
theorem finish (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (value : BitVec 8) :
    InternalRun ge 10
      (.State procedure .Sskip
        (Arm64CiliumCallerConfigByteSecondDataPointer.continuation (Arm64CiliumCallerConfigByteSecondDataSelect.continuation (Arm64CiliumCallerConfigByteSecondDataTag.continuation k)))
        e (Arm64CiliumCallerConfigByteSecondCopyRead.resultEnv le value) memory)
      (.State procedure .Sskip k e (resultEnv le value) memory) := by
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
        simp only [CC.doStep,CC.doEvalExpr,Arm64CiliumCallerConfigByteSecondCopyRead.resultEnv,CC.PTree.gss] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

/-- Compose current dispatch32, pointer/setup33, actual memcpy/read11
and continuation10. The SAME storebytes witness supplies the actual
post-memory. Every runtime observation is a current load or local binding. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (xdpBlock abiBlock table cell src dst : CC.Block) (xdp abi value : BitVec 8)
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdpBlock,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned memory xdpBlock 0 = some (.Vint (xdp.setWidth 32)))
    (abiBinding : e.get ___a64_sim_abi_kind = some (abiBlock,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned memory abiBlock 0 = some (.Vint (abi.setWidth 32)))
    (tag : le.get ___a64_memory_tag__3 = some (.Vint 6))
    (selected : le.get ___a64_memory_source__3 = some (.Vint 3))
    (binding : e.get ___a64_cells = some (table,CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (.Vptr cell 0))
    (stored : CC.Mem.load .Mint64 memory cell 0 = some (.Vptr src 0))
    (width : le.get ___a64_l_width__5 = some (.Vint (1#32)))
    (offset : le.get ___a64_memory_off__3 = some (.Vlong 0))
    (read : CC.Mem.loadbytes memory src 0 1 = some [.Byte value])
    (right : CC.Mem.validAccess memory .Mint8unsigned dst 0 .Writable = true)
    (localBinding : e.get ___kprog_c_load_value__51 = some (dst,CC.tuchar)) :
    ∃ effect : Arm64CiliumCallerConfigByteCopy.Stores memory src dst,
      effect.value = .Byte value ∧
      CC.Star (CC.Step2 ge) (.State procedure Arm64CiliumCallerConfigByteSecondDataTag.rest (Arm64CiliumCallerConfigByteSecondDataTag.continuation k) e le memory) CC.E0
        (.State procedure .Sskip k e
          (resultEnv (Arm64CiliumCallerConfigByteSecondDataPointer.resultEnv
            (Arm64CiliumCallerConfigByteSecondDataSelect.resultEnv le xdp abi) cell src) value) effect.after) := by
  let current := Arm64CiliumCallerConfigByteSecondDataSelect.resultEnv le xdp abi
  let loaded := Arm64CiliumCallerConfigByteSecondDataPointer.resultEnv current cell src
  have actualWidth : current.get ___a64_l_width__5 = some (.Vint (1#32)) := by
    simp (disch := decide +kernel) only [current,select_env,CC.PTree.gso]
    exact width
  have actualOffset : loaded.get ___a64_memory_off__3 = some (.Vlong 0) := by
    simp (disch := decide +kernel) only [loaded,current,pointer_env,select_env,CC.PTree.gso]
    exact offset
  have dispatch := Arm64CiliumCallerConfigByteSecondDataSelect.execute e le memory (Arm64CiliumCallerConfigByteSecondDataTag.continuation k) xdpBlock abiBlock xdp abi
    xdpBinding xdpRead abiBinding abiRead tag selected
  have pointer := Arm64CiliumCallerConfigByteSecondDataPointer.execute e current memory
    (Arm64CiliumCallerConfigByteSecondDataSelect.continuation (Arm64CiliumCallerConfigByteSecondDataTag.continuation k)) table cell src binding slot stored actualWidth
  obtain ⟨effect,byte,copied⟩ := Arm64CiliumCallerConfigByteSecondCopyPath.execute e loaded
    (Arm64CiliumCallerConfigByteSecondDataPointer.continuation (Arm64CiliumCallerConfigByteSecondDataSelect.continuation (Arm64CiliumCallerConfigByteSecondDataTag.continuation k)))
    value read right localBinding (Arm64CiliumCallerConfigByteSecondDataPointer.address current cell src)
    actualOffset (Arm64CiliumCallerConfigByteSecondDataPointer.width current cell src)
  have tail := finish e loaded effect.after k value
  refine ⟨effect,byte,?_⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using
    star_trans (dispatch.trans pointer).sound (star_trans copied tail.sound)

theorem value (le : CC.TempEnv) (byte : BitVec 8) :
    (resultEnv le byte).get ___a64_load_value__1 = some (.Vlong (byte.setWidth 64)) := CC.PTree.gss _ _ _

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondDataRead
