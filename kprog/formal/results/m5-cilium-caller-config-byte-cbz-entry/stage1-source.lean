import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigBytePost

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZEntry
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  loop : CC.Stmt
  body : CC.Stmt
  readCall : CC.Stmt
  setRead : CC.Stmt
  branch : CC.Stmt
  rest : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "original label18 branch entry changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigBytePost.rest)) none
    let next ← peel original ``CC.Stmt.Ssequence 2
    let label ← peel next[0]! ``CC.Stmt.Slabel 2
    let loop ← peel label[1]! ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let reader ← peel body[0]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_cbz_entry_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[label[1]!,loop[0]!,reader[0]!,reader[1]!,body[1]!,next[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_cbz_entry_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def loop : CC.Stmt := by run_tac cache (← `(parts.loop))
noncomputable def body : CC.Stmt := by run_tac cache (← `(parts.body))
noncomputable def readCall : CC.Stmt := by run_tac cache (← `(parts.readCall))
noncomputable def setRead : CC.Stmt := by run_tac cache (← `(parts.setRead))
noncomputable def branch : CC.Stmt := by run_tac cache (← `(parts.branch))
noncomputable def rest : CC.Stmt := by run_tac cache (← `(parts.rest))

/-- Cache only the continuation produced by upstream findLabel on the actual
complete caller export; the found theorem below checks the full equality. -/
noncomputable def landing (k : CC.Cont) : CC.Cont := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(CC.findLabel _arm64_l_18 procedure.fn_body $(Lean.mkIdent `k))) none
    let found ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless found.isAppOfArity ``Option.some 2 do throwError "actual original label18 absent"
    let pair ← Lean.Meta.withTransparency .all (Lean.Meta.whnf found.getAppArgs[1]!)
    unless pair.isAppOfArity ``Prod.mk 4 do throwError "actual original label18 result changed"
    Lean.Elab.Tactic.closeMainGoal `actual_cbz_landing pair.getAppArgs[3]!

private noncomputable def readerType : CC.Ty := .Tfunction
  [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong] CC.tulong CC.cc_default
private noncomputable def entryExpr : CC.Expr := .Eaddrof
  (.Evar ___a64_entry (.Tstruct _kprog_arm64_entry CC.noattr)) (CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr))
theorem source : Arm64CiliumCallerConfigBytePost.rest = .Ssequence (.Slabel _arm64_l_18 loop) rest ∧
    loop = .Sloop body .Sbreak ∧
    body = .Ssequence (.Ssequence readCall setRead) branch ∧
    readCall = .Scall (some _t'741) (.Evar _kprog_arm64_program_read readerType)
      [entryExpr,.Econst_int (9#32) CC.tuint] := ⟨rfl,rfl,rfl,rfl⟩

/-- The actual full source, not a separately reconstructed branch, determines
both the landed statement and all remaining original control frames. -/
theorem found (k : CC.Cont) : CC.findLabel _arm64_l_18 procedure.fn_body k = some (loop,landing k) := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []
noncomputable def continuation (k : CC.Cont) : CC.Cont :=
  .Kseq setRead (.Kseq branch (.Kloop1 body .Sbreak (landing (CC.callCont k))))

/-- Resolve the ORIGINAL goto18 and enter its original W9 scalar read call.
The current heap and live temporary environment stay exactly the reached ones;
no selected CBZ outcome or completed reader is supplied. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 4 (.State procedure (.Sgoto _arm64_l_18) k e le memory)
      (.State procedure readCall (continuation k) e le memory) := by
  refine .step (mid := .State procedure loop (landing (CC.callCont k)) e le memory) trivial ?_ ?_
  · apply CC.doStep_sound
    simp only [CC.doStep,found]
    rfl
  · rw [source.2.1,source.2.2.1]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl)
        (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZEntry
