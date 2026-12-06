import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondDataSelect

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondDataPointer
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  pointer : CC.Stmt
  body : CC.Stmt
  setResult : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual default byte source pointer changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteSecondDataSelect.fallback)) none
    let source ← peel original ``CC.Stmt.Ssequence 2
    let loop ← peel source[1]! ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let width ← peel body[1]! ``CC.Stmt.Ssequence 2
    let tail ← peel width[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_default_byte_pointer_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[source[0]!,loop[0]!,tail[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_default_byte_pointer_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def pointer : CC.Stmt := by run_tac cache (← `(parts.pointer))
private noncomputable def body : CC.Stmt := by run_tac cache (← `(parts.body))
private noncomputable def setResult : CC.Stmt := by run_tac cache (← `(parts.setResult))

theorem source : Arm64CiliumCallerConfigByteSecondDataSelect.fallback =
    .Ssequence pointer (.Sloop body .Sbreak) := rfl
noncomputable def continuation (k : CC.Cont) : CC.Cont :=
  .Kseq setResult (.Kloop1 body .Sbreak k)
private noncomputable def pointerEnv (le : CC.TempEnv) (cell src : CC.Block) : CC.TempEnv :=
  let a := le.set ___a64_l_reg__122 (.Vlong (8#64))
  let b := a.set _t'14051 (.Vptr cell 0)
  let c := b.set _t'14052 (.Vptr src 0)
  let d := c.set _t'865 (.Vptr src 0)
  (d.set _t'865 (.Vptr src 0)).set ___a64_mrd_pointer__15 (.Vptr src 0)
noncomputable def resultEnv (le : CC.TempEnv) (cell src : CC.Block) : CC.TempEnv :=
  ((pointerEnv le cell src).set ___kprog_a64_lb_addr__11 (.Vptr src 0)).set ___kprog_a64_lb_width__11 (.Vint (1#32))

private noncomputable def cellComposite : CC.Composite := by
  run_tac do
    let term ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVReaders.layout.cell)) none
    let type ← Lean.Meta.inferType term
    let rhs := type.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "actual current reader cell layout absent"
    Lean.Elab.Tactic.closeMainGoal `actual_current_pointer_cell rhs.getAppArgs[1]!
private theorem cell_lookup : ge.genv_cenv.get _arm64_sim_gpr = some cellComposite :=
  Arm64CiliumCallerMOVReaders.layout.cell
private theorem pointer_layout : CC.unionFieldOffset ge.genv_cenv _ptr cellComposite.co_members = .OK (0,.Full) := by decide +kernel
private noncomputable abbrev tableExpr : CC.Expr := .Ederef
  (.Ebinop .Oadd (.Evar ___a64_cells (CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (.Ecast (.Etempvar ___a64_l_reg__122 CC.tulong) CC.tuchar)
    (CC.tptr (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)))) (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr))
private noncomputable abbrev valueExpr : CC.Expr := .Efield
  (.Ederef (.Etempvar _t'14051 (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)))
    (.Tunion _arm64_sim_gpr CC.noattr)) _ptr (CC.tptr CC.tvoid)
private theorem table_value (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_cells = some (table,CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (.Vptr cell 0))
    (le : CC.TempEnv) (reg : le.get ___a64_l_reg__122 = some (.Vlong (8#64))) :
    CC.doEvalExpr ge e le memory tableExpr = some (.Vptr cell 0) := by
  simp only [tableExpr,CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,reg]
  change CC.Mem.load .Mint64 memory table 64 = _
  exact slot
private theorem pointer_value (e : CC.Env) (memory : CC.Mem) (cell src : CC.Block)
    (stored : CC.Mem.load .Mint64 memory cell 0 = some (.Vptr src 0))
    (le : CC.TempEnv) (read : le.get _t'14051 = some (.Vptr cell 0)) :
    CC.doEvalExpr ge e le memory valueExpr = some (.Vptr src 0) := by
  simp only [valueExpr,CC.doEvalExpr,read,CC.doDerefLoc,CC.accessMode,CC.typeof,CC.lvalOfField,cell_lookup,pointer_layout]
  change CC.Mem.load .Mint64 memory cell 0 = _
  exact stored
private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 8) CC.tuint) CC.tulong) =
      some (.Vlong (8#64)) := rfl
private theorem eq_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__122 = some (.Vlong (8#64))) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar ___a64_l_reg__122 CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint) = some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem lt_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__122 = some (.Vlong (8#64))) :
    CC.doEvalExpr ge e le memory (.Ebinop .Olt (.Etempvar ___a64_l_reg__122 CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 31) CC.tuint) CC.tint) = some (.Vint (1#32)) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem cast_pointer (src : CC.Block) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (inputTy outputTy : CC.Ty) (read : le.get id = some (.Vptr src 0)) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id (CC.tptr inputTy)) (CC.tptr outputTy)) =
      some (.Vptr src 0) := by simp only [CC.doEvalExpr,read]; rfl
private theorem width_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_width__5 = some (.Vint (1#32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar ___a64_l_width__5 CC.tuchar) CC.tuchar) =
      some (.Vint (1#32)) := by simp only [CC.doEvalExpr,read]; rfl
private theorem width_eq8 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___kprog_a64_lb_width__11 = some (.Vint (1#32))) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar ___kprog_a64_lb_width__11 CC.tuchar)
      (.Econst_int (CC.Integers.Int.repr 8) CC.tuint) CC.tint) = some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem width_ge4 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___kprog_a64_lb_width__11 = some (.Vint (1#32))) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oge (.Etempvar ___kprog_a64_lb_width__11 CC.tuchar)
      (.Econst_int (CC.Integers.Int.repr 4) CC.tuint) CC.tint) = some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident) (ty : CC.Ty) :
    CC.doEvalExpr ge e le memory (.Etempvar id ty) = le.get id := rfl
private theorem bool_int (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (0#32)) CC.tint memory = some false ∧
    CC.Cop.boolVal (.Vint (1#32)) CC.tint memory = some true := ⟨rfl,rfl⟩

/-- Exact reached conditional inside ORIGINAL second width8/4/2 dispatch;
the preceding33 steps already executed its width8 and width4 guards. -/
noncomputable def choice : CC.Stmt := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(body)) none
    let sequence (term : Lean.Expr) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual second byte copy setup changed"
      pure node.getAppArgs
    let address ← sequence original
    let width ← sequence address[1]!
    let tail ← sequence width[1]!
    let mut current := tail[0]!
    for _ in [:2] do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf current)
      unless node.isAppOfArity ``CC.Stmt.Sifthenelse 3 do throwError "actual second byte width dispatch changed"
      current := node.getAppArgs[2]!
    Lean.Elab.Tactic.closeMainGoal `actual_second_pointer_choice current

/-- Actual original default source-pointer walk and width1 memcpy setup. The
current borrowed slot and pointer field are loaded on the reached post-provider
heap; the source block stays distinct from any native address or GOT page. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (table cell src : CC.Block)
    (binding : e.get ___a64_cells = some (table,CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (.Vptr cell 0))
    (stored : CC.Mem.load .Mint64 memory cell 0 = some (.Vptr src 0))
    (width : le.get ___a64_l_width__5 = some (.Vint (1#32))) :
    InternalRun ge 33 (.State procedure Arm64CiliumCallerConfigByteSecondDataSelect.fallback k e le memory)
      (.State procedure choice (continuation k) e (resultEnv le cell src) memory) := by
  have actualWidth : ((pointerEnv le cell src).set ___kprog_a64_lb_addr__11 (.Vptr src 0)).get ___a64_l_width__5 =
      some (.Vint (1#32)) := by
    simp (disch := decide +kernel) only [pointerEnv,CC.PTree.gso]
    exact width
  have widthEvaluation := width_value e ((pointerEnv le cell src).set ___kprog_a64_lb_addr__11 (.Vptr src 0)) memory actualWidth
  simp only [pointerEnv] at widthEvaluation
  rw [source]
  run_tac do
    for _ in [:33] do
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
        simp only [CC.doStep,reg_value,eq_value,lt_value,(cast_pointer $(Lean.mkIdent `src)),temp_value,CC.typeof,
          width_eq8,width_ge4,($(Lean.mkIdent `widthEvaluation)),CC.PTree.gss,CC.PTree.gso,
          table_value $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `table) $(Lean.mkIdent `cell) $(Lean.mkIdent `binding) $(Lean.mkIdent `slot),
          pointer_value $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `cell) $(Lean.mkIdent `src) $(Lean.mkIdent `stored),
          (bool_int $(Lean.mkIdent `memory)).1,(bool_int $(Lean.mkIdent `memory)).2,
          ite_true,ite_false,Bool.false_eq_true] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

theorem address (le : CC.TempEnv) (cell src : CC.Block) :
    (resultEnv le cell src).get ___kprog_a64_lb_addr__11 = some (.Vptr src 0) := by
  unfold resultEnv
  rw [CC.PTree.gso _ _ _ _ (by decide +kernel : ___kprog_a64_lb_width__11 ≠ ___kprog_a64_lb_addr__11)]
  exact CC.PTree.gss _ _ _
theorem width (le : CC.TempEnv) (cell src : CC.Block) :
    (resultEnv le cell src).get ___kprog_a64_lb_width__11 = some (.Vint (1#32)) := CC.PTree.gss _ _ _

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondDataPointer
