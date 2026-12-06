import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteDataTagLoop

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteDataTag
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  dispatch : CC.Stmt
  tail : CC.Stmt
  xdpGuard : CC.Stmt
  xdpHot : CC.Stmt
  abiGuard : CC.Stmt
  abiHot : CC.Stmt
  choose : CC.Stmt
  chooseBody : CC.Stmt
  rest : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual byte data selector changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteDataRoute.tail)) none
    let route ← peel original ``CC.Stmt.Ssequence 2
    let dispatch ← peel route[0]! ``CC.Stmt.Ssequence 2
    let xdp ← peel dispatch[1]! ``CC.Stmt.Sifthenelse 3
    let next ← peel xdp[2]! ``CC.Stmt.Ssequence 2
    let abi ← peel next[1]! ``CC.Stmt.Sifthenelse 3
    let selected ← peel abi[2]! ``CC.Stmt.Ssequence 2
    let loop ← peel selected[0]! ``CC.Stmt.Sloop 2
    Lean.Elab.Tactic.closeMainGoal `actual_data_source_choice_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[route[0]!,route[1]!,dispatch[0]!,xdp[1]!,next[0]!,abi[1]!,selected[0]!,loop[0]!,selected[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_data_source_choice_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def dispatch : CC.Stmt := by run_tac cache (← `(parts.dispatch))
private noncomputable def tail : CC.Stmt := by run_tac cache (← `(parts.tail))
private noncomputable def xdpGuard : CC.Stmt := by run_tac cache (← `(parts.xdpGuard))
private noncomputable def xdpHot : CC.Stmt := by run_tac cache (← `(parts.xdpHot))
private noncomputable def abiGuard : CC.Stmt := by run_tac cache (← `(parts.abiGuard))
private noncomputable def abiHot : CC.Stmt := by run_tac cache (← `(parts.abiHot))
noncomputable def choose : CC.Stmt := by run_tac cache (← `(parts.choose))
private noncomputable def chooseBody : CC.Stmt := by run_tac cache (← `(parts.chooseBody))
noncomputable def rest : CC.Stmt := by run_tac cache (← `(parts.rest))
noncomputable def continuation (k : CC.Cont) : CC.Cont := .Kseq tail k

theorem source : Arm64CiliumCallerConfigByteDataRoute.tail = .Ssequence dispatch tail ∧
    choose = .Sloop chooseBody .Sbreak ∧
    dispatch = .Ssequence xdpGuard (.Sifthenelse (.Etempvar _t'715 CC.tint) xdpHot
      (.Ssequence abiGuard (.Sifthenelse (.Etempvar _t'714 CC.tint) abiHot (.Ssequence choose rest)))) := ⟨rfl,rfl,rfl⟩
noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  let a := le.set _t'699 (CC.Val.Vint 0)
  let b := a.set _t'698 (CC.Val.Vint 0)
  let c := b.set _t'697 (CC.Val.Vint 0)
  (c.set ___kprog_a64_md_src__2 (CC.Val.Vint 3)).set ___a64_memory_source__2 (CC.Val.Vint 3)
private noncomputable def guardEnv (le : CC.TempEnv) (xdp abi : BitVec 8) : CC.TempEnv :=
  ((((le.set _t'14133 (.Vint (xdp.setWidth 32))).set _t'715 (.Vint (0#32))).set
    _t'14125 (.Vint (abi.setWidth 32))).set _t'714 (.Vint (0#32)))

private theorem frame653 (le : CC.TempEnv) (v : CC.Val) :
    (le.set _t'699 v).get ___a64_memory_tag__2 = le.get ___a64_memory_tag__2 :=
  CC.PTree.gso _ _ _ _ (by decide +kernel : _t'699 ≠ ___a64_memory_tag__2)
private theorem frame652 (le : CC.TempEnv) (v : CC.Val) :
    (le.set _t'698 v).get ___a64_memory_tag__2 = le.get ___a64_memory_tag__2 :=
  CC.PTree.gso _ _ _ _ (by decide +kernel : _t'698 ≠ ___a64_memory_tag__2)
private theorem frame651 (le : CC.TempEnv) (v : CC.Val) :
    (le.set _t'697 v).get ___a64_memory_tag__2 = le.get ___a64_memory_tag__2 :=
  CC.PTree.gso _ _ _ _ (by decide +kernel : _t'697 ≠ ___a64_memory_tag__2)
private theorem eq_literal (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Econst_int (CC.Integers.Int.repr 8) CC.tuint)
      (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint) = some (CC.Val.Vint 0) := rfl
private theorem tag_eq4 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_memory_tag__2 = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le memory (.Ecast (.Ebinop .Oeq (.Etempvar ___a64_memory_tag__2 CC.tuchar)
      (.Econst_int (CC.Integers.Int.repr 4) CC.tuint) CC.tint) CC.tbool) = some (CC.Val.Vint 0) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem tag_eq1 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_memory_tag__2 = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar ___a64_memory_tag__2 CC.tuchar)
      (.Econst_int (CC.Integers.Int.repr 1) CC.tuint) CC.tint) = some (CC.Val.Vint 0) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem tag_eq7 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_memory_tag__2 = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar ___a64_memory_tag__2 CC.tuchar)
      (.Econst_int (CC.Integers.Int.repr 7) CC.tuint) CC.tint) = some (CC.Val.Vint 0) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem three (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 3) CC.tuint) CC.tuchar) =
      some (CC.Val.Vint 3) := rfl
private theorem cast_three (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___kprog_a64_md_src__2 = some (CC.Val.Vint 3)) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar ___kprog_a64_md_src__2 CC.tuchar) CC.tuchar) =
      some (CC.Val.Vint 3) := by simp only [CC.doEvalExpr,read]; rfl
private theorem bool_literal (memory : CC.Mem) :
    CC.Cop.boolVal (CC.Val.Vint (CC.Integers.Int.repr 0)) CC.tint memory = some false := rfl

/-- The ORIGINAL tag6 selector chooses memory source3, independently of width.
The actual source interpreter proves the result, rather than assuming a selected
branch or supplying an entire reader execution. -/
private theorem selector_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (read : le.get ___a64_memory_tag__2 = some (CC.Val.Vint 6)) :
    InternalRun ge 22 (.State procedure choose k e le memory)
      (.State procedure .Sskip k e (resultEnv le) memory) := by
  rw [source.2.1]
  run_tac do
    for _ in [:22] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic|
        simp only [chooseBody,s_trusted_arm64_arm64_sim_xdp_690,s_trusted_arm64_arm64_sim_xdp_691,
          s_trusted_arm64_arm64_sim_xdp_692,s_trusted_arm64_arm64_sim_xdp_693,
          CC.doStep,eq_literal,tag_eq4,tag_eq1,tag_eq7,three,cast_three,temp_value,CC.typeof,
          frame653,frame652,frame651,($(Lean.mkIdent `read)),
          (bools $(Lean.mkIdent `memory)).1,(bools $(Lean.mkIdent `memory)).2,
          bool_literal,CC.PTree.gss,CC.PTree.gso,ite_true,ite_false,Bool.false_eq_true] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

private theorem byte_read (e : CC.Env) (memory : CC.Mem) (block : CC.Block) (id : CC.Ident) (value : BitVec 8)
    (binding : e.get id = some (block,CC.tuchar))
    (stored : CC.Mem.load .Mint8unsigned memory block 0 = some (.Vint (value.setWidth 32))) (le : CC.TempEnv) :
    CC.doEvalExpr ge e le memory (.Evar id CC.tuchar) = some (.Vint (value.setWidth 32)) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true]
  exact stored
private theorem byte_bool (memory : CC.Mem) : ∀ value : BitVec 8,
    CC.Cop.boolVal (.Vint (value.setWidth 32)) CC.tuchar memory = some (value != (0#8)) := by
  change ∀ value : BitVec 8, some (!(value.setWidth 32 == (0#32))) = some (value != (0#8))
  decide +kernel
private theorem abi_values (memory : CC.Mem) : ∀ value : BitVec 8,
    CC.Cop.semBinaryOperation ge.genv_cenv .Oeq (.Vint (value.setWidth 32)) CC.tuchar
      (.Vint (CC.Integers.Int.repr 1)) CC.tuint memory =
      some (.Vint (if value == (1#8) then 1 else (0#32))) := by
  change ∀ value : BitVec 8, some (CC.Val.ofBool (value.setWidth 32 == (1#32))) =
    some (CC.Val.Vint (if value == (1#8) then 1 else (0#32)))
  decide +kernel

private theorem abi_compare (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (value : BitVec 8)
    (read : le.get _t'14125 = some (.Vint (value.setWidth 32))) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar _t'14125 CC.tuchar)
      (.Econst_int (CC.Integers.Int.repr 1) CC.tuint) CC.tint) =
      some (.Vint (if value == (1#8) then 1 else (0#32))) := by
  simp only [CC.doEvalExpr,read,CC.typeof]
  exact abi_values memory value
private theorem tag_cast_eq1 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_memory_tag__2 = some (.Vint 6)) :
    CC.doEvalExpr ge e le memory (.Ecast (.Ebinop .Oeq (.Etempvar ___a64_memory_tag__2 CC.tuchar)
      (.Econst_int (CC.Integers.Int.repr 1) CC.tuint) CC.tint) CC.tbool) = some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem literal_zero : CC.Integers.Int.repr 0 = (0#32) := rfl

/-- Execute the actual context guards before the tag6 source selector. Both
context bytes are read from the current heap; the original read route remains. -/
theorem source_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (xdpBlock abiBlock : CC.Block) (xdp abi : BitVec 8)
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdpBlock,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned memory xdpBlock 0 = some (.Vint (xdp.setWidth 32)))
    (abiBinding : e.get ___a64_sim_abi_kind = some (abiBlock,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned memory abiBlock 0 = some (.Vint (abi.setWidth 32)))
    (read : le.get ___a64_memory_tag__2 = some (.Vint 6)) :
    InternalRun ge 40 (.State procedure dispatch k e le memory)
      (.State procedure rest k e (resultEnv (guardEnv le xdp abi)) memory) := by
  have abiEvaluation := abi_compare e
    ((((le.set _t'14133 (.Vint (xdp.setWidth 32))).set _t'715 (.Vint (0#32)))).set
      _t'14125 (.Vint (abi.setWidth 32))) memory abi (CC.PTree.gss _ _ _)
  have xdpTag : (le.set _t'14133 (.Vint (xdp.setWidth 32))).get ___a64_memory_tag__2 = some (.Vint 6) := by
    rw [CC.PTree.gso _ _ _ _ (by decide +kernel : _t'14133 ≠ ___a64_memory_tag__2)]
    exact read
  have abiTag : ((((le.set _t'14133 (.Vint (xdp.setWidth 32))).set _t'715 (.Vint (0#32))).set
      _t'14125 (.Vint (abi.setWidth 32)))).get ___a64_memory_tag__2 = some (.Vint 6) := by
    simp (disch := decide +kernel) only [CC.PTree.gso]
    exact read
  have xdpTagEvaluation := tag_cast_eq1 e _ memory xdpTag
  have abiTagEvaluation := tag_cast_eq1 e _ memory abiTag
  have guarded : InternalRun ge 17 (.State procedure dispatch k e le memory)
      (.State procedure choose (.Kseq rest k) e (guardEnv le xdp abi) memory) := by
    rw [source.2.2]
    cases xdpCase : (xdp != (0#8)) <;> cases abiCase : (abi == (1#8))
    all_goals
      run_tac do
        for _ in [:17] do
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
            simp (disch := decide +kernel) only [CC.doStep,temp_value,literal_zero,CC.typeof,CC.PTree.gss,CC.PTree.gso,
              byte_read $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `xdpBlock) ___a64_sim_is_xdp $(Lean.mkIdent `xdp) $(Lean.mkIdent `xdpBinding) $(Lean.mkIdent `xdpRead),
              byte_read $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `abiBlock) ___a64_sim_abi_kind $(Lean.mkIdent `abi) $(Lean.mkIdent `abiBinding) $(Lean.mkIdent `abiRead),
              byte_bool,($(Lean.mkIdent `abiEvaluation)),($(Lean.mkIdent `xdpTagEvaluation)),($(Lean.mkIdent `abiTagEvaluation)),($(Lean.mkIdent `read)),($(Lean.mkIdent `xdpCase)),($(Lean.mkIdent `abiCase)),
              (bools $(Lean.mkIdent `memory)).1,(bools $(Lean.mkIdent `memory)).2,bool_literal,
              ite_true,ite_false,Bool.false_eq_true] <;> rfl))
        Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))
  have tag : (guardEnv le xdp abi).get ___a64_memory_tag__2 = some (.Vint 6) := by
    simp (disch := decide +kernel) only [guardEnv,CC.PTree.gso]
    exact read
  have selected := selector_run e (guardEnv le xdp abi) memory (.Kseq rest k) tag
  have leave : InternalRun ge 1
      (.State procedure .Sskip (.Kseq rest k) e (resultEnv (guardEnv le xdp abi)) memory)
      (.State procedure rest k e (resultEnv (guardEnv le xdp abi)) memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  exact guarded.trans (selected.trans leave)

/-- Compose the borrowed-tag read, actual context guards and current selector.
The original data-read route and outer continuation remain at the boundary. -/
theorem execute (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (CC.Val.Vptr cell 0))
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (CC.Val.Vint 6))
    (xdpBlock abiBlock : CC.Block) (xdp abi : BitVec 8)
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdpBlock,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned memory xdpBlock 0 = some (.Vint (xdp.setWidth 32)))
    (abiBinding : e.get ___a64_sim_abi_kind = some (abiBlock,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned memory abiBlock 0 = some (.Vint (abi.setWidth 32)))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 63
      (.State procedure Arm64CiliumCallerConfigByteDataRoute.tag
        (.Kseq Arm64CiliumCallerConfigByteDataRoute.tail k) e le memory)
      (.State procedure rest (continuation k) e (resultEnv (guardEnv (tagEnv le cell) xdp abi)) memory) := by
  have first := tag_run e memory table cell binding slot stored le (.Kseq Arm64CiliumCallerConfigByteDataRoute.tail k)
  have enter : InternalRun ge 2
      (.State procedure .Sskip (.Kseq Arm64CiliumCallerConfigByteDataRoute.tail k) e (tagEnv le cell) memory)
      (.State procedure dispatch (continuation k) e (tagEnv le cell) memory) := by
    rw [source.1]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))
  have selected := source_run e (tagEnv le cell) memory (continuation k)
    xdpBlock abiBlock xdp abi xdpBinding xdpRead abiBinding abiRead (CC.PTree.gss _ _ _)
  exact first.trans (enter.trans selected)

theorem value (le : CC.TempEnv) :
    (resultEnv le).get ___a64_memory_source__2 = some (CC.Val.Vint 3) := CC.PTree.gss _ _ _

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteDataTag
