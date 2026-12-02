import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextWidth
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfPre
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfNumericPointer

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextALU
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)
open Arm64CiliumCallerConfigHalfPre
variable (world : CC.CGenv)

private structure Parts where
  width : CC.Stmt
  lhs : CC.Stmt
  rhs : CC.Stmt
  op : CC.Stmt
  tag : CC.Stmt
  alu : CC.Stmt
  tests : CC.Stmt
  add : CC.Stmt

private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node <- Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label34 ALU source changed"
      pure node.getAppArgs
    let mut rest <- Lean.Elab.Term.elabTerm (← `(s_trusted_arm64_arm64_sim_xdp_1516)) none
    let mut fields : Array Lean.Expr := #[]
    for _ in [:6] do
      let row <- peel rest ``CC.Stmt.Ssequence 2
      fields := fields.push row[0]!
      rest := row[1]!
    fields := fields.push rest
    let loop <- peel fields[5]! ``CC.Stmt.Sloop 2
    let initial <- peel loop[0]! ``CC.Stmt.Ssequence 2
    let tail <- peel initial[1]! ``CC.Stmt.Ssequence 2
    let branch <- peel tail[0]! ``CC.Stmt.Sswitch 2
    let cases <- peel branch[1]! ``CC.LStmts.LScons 3
    let first <- peel cases[1]! ``CC.Stmt.Ssequence 2
    fields := fields.push first[0]!
    Lean.Elab.Tactic.closeMainGoal `actual_next_alu_parts (← Lean.Meta.mkAppM ``Parts.mk fields)

private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term <- Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_next_alu_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))

noncomputable def aluLoop : CC.Stmt := by run_tac cache (← `(parts.alu))
noncomputable def addition : CC.Stmt := by run_tac cache (← `(parts.add))

noncomputable def width : CC.Stmt := by run_tac cache (← `(parts.width))
noncomputable def lhs : CC.Stmt := by run_tac cache (← `(parts.lhs))
noncomputable def rhs : CC.Stmt := by run_tac cache (← `(parts.rhs))
noncomputable def operation : CC.Stmt := by run_tac cache (← `(parts.op))
noncomputable def tag : CC.Stmt := by run_tac cache (← `(parts.tag))
noncomputable def tests : CC.Stmt := by run_tac cache (← `(parts.tests))

theorem source : s_trusted_arm64_arm64_sim_xdp_1516 =
    .Ssequence width (.Ssequence lhs (.Ssequence rhs
      (.Ssequence operation (.Ssequence tag (.Ssequence aluLoop tests))))) := rfl

theorem add_source : addition = .Sset ___kprog_alu64_res__1
    (.Ebinop .Oadd (.Etempvar ___a64_alu_lhs__1 CC.tulong)
      (.Etempvar ___a64_alu_rhs__1 CC.tulong) CC.tulong) := rfl

/-- The actual original ADD arm executes unsigned 64-bit addition by 34. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (x : BitVec 64)
    (op : le.get ___a64_alu_op__1 = some (.Vint 0))
    (lhs : le.get ___a64_alu_lhs__1 = some (.Vlong x))
    (rhs : le.get ___a64_alu_rhs__1 = some (.Vlong 34)) :
    ∃ count, InternalRun world count (.State procedure aluLoop k e le memory)
      (.State procedure .Sskip k e
        (((le.set ___kprog_alu64_res__1 (.Vlong 0)).set ___kprog_alu64_res__1 (.Vlong (x+34))).set
          ___a64_alu_result__1 (.Vlong (x+34))) memory) := by
  half_walk [aluLoop] [] [op,lhs,rhs,Arm64CiliumCallerConfigHalfNumericPointer.numeric_add34]

/-- The same actual ADD statement has no imported Clight successor for a
block-pointer lhs under unsigned-long arithmetic. This domain stays explicit. -/
theorem pointer_stuck (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (block : CC.Block) (offset : CC.Integers.Ptrofs)
    (lhs : le.get ___a64_alu_lhs__1 = some (.Vptr block offset))
    (rhs : le.get ___a64_alu_rhs__1 = some (.Vlong 34)) :
    CC.doStep world (.State procedure addition k e le memory) = none := by
  rw [add_source]
  simp only [CC.doStep,CC.doEvalExpr,lhs,rhs,
    Arm64CiliumCallerConfigHalfNumericPointer.pointer_add34_has_no_sum]
  rfl

/-- The original pointer-valued unsigned-long ADD also has no relational
Clight successor, for every trace and reached state. -/
theorem pointer_no_step (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (block : CC.Block) (offset : CC.Integers.Ptrofs)
    (lhs : le.get ___a64_alu_lhs__1 = some (.Vptr block offset))
    (rhs : le.get ___a64_alu_rhs__1 = some (.Vlong 34))
    (trace : CC.Trace) (next : CC.State) :
    ¬ CC.Step2 world (.State procedure addition k e le memory) trace next := by
  intro step
  change CC.Step world (CC.FunctionEntry2 world) _ _ _ at step
  rw [add_source] at step
  cases step with
  | set _ _ _ _ _ _ _ _ evaluated =>
    cases evaluated with
    | Ebinop _ _ _ _ _ _ _ left right operation =>
      cases left with
      | Etempvar _ _ _ observed =>
        rw [lhs] at observed
        cases observed
        cases right with
        | Etempvar _ _ _ observed =>
          rw [rhs] at observed
          cases observed
          simp only [CC.typeof,
            Arm64CiliumCallerConfigHalfNumericPointer.pointer_add34_has_no_sum] at operation
          cases operation
        | Elvalue _ _ _ _ _ location _ => cases location
      | Elvalue _ _ _ _ _ location _ => cases location
    | Elvalue _ _ _ _ _ location _ => cases location
  | skip_or_continue_loop1 =>
    rename_i impossible
    rcases impossible with h | h <;> cases h
  | skip_break_switch =>
    rename_i impossible
    rcases impossible with h | h <;> cases h

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextALU
