import KProgFormal.ClightRefinement.X86ProducerSubBody

namespace KProgFormal.ClightRefinement.X86ProducerSubTemporaries
open X86ProducerSubBody (handler)

private partial def normalize (expression : Lean.Expr) : Lean.Meta.MetaM Lean.Expr := do
  if expression.isAppOfArity ``CC.PTree.Node 4 || expression.isAppOfArity ``CC.PTree.Leaf 1 then
    return expression
  let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf expression)
  if node.isAppOfArity ``CC.PTree.Leaf 1 then return node
  unless node.isAppOfArity ``CC.PTree.Node 4 do throwError "original temporary map changed shape"
  let args := node.getAppArgs
  return Lean.mkApp4 (Lean.mkConst ``CC.PTree.Node) (Lean.mkConst ``CC.Val) (← normalize args[1]!) args[2]! (← normalize args[3]!)

private def cacheChunk (source base : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let mut rows ← Lean.Elab.Term.elabTerm source none
  let mut names : Array Lean.Expr := #[]
  while true do
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf rows)
    if node.isAppOfArity ``List.nil 1 then break
    unless node.isAppOfArity ``List.cons 3 do throwError "original SUB temporary declarations changed"
    let row ← Lean.Meta.withTransparency .all (Lean.Meta.whnf node.getAppArgs[1]!)
    unless row.isAppOfArity ``Prod.mk 4 do throwError "original SUB temporary row changed"
    names := names.push row.getAppArgs[2]!
    rows := node.getAppArgs[2]!
  let mut tree ← Lean.Elab.Term.elabTerm base none
  let undef ← Lean.Elab.Term.elabTerm (← `(CC.Val.Vundef)) none
  for name in names.toList.reverse do
    tree := Lean.mkApp4 (Lean.mkConst ``CC.PTree.set) (Lean.mkConst ``CC.Val) name undef tree
    tree ← normalize tree
  Lean.Elab.Tactic.closeMainGoal `exact_original_sub_undefined_temporaries tree

-- The seven declarations are the current export's source chunks.
private def chunk6 : CC.TempEnv := by
  run_tac cacheChunk (← `(X86_program_profile_bpf.l_x86_sim_inline_arm_ALU_IMM_temps_6)) (← `((CC.PTree.empty : CC.TempEnv)))
private def chunk5 : CC.TempEnv := by
  run_tac cacheChunk (← `(X86_program_profile_bpf.l_x86_sim_inline_arm_ALU_IMM_temps_5)) (← `(chunk6))
private def chunk4 : CC.TempEnv := by
  run_tac cacheChunk (← `(X86_program_profile_bpf.l_x86_sim_inline_arm_ALU_IMM_temps_4)) (← `(chunk5))
private def chunk3 : CC.TempEnv := by
  run_tac cacheChunk (← `(X86_program_profile_bpf.l_x86_sim_inline_arm_ALU_IMM_temps_3)) (← `(chunk4))
private def chunk2 : CC.TempEnv := by
  run_tac cacheChunk (← `(X86_program_profile_bpf.l_x86_sim_inline_arm_ALU_IMM_temps_2)) (← `(chunk3))
private def chunk1 : CC.TempEnv := by
  run_tac cacheChunk (← `(X86_program_profile_bpf.l_x86_sim_inline_arm_ALU_IMM_temps_1)) (← `(chunk2))
/-- Exact original undefined-temporary map, normalized at the export's own
seven declaration boundaries. The equality below is checked by the kernel. -/
def undefined : CC.TempEnv := by
  run_tac cacheChunk (← `(X86_program_profile_bpf.l_x86_sim_inline_arm_ALU_IMM_temps_0)) (← `(chunk1))

theorem undefined_exact : undefined = CC.createUndefTemps handler.fn_temps := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.instantiateMVars (← goal.getType)
    unless target.isAppOfArity ``Eq 3 do throwError "expected original temporary-tree equality"
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

noncomputable def cached (binding : CC.Block) : CC.TempEnv := by
  run_tac Lean.Elab.Tactic.withMainContext do
    let target ← Lean.Elab.Tactic.getMainTarget
    let context ← Lean.getLCtx
    let some argument := context.findFromUserName? `binding | throwError "missing original binding parameter"
    let values ← Lean.Meta.mkAppM ``X86ProducerSubDispatch.values #[Lean.mkFVar argument.fvarId]
    let parameters ← Lean.Elab.Term.elabTerm (← `(handler.fn_params)) none
    let base ← Lean.Elab.Term.elabTerm (← `(undefined)) none
    let application ← Lean.Meta.mkAppM ``CC.bindParameterTemps #[parameters,values,base]
    let result ← Lean.Meta.withTransparency .all (Lean.Meta.whnf application)
    unless result.isAppOfArity ``Option.some 2 do throwError "original SUB parameter binding refused"
    let term := result.getAppArgs[1]!
    unless ← Lean.Meta.isDefEq (← Lean.Meta.inferType term) target do throwError "original SUB temporary type mismatch"
    Lean.Elab.Tactic.closeMainGoal `exact_original_sub_bound_temporaries term

theorem cached_binds (binding : CC.Block) :
    CC.bindParameterTemps handler.fn_params (X86ProducerSubDispatch.values binding) undefined = some (cached binding) := by rfl

/-- All actual parameter bindings and every other original temporary retain
exactly their original value; no hidden initial-environment premise is added. -/
theorem exact_initial (binding : CC.Block) : cached binding = X86ProducerSubBody.initialTemps binding := by
  have original : CC.bindParameterTemps handler.fn_params (X86ProducerSubDispatch.values binding)
      (CC.createUndefTemps handler.fn_temps) = some (X86ProducerSubBody.initialTemps binding) := rfl
  have same := congrArg (fun base => CC.bindParameterTemps handler.fn_params (X86ProducerSubDispatch.values binding) base) undefined_exact
  rw [cached_binds, original] at same
  exact Option.some.inj same

end KProgFormal.ClightRefinement.X86ProducerSubTemporaries
