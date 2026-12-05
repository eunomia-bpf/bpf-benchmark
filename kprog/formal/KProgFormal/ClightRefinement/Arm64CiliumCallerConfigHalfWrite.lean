import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfDataRead
import KProgFormal.Clight.Arm64Program

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfWrite
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)
open Arm64CiliumCallerConfigHalfPre

variable (world : CC.CGenv)

private structure Parts where
  tagLoop : CC.Stmt
  rest : CC.Stmt
  preserve : CC.Stmt
  choice : CC.Stmt
  scalar : CC.Stmt
  post : CC.Stmt
  tail : CC.Stmt
  start : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label30 write tail changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigHalfReadHead.rest)) none
    let r1 ← peel original ``CC.Stmt.Ssequence 2
    let r2 ← peel r1[1]! ``CC.Stmt.Ssequence 2
    let original ← Lean.Elab.Term.elabTerm (← `(s_trusted_arm64_arm64_sim_xdp_1519)) none
    let mut outer := original
    for _ in [:3] do
      let row ← peel outer ``CC.Stmt.Ssequence 2
      outer := row[1]!
    let fault ← peel outer ``CC.Stmt.Ssequence 2
    let tail ← peel fault[1]! ``CC.Stmt.Ssequence 2
    let write ← peel tail[0]! ``CC.Stmt.Ssequence 2
    let choice ← peel write[1]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_half_write_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[r1[0]!,r1[1]!,r2[0]!,tail[0]!,choice[2]!,tail[1]!,fault[1]!,outer])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_half_write_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def tagLoop : CC.Stmt := by run_tac cache (← `(parts.tagLoop))
noncomputable def rest : CC.Stmt := by run_tac cache (← `(parts.rest))
noncomputable def preserve : CC.Stmt := by run_tac cache (← `(parts.preserve))
noncomputable def choice : CC.Stmt := by run_tac cache (← `(parts.choice))
noncomputable def scalar : CC.Stmt := by run_tac cache (← `(parts.scalar))
noncomputable def post : CC.Stmt := by run_tac cache (← `(parts.post))

noncomputable def tail : CC.Stmt := by run_tac cache (← `(parts.tail))

noncomputable def start : CC.Stmt := by run_tac cache (← `(parts.start))

theorem start_source : start = .Ssequence Arm64CiliumCallerConfigHalfPre.start tail := rfl

theorem source : Arm64CiliumCallerConfigHalfReadHead.rest = .Ssequence tagLoop rest ∧
    tail = .Ssequence choice post := ⟨rfl,rfl⟩

noncomputable def resultEnv (le : CC.TempEnv) (tag : CC.Integers.Int) : CC.TempEnv :=
  let a := (le.set ___kprog_a64_lt_op__2 (.Vlong 31)).set ___kprog_a64_lt_tag__2
    (.Vlong (CC.Cop.castIntLong .Unsigned tag))
  let b := (a.set ___kprog_a64_lt_width__2 (.Vlong 2)).set ___kprog_a64_lt_preserve__2 (.Vlong 0)
  let c := (b.set _t'1504 (.Vint 0)).set ___kprog_a64_lt_preserve__2 (.Vlong 0)
  (((c.set ___a64_load_preserve__2 (.Vlong 0)).set _t'1524 (.Vint 0)).set _t'1525 (.Vint 0))

/-- The actual width2 preservation test selects the scalar writer for every
defined load tag, retaining the loaded value and the heap. -/
theorem prepare (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (tag : CC.Integers.Int)
    (observed : le.get ___a64_load_tag__2 = some (.Vint tag))
    (width : le.get ___a64_l_width__9 = some (.Vint 2)) :
    ∃ n, InternalRun world n (.State procedure rest (.Kseq tail k) e le memory)
      (.State procedure scalar (.Kseq post k) e (resultEnv le tag) memory) := by
  half_walk [] [] [observed,width]

theorem value_frame (le : CC.TempEnv) (tag : CC.Integers.Int) :
    (resultEnv le tag).get ___a64_load_value__2 = le.get ___a64_load_value__2 := by
  simp (disch := decide +kernel) only [resultEnv,CC.PTree.gso]
theorem width_frame (le : CC.TempEnv) (tag : CC.Integers.Int) :
    (resultEnv le tag).get ___a64_l_width__9 = le.get ___a64_l_width__9 := by
  simp (disch := decide +kernel) only [resultEnv,CC.PTree.gso]

/-- The original scalar call passes register 13, the loaded value and width2
to the actual support-unit writer. -/
theorem call (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (entry callee : CC.Block) (value : CC.Integers.Int64)
    (binding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (free : e.get _kprog_arm64_program_write = none)
    (symbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_write = some callee)
    (found : CC.Genv.findFunctPtr world.genv_genv callee = some (.Internal Arm64Program.f_kprog_arm64_program_write))
    (loaded : le.get ___a64_load_value__2 = some (.Vlong value))
    (width : le.get ___a64_l_width__9 = some (.Vint 2)) :
    CC.Step2 world (.State procedure scalar k e le memory) CC.E0
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write)
        [.Vptr entry 0,.Vlong 13,.Vlong value,.Vint 2] (.Kcall none procedure e le k) memory) := by
  unfold scalar
  apply CC.Step.call (tyargs := [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tulong,CC.tuchar])
    (tyres := CC.tvoid) (cconv := CC.cc_default) (vf := .Vptr callee 0)
  · rfl
  · apply CC.doEvalExpr_sound
    simp only [CC.doEvalExpr,CC.lvalOfVar,free,symbol]
    rfl
  · apply CC.doEvalExprlist_sound
    simp only [CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,binding,loaded,width]
    rfl
  · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,
      CC.Integers.MI.eq,CC.Integers.MI.zero] using found
  · rfl

noncomputable def postEnv (le : CC.TempEnv) : CC.TempEnv :=
  (le.set _t'1526 (.Vlong 0)).set ___a64_l_pp__11 (.Vlong 0)

/-- The original post-writeback test has offset zero for this instruction. -/
theorem post_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (clear : le.get ___a64_load_fault__2 = some (.Vint 0)) :
    ∃ n, InternalRun world n (.State procedure post k e le memory)
      (.State procedure .Sskip k e (postEnv le) memory) := by
  half_walk [] [] [clear]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfWrite
