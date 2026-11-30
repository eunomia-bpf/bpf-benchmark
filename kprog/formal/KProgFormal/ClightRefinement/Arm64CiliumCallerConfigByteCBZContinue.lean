import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZPair

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZContinue
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private noncomputable def target (k : CC.Cont) : CC.Stmt × CC.Cont := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerUnit.f_trusted_arm64_arm64_sim_xdp
    let function := info.value!
    unless function.isAppOfArity ``CC.Function.mk 6 do throwError "actual caller function constructor changed"
    let original := function.getAppArgs[5]!
    let initial ← Lean.Meta.getFVarFromUserName `k
    let applyCtor (name : Lean.Name) (args : Array Lean.Expr) := Lean.mkAppN (Lean.mkConst name) args
    let mut pending : Array (Lean.Expr × Lean.Expr) := #[(original,initial)]
    let mut selected : Option (Lean.Expr × Lean.Expr) := none
    while !pending.isEmpty && selected.isNone do
      let (statement,cont) := pending.back!
      pending := pending.pop
      let node := statement.consumeMData
      let args := node.getAppArgs
      if node.isConst && !node.isConstOf ``CC.Stmt.Sskip && !node.isConstOf ``CC.Stmt.Sbreak && !node.isConstOf ``CC.Stmt.Scontinue then
        let constant ← Lean.getConstInfo node.constName!
        match constant with
        | .defnInfo value => pending := pending.push (value.value,cont)
        | _ => throwError "actual statement constant changed"
      else if node.isAppOfArity ``CC.Stmt.Ssequence 2 then
        pending := pending.push (args[1]!,cont)
        pending := pending.push (args[0]!,applyCtor ``CC.Cont.Kseq #[args[1]!,cont])
      else if node.isAppOfArity ``CC.Stmt.Sifthenelse 3 then
        pending := pending.push (args[2]!,cont)
        pending := pending.push (args[1]!,cont)
      else if node.isAppOfArity ``CC.Stmt.Sloop 2 then
        pending := pending.push (args[1]!,applyCtor ``CC.Cont.Kloop2 #[args[0]!,args[1]!,cont])
        pending := pending.push (args[0]!,applyCtor ``CC.Cont.Kloop1 #[args[0]!,args[1]!,cont])
      else if node.isAppOfArity ``CC.Stmt.Slabel 2 then
        if args[0]!.isConstOf ``Arm64CiliumCallerUnit._arm64_l_60 then selected := some (args[1]!,cont)
        else pending := pending.push (args[1]!,cont)
      else if node.isAppOfArity ``CC.Stmt.Sswitch 2 then
        let switchCont := applyCtor ``CC.Cont.Kswitch #[cont]
        let mut cases := args[1]!
        let mut rows : Array (Lean.Expr × Lean.Expr) := #[]
        let mut done := false
        while !done do
          let row := cases.consumeMData
          if row.isConstOf ``CC.LStmts.LSnil then done := true
          else if row.isAppOfArity ``CC.LStmts.LScons 3 then
            let rowArgs := row.getAppArgs
            let remaining := applyCtor ``CC.seqOfLabeledStatement #[rowArgs[2]!]
            rows := rows.push (rowArgs[1]!,applyCtor ``CC.Cont.Kseq #[remaining,switchCont])
            cases := rowArgs[2]!
          else throwError "actual switch labels changed"
        for row in rows.reverse do pending := pending.push row
    let some (statement,cont) := selected | throwError "actual original label60 absent"
    Lean.Elab.Tactic.closeMainGoal `actual_cbz_target (← Lean.Meta.mkAppM ``Prod.mk #[statement,cont])

private structure Parts where
  loop : CC.Stmt
  body : CC.Stmt
  call : CC.Stmt
  setWidth : CC.Stmt
  rest : CC.Stmt
private noncomputable def fallParts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual nonzero CBZ successor changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteCBZEntry.rest)) none
    let seq ← peel original ``CC.Stmt.Ssequence 2
    let label ← peel seq[0]! ``CC.Stmt.Slabel 2
    let loop ← peel label[1]! ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let pair ← peel body[0]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_cbz_fall_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[label[1]!,loop[0]!,pair[0]!,pair[1]!,body[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_cbz_successor_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def fallLoop : CC.Stmt := by run_tac cache (← `(fallParts.loop))
noncomputable def fallBody : CC.Stmt := by run_tac cache (← `(fallParts.body))
noncomputable def fallCall : CC.Stmt := by run_tac cache (← `(fallParts.call))
noncomputable def fallSet : CC.Stmt := by run_tac cache (← `(fallParts.setWidth))
noncomputable def fallMemory : CC.Stmt := by run_tac cache (← `(fallParts.rest))
private noncomputable def fallRest : CC.Stmt := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteCBZEntry.rest)) none
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual label1c continuation changed"
    Lean.Elab.Tactic.closeMainGoal `actual_cbz_fall_rest node.getAppArgs[1]!
noncomputable def outer (k : CC.Cont) : CC.Cont := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteCBZEntry.landing $(Lean.mkIdent `k))) none
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless node.isAppOfArity ``CC.Cont.Kseq 2 do throwError "actual label18 outer continuation changed"
    Lean.Elab.Tactic.closeMainGoal `actual_cbz_outer node.getAppArgs[1]!
noncomputable def fallCont (k : CC.Cont) : CC.Cont :=
  .Kseq fallSet (.Kseq fallMemory (.Kloop1 fallBody .Sbreak (.Kseq fallRest (outer (CC.callCont k)))))

theorem source (k : CC.Cont) :
    Arm64CiliumCallerConfigByteCBZEntry.landing k = .Kseq Arm64CiliumCallerConfigByteCBZEntry.rest (outer k) ∧
    Arm64CiliumCallerConfigByteCBZEntry.rest = .Ssequence (.Slabel _arm64_l_1c fallLoop) fallRest ∧
    fallLoop = .Sloop fallBody .Sbreak ∧
    fallBody = .Ssequence (.Ssequence fallCall fallSet) fallMemory := ⟨rfl,rfl,rfl,rfl⟩

/-- The actual nonzero outcome alone leaves the CBZ loop and reaches the
ORIGINAL second-byte width call at label1c, preserving heap and all temps. -/
theorem nonzero (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 8
      (.State procedure .Sskip (Arm64CiliumCallerConfigByteCBZPair.loopCont k) e le memory)
      (.State procedure fallCall (fallCont k) e le memory) := by
  simp only [Arm64CiliumCallerConfigByteCBZPair.loopCont,(source (CC.callCont k)).1,
    (source k).2.1,(source k).2.2.1,(source k).2.2.2]
  run_tac do
    for _ in [:8] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic| rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

noncomputable def zeroLoop : CC.Stmt := by run_tac cache (← `((target .Kstop).1))
noncomputable def zeroLanding (k : CC.Cont) : CC.Cont := by run_tac cache (← `((target $(Lean.mkIdent `k)).2))

/-- Upstream findLabel on the actual full caller binds the taken target;
this does not assert any unbound native instruction fetch at offset96. -/
theorem found (k : CC.Cont) : CC.findLabel _arm64_l_60 procedure.fn_body k = some (zeroLoop,zeroLanding k) := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let term ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl term.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

/-- The actual zero outcome resolves goto60 on the current heap. -/
theorem zero (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 1 (.State procedure (.Sgoto _arm64_l_60) k e le memory)
      (.State procedure zeroLoop (zeroLanding (CC.callCont k)) e le memory) := by
  refine InternalRun.step (mid := .State procedure zeroLoop (zeroLanding (CC.callCont k)) e le memory) trivial ?_ (.refl _)
  apply CC.doStep_sound
  simp only [CC.doStep,found]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCBZContinue
