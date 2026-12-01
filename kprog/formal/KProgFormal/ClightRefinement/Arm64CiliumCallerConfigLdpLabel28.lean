import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSequence

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpLabel28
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
        if args[0]!.isConstOf ``Arm64CiliumCallerUnit._arm64_l_28 then selected := some (args[1]!,cont)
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
    let some (statement,cont) := selected | throwError "actual original label28 absent"
    Lean.Elab.Tactic.closeMainGoal `actual_label28_target (← Lean.Meta.mkAppM ``Prod.mk #[statement,cont])

private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_label28_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))

noncomputable def landed : CC.Stmt := by run_tac cache (← `((target .Kstop).1))
noncomputable def landing (k : CC.Cont) : CC.Cont := by run_tac cache (← `((target $(Lean.mkIdent `k)).2))

/-- Upstream findLabel on the actual full caller binds label28 (the original
`add x12, x9, #14` at offset 0x24). -/
theorem found (k : CC.Cont) : CC.findLabel _arm64_l_28 procedure.fn_body k = some (landed,landing k) := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let term ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl term.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

/-- The actual goto label28 resolves on the current heap and temps. -/
theorem goto (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 1 (.State procedure (.Sgoto _arm64_l_28) k e le memory)
      (.State procedure landed (landing (CC.callCont k)) e le memory) := by
  refine InternalRun.step (mid := .State procedure landed (landing (CC.callCont k)) e le memory) trivial ?_ (.refl _)
  apply CC.doStep_sound
  simp only [CC.doStep,found]

/-- Label 24 falls through into label 28. -/
theorem fall (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (K : CC.Cont) :
    ∃ n C, InternalRun ge n
      (.State procedure .Sskip (Arm64CiliumCallerConfigLdpLabel24.landing K) e le memory)
      (.State procedure landed C e le memory) := by
  have step : ∃ C, InternalRun ge 3
      (.State procedure .Sskip (Arm64CiliumCallerConfigLdpLabel24.landing K) e le memory)
      (.State procedure landed C e le memory) :=
    ⟨_,.step trivial (CC.doStep_sound _ _ _ _ rfl) (.step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))⟩
  obtain ⟨C,step⟩ := step
  exact ⟨_,_,step⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpLabel28
