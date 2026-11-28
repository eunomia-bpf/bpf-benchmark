import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMemory

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMemory
open Arm64CiliumCallerLinkedProgram (program ge)

private def row_decidable (memory : CC.Mem) (index : Nat)
    (row : CC.GlobDef CC.FunDef CC.Ty) : Decidable (
    match row with
    | .Gvar _ => True
    | .Gfun _ =>
      let b := CC.Positive.ofNat (1+index)
      CC.Mem.perm memory b 0 .Cur .Nonempty = true ∧
      CC.Mem.perm memory b 0 .Max .Nonempty = true ∧
      CC.Mem.perm memory b 0 .Cur .Readable = false ∧
      CC.Mem.perm memory b 0 .Max .Readable = false ∧
      CC.Mem.perm memory b 0 .Cur .Writable = false ∧
      CC.Mem.perm memory b 0 .Max .Writable = false ∧
      CC.Mem.perm memory b 0 .Cur .Freeable = false ∧
      CC.Mem.perm memory b 0 .Max .Freeable = false) := by
  cases row <;> dsimp only <;> infer_instance

private def finite_decidable (memory : CC.Mem) (rows : List (CC.Ident × CC.GlobDef CC.FunDef CC.Ty)) : Decidable (∀ i : Fin rows.length,
    match rows[i].2 with
    | .Gvar _ => True
    | .Gfun _ =>
      let b := CC.Positive.ofNat (1+i.val)
      CC.Mem.perm memory b 0 .Cur .Nonempty = true ∧
      CC.Mem.perm memory b 0 .Max .Nonempty = true ∧
      CC.Mem.perm memory b 0 .Cur .Readable = false ∧
      CC.Mem.perm memory b 0 .Max .Readable = false ∧
      CC.Mem.perm memory b 0 .Cur .Writable = false ∧
      CC.Mem.perm memory b 0 .Max .Writable = false ∧
      CC.Mem.perm memory b 0 .Cur .Freeable = false ∧
      CC.Mem.perm memory b 0 .Max .Freeable = false) := by
  letI (i : Fin rows.length) : Decidable (
    match rows[i].2 with
    | .Gvar _ => True
    | .Gfun _ =>
      let b := CC.Positive.ofNat (1+i.val)
      CC.Mem.perm memory b 0 .Cur .Nonempty = true ∧
      CC.Mem.perm memory b 0 .Max .Nonempty = true ∧
      CC.Mem.perm memory b 0 .Cur .Readable = false ∧
      CC.Mem.perm memory b 0 .Max .Readable = false ∧
      CC.Mem.perm memory b 0 .Cur .Writable = false ∧
      CC.Mem.perm memory b 0 .Max .Writable = false ∧
      CC.Mem.perm memory b 0 .Cur .Freeable = false ∧
      CC.Mem.perm memory b 0 .Max .Freeable = false) := row_decidable memory i.val rows[i].2
  infer_instance


private noncomputable def actual_decidable (memory : CC.Mem) : Decidable (∀ i : Fin KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedProgram.program.prog_defs.length,
    match KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedProgram.program.prog_defs[i].2 with
    | .Gvar _ => True
    | .Gfun _ =>
      let b := CC.Positive.ofNat (1+i.val)
      CC.Mem.perm memory b 0 .Cur .Nonempty = true ∧
      CC.Mem.perm memory b 0 .Max .Nonempty = true ∧
      CC.Mem.perm memory b 0 .Cur .Readable = false ∧
      CC.Mem.perm memory b 0 .Max .Readable = false ∧
      CC.Mem.perm memory b 0 .Cur .Writable = false ∧
      CC.Mem.perm memory b 0 .Max .Writable = false ∧
      CC.Mem.perm memory b 0 .Cur .Freeable = false ∧
      CC.Mem.perm memory b 0 .Max .Freeable = false) := by
  run_tac do
    let memory ← Lean.Meta.getFVarFromUserName `memory
    let defs := Lean.mkApp (Lean.mkConst ``CC.Program.prog_defs)
      (Lean.mkConst ``KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedProgram.program)
    let term := Lean.mkApp2 (Lean.mkConst ``finite_decidable) memory defs
    Lean.Elab.Tactic.closeMainGoal `actual_decision_instance term

/-- Both permission kinds of each actual function block are Nonempty only. -/
theorem function_permissions : ∀ i : Fin program.prog_defs.length,
    match program.prog_defs[i].2 with
    | .Gvar _ => True
    | .Gfun _ =>
      let b := CC.Positive.ofNat (1+i.val)
      CC.Mem.perm initialMemory b 0 .Cur .Nonempty = true ∧
      CC.Mem.perm initialMemory b 0 .Max .Nonempty = true ∧
      CC.Mem.perm initialMemory b 0 .Cur .Readable = false ∧
      CC.Mem.perm initialMemory b 0 .Max .Readable = false ∧
      CC.Mem.perm initialMemory b 0 .Cur .Writable = false ∧
      CC.Mem.perm initialMemory b 0 .Max .Writable = false ∧
      CC.Mem.perm initialMemory b 0 .Cur .Freeable = false ∧
      CC.Mem.perm initialMemory b 0 .Max .Freeable = false := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let proposition ← Lean.instantiateMVars (← goal.getType)
    let inst := Lean.mkApp (Lean.mkConst ``actual_decidable)
      (Lean.mkConst ``initialMemory)
    let truth := Lean.mkConst ``Bool.true
    let reflexivity := Lean.mkApp2 (Lean.mkConst ``Eq.refl [1])
      (Lean.mkConst ``Bool) truth
    let proof := Lean.mkApp3 (Lean.mkConst ``of_decide_eq_true)
      proposition inst reflexivity
    Lean.Elab.Tactic.closeMainGoal `actual_function_permissions proof

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMemory
