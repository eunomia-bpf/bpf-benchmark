import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigBytePrefix
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVReturnProvider

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteFault
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  call : CC.Stmt
  setFault : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual byte-load kind6 fault call changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigBytePrefix.checks)) none
    let root ← peel original ``CC.Stmt.Ssequence 2
    let choose ← peel root[1]! ``CC.Stmt.Sifthenelse 3
    let body ← peel choose[1]! ``CC.Stmt.Ssequence 2
    let whenZero ← peel body[1]! ``CC.Stmt.Sifthenelse 3
    let group ← peel whenZero[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_byte_fault_parts (← Lean.Meta.mkAppM ``Parts.mk #[group[0]!,group[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_byte_fault_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def call : CC.Stmt := by run_tac cache (← `(parts.call))
private noncomputable def setFault : CC.Stmt := by run_tac cache (← `(parts.setFault))
noncomputable def resultEnv (le : CC.TempEnv) (cell : CC.Block) : CC.TempEnv :=
  let a := (Arm64CiliumCallerConfigBytePrefix.resultEnv le cell).set _t'626 (CC.Val.Vint 1)
  let b := a.set _t'13607 (CC.Val.Vint 1)
  let c := b.set _t'628 (CC.Val.Vint 1)
  let d := c.set _t'629 (CC.Val.Vint 0)
  d.set _t'627 (CC.Val.Vint 1)
noncomputable def continuation (e : CC.Env) (le : CC.TempEnv) (cell : CC.Block) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'625) procedure e (resultEnv le cell)
    (.Kseq setFault (Arm64CiliumCallerConfigBytePrefix.checkContinuation k))

private theorem absent : _native_lab_entry_input ∉ CC.varNames procedure.fn_vars := by decide +kernel
private theorem unshadowed {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) : e.get _native_lab_entry_input = none := by
  cases entered with
  | intro _ _ _ allocated _ =>
    simpa only [CC.emptyEnv,CC.PTree.gempty] using CC.allocVariables_env_other allocated absent

private noncomputable abbrev tagExpr : CC.Expr := .Etempvar ___a64_fault_tag__1 CC.tuchar
private theorem neq4 (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (tag : le.get ___a64_fault_tag__1 = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le m (.Ebinop .One tagExpr (.Econst_int (CC.Integers.Int.repr 4) CC.tuint) CC.tint) = some (CC.Val.Vint 1) := by
  simp only [tagExpr,CC.doEvalExpr,tag]; rfl
private theorem neq7 (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (tag : le.get ___a64_fault_tag__1 = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le m (.Ecast (.Ebinop .One tagExpr (.Econst_int (CC.Integers.Int.repr 7) CC.tuint) CC.tint) CC.tbool) = some (CC.Val.Vint 1) := by
  simp only [tagExpr,CC.doEvalExpr,tag]; rfl
private theorem eq1 (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (tag : le.get ___a64_fault_tag__1 = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le m (.Ecast (.Ebinop .Oeq tagExpr (.Econst_int (CC.Integers.Int.repr 1) CC.tuint) CC.tint) CC.tbool) = some (CC.Val.Vint 0) := by
  simp only [tagExpr,CC.doEvalExpr,tag]; rfl
private theorem eq0 (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (tag : le.get ___a64_fault_tag__1 = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le m (.Ebinop .Oeq tagExpr (.Econst_int (CC.Integers.Int.repr 0) CC.tuint) CC.tint) = some (CC.Val.Vint 0) := by
  simp only [tagExpr,CC.doEvalExpr,tag]; rfl
private theorem not_zero (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (CC.Val.Vint 0)) :
    CC.doEvalExpr ge e le m (.Eunop .Onotbool (.Etempvar id CC.tint) CC.tint) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem not_cast_zero (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (CC.Val.Vint 0)) :
    CC.doEvalExpr ge e le m (.Ecast (.Eunop .Onotbool (.Etempvar id CC.tint) CC.tint) CC.tbool) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem xdp_value (e : CC.Env) (memory : CC.Mem) (block : CC.Block)
    (binding : e.get ___a64_sim_is_xdp = some (block,CC.tuchar))
    (read : CC.Mem.load .Mint8unsigned memory block 0 = some (CC.Val.Vint 1)) (le : CC.TempEnv) :
    CC.doEvalExpr ge e le memory (.Evar ___a64_sim_is_xdp CC.tuchar) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true]
  exact read
private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (id : CC.Ident) (ty : CC.Ty) :
    CC.doEvalExpr ge e le m (.Etempvar id ty) = le.get id := rfl
private theorem bool_int (m : CC.Mem) :
    CC.Cop.boolVal (CC.Val.Vint 0) CC.tint m = some false ∧
    CC.Cop.boolVal (CC.Val.Vint 1) CC.tint m = some true := ⟨rfl,rfl⟩
private theorem bool_byte (m : CC.Mem) :
    CC.Cop.boolVal (CC.Val.Vint 0) CC.tuchar m = some false ∧
    CC.Cop.boolVal (CC.Val.Vint 1) CC.tuchar m = some true := ⟨rfl,rfl⟩

private theorem bool_int_literal (m : CC.Mem) :
    CC.Cop.boolVal (CC.Val.Vint (CC.Integers.Int.repr 0)) CC.tint m = some false ∧
    CC.Cop.boolVal (CC.Val.Vint (CC.Integers.Int.repr 1)) CC.tint m = some true := ⟨rfl,rfl⟩

private theorem frame626 (le : CC.TempEnv) (value : CC.Val) :
    (le.set _t'626 value).get ___a64_fault_tag__1 = le.get ___a64_fault_tag__1 ∧
    (le.set _t'626 value).get ___a64_fault_result__1 = le.get ___a64_fault_result__1 := by
  exact ⟨CC.PTree.gso _ _ _ _ (by decide +kernel : _t'626 ≠ ___a64_fault_tag__1),
    CC.PTree.gso _ _ _ _ (by decide +kernel : _t'626 ≠ ___a64_fault_result__1)⟩
private theorem frame13607 (le : CC.TempEnv) (value : CC.Val) :
    (le.set _t'13607 value).get ___a64_fault_tag__1 = le.get ___a64_fault_tag__1 ∧
    (le.set _t'13607 value).get ___a64_fault_result__1 = le.get ___a64_fault_result__1 := by
  exact ⟨CC.PTree.gso _ _ _ _ (by decide +kernel : _t'13607 ≠ ___a64_fault_tag__1),
    CC.PTree.gso _ _ _ _ (by decide +kernel : _t'13607 ≠ ___a64_fault_result__1)⟩
private theorem frame628 (le : CC.TempEnv) (value : CC.Val) :
    (le.set _t'628 value).get ___a64_fault_tag__1 = le.get ___a64_fault_tag__1 ∧
    (le.set _t'628 value).get ___a64_fault_result__1 = le.get ___a64_fault_result__1 := by
  exact ⟨CC.PTree.gso _ _ _ _ (by decide +kernel : _t'628 ≠ ___a64_fault_tag__1),
    CC.PTree.gso _ _ _ _ (by decide +kernel : _t'628 ≠ ___a64_fault_result__1)⟩
private theorem frame629 (le : CC.TempEnv) (value : CC.Val) :
    (le.set _t'629 value).get ___a64_fault_tag__1 = le.get ___a64_fault_tag__1 ∧
    (le.set _t'629 value).get ___a64_fault_result__1 = le.get ___a64_fault_result__1 := by
  exact ⟨CC.PTree.gso _ _ _ _ (by decide +kernel : _t'629 ≠ ___a64_fault_tag__1),
    CC.PTree.gso _ _ _ _ (by decide +kernel : _t'629 ≠ ___a64_fault_result__1)⟩
private theorem frame627 (le : CC.TempEnv) (value : CC.Val) :
    (le.set _t'627 value).get ___a64_fault_tag__1 = le.get ___a64_fault_tag__1 ∧
    (le.set _t'627 value).get ___a64_fault_result__1 = le.get ___a64_fault_result__1 := by
  exact ⟨CC.PTree.gso _ _ _ _ (by decide +kernel : _t'627 ≠ ___a64_fault_tag__1),
    CC.PTree.gso _ _ _ _ (by decide +kernel : _t'627 ≠ ___a64_fault_result__1)⟩

private theorem initial_tag (le : CC.TempEnv) (cell : CC.Block) :
    (Arm64CiliumCallerConfigBytePrefix.resultEnv le cell).get ___a64_fault_tag__1 = some (CC.Val.Vint 6) := by
  unfold Arm64CiliumCallerConfigBytePrefix.resultEnv
  exact CC.PTree.gss _ _ _
private theorem initial_fault (le : CC.TempEnv) (cell : CC.Block) :
    (Arm64CiliumCallerConfigBytePrefix.resultEnv le cell).get ___a64_fault_result__1 = some (CC.Val.Vint 0) := by
  unfold Arm64CiliumCallerConfigBytePrefix.resultEnv
  rw [CC.PTree.gso _ _ _ _ (by decide +kernel : ___a64_fault_tag__1 ≠ ___a64_fault_result__1),
    CC.PTree.gso _ _ _ _ (by decide +kernel : _t'608 ≠ ___a64_fault_result__1),
    CC.PTree.gso _ _ _ _ (by decide +kernel : _t'608 ≠ ___a64_fault_result__1),
    CC.PTree.gso _ _ _ _ (by decide +kernel : _t'13610 ≠ ___a64_fault_result__1),
    CC.PTree.gso _ _ _ _ (by decide +kernel : _t'13609 ≠ ___a64_fault_result__1),
    CC.PTree.gso _ _ _ _ (by decide +kernel : ___a64_l_reg__78 ≠ ___a64_fault_result__1)]
  exact CC.PTree.gss _ _ _

/-- The real map-value tag6 reaches kind6 input. No external return, no fault-free
heap identity and no completed LOAD result are assumed. -/
theorem execute {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    (memory : CC.Mem) (block cell : CC.Block)
    (binding : e.get ___a64_sim_is_xdp = some (block,CC.tuchar))
    (read : CC.Mem.load .Mint8unsigned memory block 0 = some (CC.Val.Vint 1))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 26
      (.State procedure Arm64CiliumCallerConfigBytePrefix.checks
        (Arm64CiliumCallerConfigBytePrefix.checkContinuation k) e
        (Arm64CiliumCallerConfigBytePrefix.resultEnv le cell) memory)
      (.Callstate Arm64OriginCache.inputFunction [CC.Val.Vint 6] (continuation e le cell k) memory) := by
  obtain ⟨b,symbol,found⟩ := Arm64CiliumCallerMOVReturnProvider.callee_lookup
  have hidden := unshadowed entered
  run_tac do
    for _ in [:25] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic|
        simp only [s_trusted_arm64_arm64_sim_xdp_593,s_trusted_arm64_arm64_sim_xdp_594,s_trusted_arm64_arm64_sim_xdp_610,
          CC.doStep,neq4,neq7,eq1,eq0,not_zero,not_cast_zero,temp_value,CC.typeof,
          (frame626 _ _).1,(frame626 _ _).2,(frame13607 _ _).1,(frame13607 _ _).2,(frame628 _ _).1,(frame628 _ _).2,(frame629 _ _).1,(frame629 _ _).2,(frame627 _ _).1,(frame627 _ _).2,
          xdp_value $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `block) $(Lean.mkIdent `binding) $(Lean.mkIdent `read),
          (bool_int $(Lean.mkIdent `memory)).1,(bool_int $(Lean.mkIdent `memory)).2,
          (bool_int_literal $(Lean.mkIdent `memory)).1,(bool_int_literal $(Lean.mkIdent `memory)).2,
          (bool_byte $(Lean.mkIdent `memory)).1,(bool_byte $(Lean.mkIdent `memory)).2,
          initial_tag,initial_fault,CC.PTree.gss,CC.PTree.gso,
          ite_true,ite_false,Bool.false_eq_true] <;> rfl))
  refine InternalRun.step (mid := .Callstate Arm64OriginCache.inputFunction [CC.Val.Vint 6]
    (continuation e le cell k) memory) trivial ?_ (.refl _)
  apply CC.Step.call (tyargs := [CC.tuint]) (tyres := CC.tulong) (cconv := CC.cc_default) (vf := .Vptr b 0)
  · rfl
  · apply CC.doEvalExpr_sound
    simp only [CC.doEvalExpr,CC.lvalOfVar,hidden,symbol]
    rfl
  · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ rfl
  · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
  · rfl

/-- Compose the original label14 prefix and real kind6 boundary from the
SAME two GOT stores. Their actual readback/frame derives tag6 and both table
and XDP-local reads, rather than assuming a completed reader run. -/
theorem from_got {m before : CC.Mem}
    {words : Arm64CiliumCallerInitializers.Cells false m}
    {tags : Arm64CiliumCallerInitializers.Cells true m}
    {args : List CC.Val} {initial heap : CC.Mem} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial (Arm64CiliumCallerLink.allocation m).1 temps heap)
    (stores : Arm64CiliumCallerGOTWrite.Stores before words tags)
    (table : Arm64CiliumCallerTables.Table true m) (xdp : CC.Block)
    (slot : CC.Mem.load .Mint64 before table.block 64 = some (CC.Val.Vptr (tags.block 8) 0))
    (binding : (Arm64CiliumCallerLink.allocation m).1.get ___a64_sim_is_xdp = some (xdp,CC.tuchar))
    (read : CC.Mem.load .Mint8unsigned before xdp 0 = some (CC.Val.Vint 1))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 73
      (.State procedure Arm64CiliumCallerGOTSource.rest k (Arm64CiliumCallerLink.allocation m).1 le stores.after)
      (.Callstate Arm64OriginCache.inputFunction [CC.Val.Vint 6]
        (continuation (Arm64CiliumCallerLink.allocation m).1 le (tags.block 8) k) stores.after) := by
  have actualSlot := (Arm64CiliumCallerGOTFrames.table_frame stores true table .Mint64 64).trans slot
  have actualTag := (Arm64CiliumCallerGOTWrite.readback stores).2
  have actualXDP := (Arm64CiliumCallerGOTFrames.bound_frame stores binding (by decide +kernel) .Mint8unsigned 0).trans read
  have start_run := Arm64CiliumCallerConfigBytePrefix.execute entered stores.after table.block (tags.block 8)
    table.binding actualSlot actualTag le k
  exact start_run.trans (execute entered stores.after xdp (tags.block 8) binding actualXDP le k)

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteFault
