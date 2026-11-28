import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderTailSource
import KProgFormal.ClightRefinement.Arm64CiliumCallerHeaderTailValues

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderTailValues
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerHeaderTailSource (rhs)
open Arm64CiliumCallerHeaderTailValues
  (Storage localName localType globalName globalType globalBlock global_modes global_bindings expression source_form prevalue)
open Arm64CiliumCallerLinkedHeaderTailSymbols (symbols)

private noncomputable def unionComposite : CC.Composite := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerHeaderTailValues.union_layout
    let lookup := info.type.getAppArgs[0]!
    unless lookup.isAppOfArity ``Eq 3 do throwError "original stack union lookup certificate changed"
    let rhs := lookup.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "original stack union composite absent"
    Lean.Elab.Tactic.closeMainGoal `original_stack_union_data rhs.getAppArgs[1]!

/-- Reuse the actual exported CompositeDef member list, without copying source. -/
private noncomputable def unionMembers : List CC.Member := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerUnit.composites
    let mut pending := info.value!
    let mut found : Option Lean.Expr := none
    while pending.isAppOfArity ``List.cons 3 do
      let head := pending.getAppArgs[1]!
      if head.isAppOfArity ``CC.CompositeDef.Composite 4 &&
          head.getAppArgs[0]!.isConstOf ``Arm64CiliumCallerUnit.__5191 then
        if found.isSome then throwError "duplicate original header composite"
        found := some head.getAppArgs[2]!
      pending := pending.getAppArgs[2]!
    let some ms := found | throwError "original header composite absent"
    Lean.Elab.Tactic.closeMainGoal `original_exported_stack_union_members ms

private theorem union_members : unionComposite.co_members = unionMembers := by decide +kernel
private theorem offsets_generic (env : CC.CompositeEnv) :
    CC.unionFieldOffset env _b unionMembers = .OK (0,.Full) ∧
    CC.unionFieldOffset env _q unionMembers = .OK (0,.Full) := by
  constructor <;> rfl

private theorem union_lookup : ge.genv_cenv.get __5191 = some unionComposite := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

theorem union_layout :
    ge.genv_cenv.get __5191 = some unionComposite ∧
    CC.unionFieldOffset ge.genv_cenv _b unionComposite.co_members = .OK (0,.Full) ∧
    CC.unionFieldOffset ge.genv_cenv _q unionComposite.co_members = .OK (0,.Full) := by
  refine ⟨union_lookup,?_⟩
  rw [union_members]
  exact offsets_generic ge.genv_cenv

private theorem eval_environment {m : CC.Mem} (resource : Storage m) (env : CC.Env)
    (locals : ∀ i,env.get (localName i) = some (resource.block i,localType i))
    (globals : ∀ i,env.get (globalName i) = none) (le : CC.TempEnv) (before : CC.Mem) :
    ∀ i : Fin 16,CC.doEvalExpr ge env le before (rhs i) = some (prevalue resource i) := by
  have b0 : env.get ___a64_stack =
      some (resource.block 0,CC.tvolatile (.Tunion __5191 CC.noattr)) := locals 0
  have b1 : env.get ___a64_stack_payload =
      some (resource.block 1,CC.tarray (CC.tvolatile CC.tulong) 1) := locals 1
  have b2 : env.get ___a64_stack_tag =
      some (resource.block 2,CC.tarray CC.tuchar 8) := locals 2
  have b3 : env.get ___a64_sim_helper_ctx =
      some (resource.block 3,CC.tptr CC.tvoid) := locals 3
  have b4 : env.get ___a64_sim_helper_abi_base =
      some (resource.block 4,CC.tptr CC.tvoid) := locals 4
  have b5 : env.get ___a64_sim_is_xdp = some (resource.block 5,CC.tuchar) := locals 5
  have b6 : env.get ___a64_sim_abi_kind = some (resource.block 6,CC.tuchar) := locals 6
  have b7 : env.get ___a64_sim_skb_ctx =
      some (resource.block 7,CC.tptr (.Tstruct ___sk_buff CC.noattr)) := locals 7
  have b8 : env.get ___a64_sim_abi =
      some (resource.block 8,.Tstruct _arm64_sim_xdp_abi CC.noattr) := locals 8
  have g0 : env.get _kprog_arm64_payload_load = none := globals 0
  have g1 : env.get _kprog_arm64_payload_store = none := globals 1
  have s0 : CC.Genv.findSymbol ge.genv_genv _kprog_arm64_payload_load = some (globalBlock 0) := symbols 0
  have s1 : CC.Genv.findSymbol ge.genv_genv _kprog_arm64_payload_store = some (globalBlock 1) := symbols 1
  have evaluated : ∀ i : Fin 16,CC.doEvalExpr ge env le before (expression i) =
      some (prevalue resource i) := by
    simp only [Fin.forall_fin_succ,Fin.forall_fin_zero]
    repeat' apply And.intro
    · change CC.doEvalExpr ge env le before (.Efield (.Evar ___a64_stack (CC.tvolatile (.Tunion __5191 CC.noattr))) _b (CC.tvolatile (CC.tarray CC.tuchar 32))) = some (.Vptr (resource.block 0) 0)
      simp [CC.doEvalExpr,CC.lvalOfVar,b0,CC.doDerefLoc,CC.accessMode,CC.typeof,CC.lvalOfField,union_layout.1,union_layout.2.1,CC.tvolatile,CC.tattr,CC.tarray]
      all_goals rfl
    · change CC.doEvalExpr ge env le before (.Efield (.Evar ___a64_stack (CC.tvolatile (.Tunion __5191 CC.noattr))) _q (CC.tvolatile (CC.tarray CC.tulong 4))) = some (.Vptr (resource.block 0) 0)
      simp [CC.doEvalExpr,CC.lvalOfVar,b0,CC.doDerefLoc,CC.accessMode,CC.typeof,CC.lvalOfField,union_layout.1,union_layout.2.2,CC.tvolatile,CC.tattr,CC.tarray]
      all_goals rfl
    · change CC.doEvalExpr ge env le before (.Evar ___a64_stack_payload (CC.tarray (CC.tvolatile CC.tulong) 1)) = some (.Vptr (resource.block 1) 0)
      simp [CC.doEvalExpr,CC.lvalOfVar,b1,CC.doDerefLoc,CC.accessMode,CC.tarray]
      all_goals rfl
    · change CC.doEvalExpr ge env le before (.Evar _kprog_arm64_payload_load (globalType 0)) = some (.Vptr (globalBlock 0) 0)
      simp [CC.doEvalExpr,CC.lvalOfVar,g0,s0,CC.doDerefLoc,global_modes 0]
      all_goals rfl
    · change CC.doEvalExpr ge env le before (.Evar _kprog_arm64_payload_store (globalType 1)) = some (.Vptr (globalBlock 1) 0)
      simp [CC.doEvalExpr,CC.lvalOfVar,g1,s1,CC.doDerefLoc,global_modes 1]
      all_goals rfl
    · change CC.doEvalExpr ge env le before (.Evar ___a64_stack_tag (CC.tarray CC.tuchar 8)) = some (.Vptr (resource.block 2) 0)
      simp [CC.doEvalExpr,CC.lvalOfVar,b2,CC.doDerefLoc,CC.accessMode,CC.tarray]
      all_goals rfl
    · change CC.doEvalExpr ge env le before (.Esizeof (CC.tarray (CC.tvolatile CC.tuchar) 32) CC.tulong) = some (.Vlong (32#64))
      rfl
    · change CC.doEvalExpr ge env le before (.Ebinop .Odiv (.Esizeof (CC.tarray (CC.tvolatile CC.tulong) 1) CC.tulong) (.Esizeof (CC.tvolatile CC.tulong) CC.tulong) CC.tulong) = some (.Vlong (1#64))
      rfl
    · change CC.doEvalExpr ge env le before (.Esizeof (CC.tarray CC.tuchar 8) CC.tulong) = some (.Vlong (8#64))
      rfl
    · change CC.doEvalExpr ge env le before (.Econst_long (32#64) CC.tlong) = some (.Vlong (32#64))
      rfl
    · change CC.doEvalExpr ge env le before (.Eaddrof (.Evar ___a64_sim_helper_ctx (CC.tptr CC.tvoid)) (CC.tptr (CC.tptr CC.tvoid))) = some (.Vptr (resource.block 3) 0)
      simp [CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,b3]
      all_goals rfl
    · change CC.doEvalExpr ge env le before (.Eaddrof (.Evar ___a64_sim_helper_abi_base (CC.tptr CC.tvoid)) (CC.tptr (CC.tptr CC.tvoid))) = some (.Vptr (resource.block 4) 0)
      simp [CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,b4]
      all_goals rfl
    · change CC.doEvalExpr ge env le before (.Eaddrof (.Evar ___a64_sim_is_xdp (CC.tuchar)) (CC.tptr (CC.tuchar))) = some (.Vptr (resource.block 5) 0)
      simp [CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,b5]
      all_goals rfl
    · change CC.doEvalExpr ge env le before (.Eaddrof (.Evar ___a64_sim_abi_kind (CC.tuchar)) (CC.tptr (CC.tuchar))) = some (.Vptr (resource.block 6) 0)
      simp [CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,b6]
      all_goals rfl
    · change CC.doEvalExpr ge env le before (.Eaddrof (.Evar ___a64_sim_skb_ctx (CC.tptr (.Tstruct ___sk_buff CC.noattr))) (CC.tptr (CC.tptr (.Tstruct ___sk_buff CC.noattr)))) = some (.Vptr (resource.block 7) 0)
      simp [CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,b7]
      all_goals rfl
    · change CC.doEvalExpr ge env le before (.Eaddrof (.Evar ___a64_sim_abi (.Tstruct _arm64_sim_xdp_abi CC.noattr)) (CC.tptr (.Tstruct _arm64_sim_xdp_abi CC.noattr))) = some (.Vptr (resource.block 8) 0)
      simp [CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,b8]
      all_goals rfl
    · trivial
  intro i
  rw [source_form i]
  exact evaluated i

/-- Every original RHS derives its real local/global address or scalar value. -/
theorem source_values {m : CC.Mem} (resource : Storage m) (le : CC.TempEnv) (before : CC.Mem) :
    ∀ i : Fin 16,CC.doEvalExpr ge (allocation m).1 le before (rhs i) = some (prevalue resource i) :=
  eval_environment resource (allocation m).1 resource.binding (global_bindings m) le before

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderTailValues
