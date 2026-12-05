import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfWrite

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfResultTag
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)
open Arm64CiliumCallerConfigHalfPre

variable (world : CC.CGenv)

private theorem table_value (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 72 = some (CC.Val.Vptr cell 0))
    (le : CC.TempEnv) (reg : le.get ___a64_l_reg__217 = some (CC.Val.Vlong 9)) :
    CC.doEvalExpr world e le memory (.Ederef
      (.Ebinop .Oadd (.Evar ___a64_tag_cells (CC.tarray (CC.tptr CC.tuchar) 31))
        (.Ecast (.Etempvar ___a64_l_reg__217 CC.tulong) CC.tuchar)
        (CC.tptr (CC.tptr CC.tuchar))) (CC.tptr CC.tuchar)) = some (CC.Val.Vptr cell 0) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,reg]
  change CC.Mem.load .Mint64 memory table 72 = _
  exact slot
private theorem tag_value (e : CC.Env) (memory : CC.Mem) (cell : CC.Block)
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (CC.Val.Vint 2))
    (le : CC.TempEnv) (read : le.get _t'13637 = some (CC.Val.Vptr cell 0)) :
    CC.doEvalExpr world e le memory (.Ederef (.Etempvar _t'13637 (CC.tptr CC.tuchar)) CC.tuchar) =
      some (CC.Val.Vint 2) := by
  simp only [CC.doEvalExpr,read]
  exact stored

private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr world e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 9) CC.tuint) CC.tulong) =
      some (.Vlong 9) := rfl

/-- The complete original result-tag loop for the packet halfword read
produces tag0, preserving its width, loaded value and post-copy heap. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 72 = some (.Vptr cell 0))
    (tag : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint 2)) :
    ∃ count reached, InternalRun world count
      (.State procedure Arm64CiliumCallerConfigHalfWrite.tagLoop k e le memory)
      (.State procedure .Sskip k e reached memory) ∧
      reached.get ___a64_load_tag__2 = some (.Vint 0) ∧
      reached.get ___a64_l_width__9 = le.get ___a64_l_width__9 ∧
      reached.get ___a64_load_value__2 = le.get ___a64_load_value__2 ∧
      reached.get ___a64_load_fault__2 = le.get ___a64_load_fault__2 := by
  refine ⟨?count,?reached,?run,?tag,?width,?value,?fault⟩
  case count =>
    run_tac do
      let goal ← Lean.Elab.Tactic.getMainGoal
      goal.assign (← Lean.Meta.mkFreshExprMVar (← goal.getType) (kind := .natural))
      Lean.Elab.Tactic.replaceMainGoal []
  case reached =>
    run_tac do
      let goal ← Lean.Elab.Tactic.getMainGoal
      goal.assign (← Lean.Meta.mkFreshExprMVar (← goal.getType) (kind := .natural))
      Lean.Elab.Tactic.replaceMainGoal []
  case run =>
    half_walk [] [CC.PTree.gss,reg_value world,↓table_value world e memory table cell binding slot,↓tag_value world e memory cell tag] []
  case tag => simp only [CC.PTree.gss] <;> rfl
  case width => simp (disch := decide +kernel) only [CC.PTree.gso]
  case value => simp (disch := decide +kernel) only [CC.PTree.gso]
  case fault => simp (disch := decide +kernel) only [CC.PTree.gso]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfResultTag
