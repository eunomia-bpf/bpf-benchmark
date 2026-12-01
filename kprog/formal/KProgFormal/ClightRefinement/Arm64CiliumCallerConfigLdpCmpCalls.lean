import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpWidth28
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpResult
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddCalls
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVReaders
import KProgFormal.ClightRefinement.Arm64ModifiedEndCall

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpCalls
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

open Arm64CiliumCallerConfigLdpAddCalls (call_into entryType entryArg seq_run)

private def closeLookup : Lean.Elab.Tactic.TacticM Unit := do
  let goal ← Lean.Elab.Tactic.getMainGoal
  let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
  unless target.isAppOfArity ``Eq 3 do throwError "expected original linked lookup equality"
  goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
  Lean.Elab.Tactic.replaceMainGoal []

private theorem modified_resolved :
    (CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._kprog_arm64_program_modified).bind
      (CC.Genv.findFunctPtr ge.genv_genv) = some (.Internal Arm64Program.f_kprog_arm64_program_modified) := by
  run_tac closeLookup

theorem modified_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._kprog_arm64_program_modified = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal Arm64Program.f_kprog_arm64_program_modified) :=
  Option.bind_eq_some_iff.mp modified_resolved

private structure Parts where
  body : CC.Stmt
  readCall : CC.Stmt
  setLhs : CC.Stmt
  rhsLoop : CC.Stmt
  flagLoop : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label28 compare body changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigLdpWidth28.tail)) none
    let s1 ← peel original ``CC.Stmt.Ssequence 2
    let rc ← peel s1[0]! ``CC.Stmt.Ssequence 2
    let s2 ← peel s1[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_cmp_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[original,rc[0]!,rc[1]!,s2[0]!,s2[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_cmp_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def body : CC.Stmt := by run_tac cache (← `(parts.body))
noncomputable def readCall : CC.Stmt := by run_tac cache (← `(parts.readCall))
noncomputable def setLhs : CC.Stmt := by run_tac cache (← `(parts.setLhs))
noncomputable def rhsLoop : CC.Stmt := by run_tac cache (← `(parts.rhsLoop))
noncomputable def flagLoop : CC.Stmt := by run_tac cache (← `(parts.flagLoop))

theorem source : Arm64CiliumCallerConfigLdpWidth28.tail = .Ssequence (.Ssequence readCall setLhs) (.Ssequence rhsLoop flagLoop) := rfl

theorem readCall_source : readCall = .Scall (some _t'1299)
    (.Evar _kprog_arm64_program_read (.Tfunction [CC.tptr entryType,CC.tulong] CC.tulong CC.cc_default))
    [entryArg,.Econst_int (CC.Integers.Int.repr 12) CC.tuint] := rfl
theorem setLhs_source : setLhs = .Sset ___a64_l_lhs (.Etempvar _t'1299 CC.tulong) := rfl

theorem args12 (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (entry : CC.Block)
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr)) :
    CC.doEvalExprlist ge e le m [entryArg,.Econst_int (CC.Integers.Int.repr 12) CC.tuint]
      [CC.tptr entryType,CC.tulong] = some [.Vptr entry 0,.Vlong 12] := by
  simp only [entryArg,entryType,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,entryBinding]
  rfl

/-- The original `program_read(entry, 12)` call returns the value of register 12 observed in the entry. -/
theorem read_run {frontier : CC.Block} (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (entry : CC.Block)
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (free : e.get _kprog_arm64_program_read = none)
    (addresses : Arm64Registers.PointerOrigins) (value : CC.Val) (raw : BitVec 64) (tag : BitVec 8)
    (observed : Arm64EntryMemory.gpr frontier m (.Vptr entry 0) 12 = some (value,.Vint (tag.setWidth 32)))
    (represented : Arm64Registers.ValueRep addresses value raw) (notStack : tag ≠ 4) (notReturn : tag ≠ 10) :
    InternalRun ge (1 + 73 + 1) (.State procedure readCall k e le m)
      (.State procedure .Sskip k e (le.set _t'1299 value) m) := by
  have body := Arm64RegisterReads.gpr_read_nonrelative_bound ge Arm64CiliumCallerMOVReaders.layout addresses frontier entry 0 12 m
    (.Kcall (some _t'1299) procedure e le k) value raw tag observed represented notStack notReturn
  rw [readCall_source]
  exact call_into e le m k _ _ 73 value free Arm64CiliumCallerConfigLdpAddCalls.read_lookup rfl (args12 e le m entry entryBinding) body

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpCalls
