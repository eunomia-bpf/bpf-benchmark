import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfPre

set_option Elab.async false
set_option maxRecDepth 10000
set_option maxHeartbeats 1000000

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfReadHead
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)
open Arm64CiliumCallerConfigHalfPre

variable (world : CC.CGenv)

private structure Parts where
  body : CC.Stmt
  rest : CC.Stmt
  mbo : CC.Stmt
  setOff : CC.Stmt
  tagLoop : CC.Stmt
  srcLoop : CC.Stmt
  prep : CC.Stmt
  route : CC.Stmt
  setValue : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label30 memory access changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigHalfPre.access)) none
    let a ← peel original ``CC.Stmt.Ssequence 2
    let loop ← peel a[0]! ``CC.Stmt.Sloop 2
    let b1 ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let r2 ← peel b1[1]! ``CC.Stmt.Ssequence 2
    let r3 ← peel r2[1]! ``CC.Stmt.Ssequence 2
    let r4 ← peel r3[1]! ``CC.Stmt.Ssequence 2
    let r5 ← peel r4[0]! ``CC.Stmt.Ssequence 2
    let xdp ← peel r5[1]! ``CC.Stmt.Sifthenelse 3
    let abi ← peel xdp[2]! ``CC.Stmt.Ssequence 2
    let choice ← peel abi[1]! ``CC.Stmt.Sifthenelse 3
    let data ← peel choice[2]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_half_read_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[loop[0]!,a[1]!,b1[0]!,r2[0]!,r3[0]!,data[0]!,r5[0]!,r5[1]!,r4[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_half_read_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def body : CC.Stmt := by run_tac cache (← `(parts.body))
noncomputable def rest : CC.Stmt := by run_tac cache (← `(parts.rest))
noncomputable def mbo : CC.Stmt := by run_tac cache (← `(parts.mbo))
noncomputable def setOff : CC.Stmt := by run_tac cache (← `(parts.setOff))
noncomputable def tagLoop : CC.Stmt := by run_tac cache (← `(parts.tagLoop))
noncomputable def srcLoop : CC.Stmt := by run_tac cache (← `(parts.srcLoop))
noncomputable def prep : CC.Stmt := by run_tac cache (← `(parts.prep))
noncomputable def route : CC.Stmt := by run_tac cache (← `(parts.route))
noncomputable def setValue : CC.Stmt := by run_tac cache (← `(parts.setValue))

theorem source : Arm64CiliumCallerConfigHalfPre.access = .Ssequence (.Sloop body .Sbreak) rest ∧
    body = .Ssequence mbo (.Ssequence setOff (.Ssequence tagLoop
      (.Ssequence (.Ssequence prep route) setValue))) := ⟨rfl,rfl⟩

noncomputable def mboEnv (le : CC.TempEnv) : CC.TempEnv :=
  let a := (le.set _t'1398 (.Vint 0)).set ___a64_mbo_has_index__28 (.Vint 0)
  let b := (a.set _t'1399 (.Vint 1)).set ___a64_mbo_isrc__28 (.Vint 1)
  let c := (b.set ___a64_mbo_imm__28 (.Vlong 12)).set ___a64_mbo_index__28 (.Vlong 0)
  let d := (c.set ___kprog_a64_mbo_imm__28 (.Vlong 12)).set ___kprog_a64_mbo_index__28 (.Vlong 0)
  let f := ((d.set _t'1408 (.Vint 0)).set _t'1409 (.Vint 0)).set ___kprog_a64_mbo_prepost__28 (.Vint 0)
  let g := (f.set _t'1410 (.Vint 0)).set ___kprog_a64_mbo_has_index__28 (.Vint 0)
  let h := (g.set _t'1411 (.Vlong 12)).set ___kprog_a64_mbo_base__28 (.Vlong 12)
  let j := (h.set ___kprog_a64_mbo_result__28 (.Vlong 12)).set ___a64_mbo_result__28 (.Vlong 12)
  j.set ___a64_memory_off__6 (.Vlong 12)

/-- The original immediate-address calculation computes the packet offset 12. -/
theorem mbo_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ n, InternalRun world n (.State procedure mbo k e le memory)
      (.State procedure .Sskip k e (mboEnv le) memory) := by
  half_walk [] [] []

theorem mbo_value (le : CC.TempEnv) :
    (mboEnv le).get ___a64_memory_off__6 = some (.Vlong 12) := CC.PTree.gss _ _ _
theorem mbo_width (le : CC.TempEnv) :
    (mboEnv le).get ___a64_l_width__9 = le.get ___a64_l_width__9 := by
  simp (disch := decide +kernel) only [mboEnv,CC.PTree.gso]

theorem setOff_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (off : le.get ___a64_memory_off__6 = some (.Vlong (12#64))) :
    ∃ n, InternalRun world n (.State procedure setOff k e le memory)
      (.State procedure .Sskip k e (le.set ___a64_memory_off__6 (.Vlong (12#64))) memory) := by
  half_walk [] [] [off]

private theorem pointer_value (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 72 = some (CC.Val.Vptr cell 0))
    (le : CC.TempEnv) (reg : le.get ___a64_l_reg__207 = some (CC.Val.Vlong 9)) :
    CC.doEvalExpr world e le memory (.Ederef
      (.Ebinop .Oadd (.Evar ___a64_tag_cells (CC.tarray (CC.tptr CC.tuchar) 31))
        (.Ecast (.Etempvar ___a64_l_reg__207 CC.tulong) CC.tuchar)
        (CC.tptr (CC.tptr CC.tuchar))) (CC.tptr CC.tuchar)) = some (CC.Val.Vptr cell 0) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,reg]
  change CC.Mem.load .Mint64 memory table 72 = _
  exact slot
private theorem tag_value (e : CC.Env) (memory : CC.Mem) (cell : CC.Block)
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (CC.Val.Vint 2))
    (le : CC.TempEnv) (read : le.get _t'13614 = some (CC.Val.Vptr cell 0)) :
    CC.doEvalExpr world e le memory (.Ederef (.Etempvar _t'13614 (CC.tptr CC.tuchar)) CC.tuchar) = some (CC.Val.Vint 2) := by
  simp only [CC.doEvalExpr,read]
  exact stored
private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr world e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 9) CC.tuint) CC.tulong) =
      some (CC.Val.Vlong 9) := rfl
noncomputable def tagEnv (le : CC.TempEnv) (cell : CC.Block) : CC.TempEnv :=
  let a := (le.set ___a64_l_reg__207 (.Vlong 9)).set _t'13614 (.Vptr cell 0)
  let b := ((a.set _t'13615 (.Vint 2)).set _t'1412 (.Vint 2)).set _t'1412 (.Vint 2)
  b.set ___a64_memory_tag__6 (.Vint 2)

/-- X9's actual tag-cell reader produces the packet-data tag 2. -/
theorem tag_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (table cell : CC.Block) (k : CC.Cont)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 72 = some (.Vptr cell 0))
    (tag : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint 2)) :
    ∃ n, InternalRun world n (.State procedure tagLoop k e le memory)
      (.State procedure .Sskip k e (tagEnv le cell) memory) := by
  half_walk [] [CC.PTree.gss,reg_value world,pointer_value world e memory table cell binding slot,tag_value world e memory cell tag] []

noncomputable def srcEnv (le : CC.TempEnv) : CC.TempEnv :=
  (((le.set _t'1440 (.Vint 0)).set _t'1439 (.Vint 0)).set _t'1438 (.Vint 0)).set
    ___kprog_a64_md_src__6 (.Vint 3) |>.set ___a64_memory_source__6 (.Vint 3)

/-- Tag 2 selects the original data-read source 3. -/
theorem src_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (tag : le.get ___a64_memory_tag__6 = some (.Vint 2)) :
    ∃ n, InternalRun world n (.State procedure srcLoop k e le memory)
      (.State procedure .Sskip k e (srcEnv le) memory) := by
  half_walk [] [CC.PTree.gss] [tag]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfReadHead
