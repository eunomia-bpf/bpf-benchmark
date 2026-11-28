import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedContextEntry
import KProgFormal.ClightRefinement.Arm64CiliumCallerHeaderSource

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderSource
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerHeaderSource
  (Header Sources declaration lhs rhs pointerOffset headerType source_modes)

private noncomputable def composite : CC.Composite := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerHeaderSource.layout
    let lookup := info.type.getAppArgs[0]!
    unless lookup.isAppOfArity ``Eq 3 do throwError "original header lookup certificate changed"
    let rhs := lookup.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "original header composite absent"
    Lean.Elab.Tactic.closeMainGoal `original_header_composite_data rhs.getAppArgs[1]!

/-- Reuse the actual exported CompositeDef member list, without copying source. -/
private noncomputable def members : List CC.Member := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerUnit.composites
    let mut pending := info.value!
    let mut found : Option Lean.Expr := none
    while pending.isAppOfArity ``List.cons 3 do
      let head := pending.getAppArgs[1]!
      if head.isAppOfArity ``CC.CompositeDef.Composite 4 &&
          head.getAppArgs[0]!.isConstOf ``Arm64CiliumCallerUnit._kprog_arm64_entry then
        if found.isSome then throwError "duplicate original header composite"
        found := some head.getAppArgs[2]!
      pending := pending.getAppArgs[2]!
    let some ms := found | throwError "original header composite absent"
    Lean.Elab.Tactic.closeMainGoal `original_exported_header_members ms

private theorem composite_members : composite.co_members = members := by decide +kernel
private noncomputable def field (i : Fin 12) : CC.Ident :=
  (#[_cells,_tag_cells,_sp_base,_return_base,_lr,_sp,_sp_valid,_return_valid,_n,_z,_c,_v])[i.val]'(by change i.val < 12;exact i.isLt)
private theorem fields : ∀ i : Fin 12,(declaration i).field = field i := by decide +kernel

private theorem offsets_generic (env : CC.CompositeEnv) :
    ∀ i : Fin 12,CC.fieldOffset env (declaration i).field members =
      .OK (8*(i.val : Int),.Full) := by
  have finite : ∀ i : Fin 12,CC.fieldOffset env (field i) members =
      .OK (8*(i.val : Int),.Full) := by
    simp only [Fin.forall_fin_succ,Fin.forall_fin_zero]
    repeat' apply And.intro
    all_goals first | rfl | trivial
  intro i
  rw [fields i]
  exact finite i

private theorem composite_lookup : ge.genv_cenv.get _kprog_arm64_entry = some composite := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

/-- Actual linked lookup and all twelve offsets, no global-environment equality. -/
theorem layout :
    ge.genv_cenv.get _kprog_arm64_entry = some composite ∧
    (∀ i : Fin 12,CC.fieldOffset ge.genv_cenv (declaration i).field composite.co_members =
      .OK (8*(i.val : Int),.Full)) := by
  refine ⟨composite_lookup,?_⟩
  rw [composite_members]
  exact offsets_generic ge.genv_cenv

/-- Original array decay/address-of expressions derive actual local addresses. -/
theorem source_values {m : CC.Mem} (sources : Sources m) (le : CC.TempEnv) (before : CC.Mem) :
    ∀ i : Fin 12,CC.doEvalExpr ge (allocation m).1 le before (rhs i) =
      some (.Vptr (sources.block i) 0) := by
  intro i
  unfold rhs
  cases address : (declaration i).address with
  | true =>
    simp only [address,ite_true,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,sources.binding i,ite_true]
    rfl
  | false =>
    have mode := source_modes i address
    simp only [address,Bool.false_eq_true,ite_false,CC.doEvalExpr,CC.lvalOfVar,sources.binding i,ite_true,CC.doDerefLoc,mode]
    rfl

/-- Original struct-field lvalues resolve the actual header block and offset. -/
theorem target_locations {m : CC.Mem} (header : Header m) (le : CC.TempEnv) (before : CC.Mem) :
    ∀ i : Fin 12,CC.doEvalLvalue ge (allocation m).1 le before (lhs i) =
      some (header.block,pointerOffset i,.Full) := by
  intro i
  have bound : (allocation m).1.get ___a64_entry =
      some (header.block,.Tstruct _kprog_arm64_entry CC.noattr) := header.binding
  simp [lhs,headerType,CC.doEvalLvalue,CC.doEvalExpr,CC.lvalOfVar,bound,
    CC.doDerefLoc,CC.accessMode,CC.typeof,CC.lvalOfField,layout.1,layout.2 i,pointerOffset]

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderSource
