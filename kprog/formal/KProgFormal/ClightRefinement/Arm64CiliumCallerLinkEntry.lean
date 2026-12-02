import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkTemps0
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkTemps1
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkTemps2
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkTemps3

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLink
open Arm64CiliumCallerUnit

private theorem disjoint_var_append (params left right : List (CC.Ident × CC.Ty))
    (first : CC.listDisjoint (CC.varNames params) (CC.varNames left))
    (last : CC.listDisjoint (CC.varNames params) (CC.varNames right)) :
    CC.listDisjoint (CC.varNames params) (CC.varNames (left ++ right)) := by
  simpa only [CC.varNames,List.map_append] using
    (disjoint_append (CC.varNames params) (CC.varNames left) (CC.varNames right)).mpr ⟨first,last⟩

private partial def compose_temps (params node : Lean.Expr) : Lean.MetaM Lean.Expr := do
  let tree := node.consumeMData
  let args := tree.getAppArgs
  if tree.isAppOfArity ``List.append 3 || tree.isAppOfArity ``HAppend.hAppend 6 ||
      tree.isAppOfArity ``Append.append 4 then
    let left := args[args.size-2]!
    let right := args[args.size-1]!
    Lean.Meta.mkAppM ``disjoint_var_append #[params,left,right,← compose_temps params left,← compose_temps params right]
  else if tree.isConst then
    let name := tree.constName!.getString!
    let chunkPrefix := "l_trusted_arm64_arm64_sim_xdp_temps_"
    unless name.startsWith chunkPrefix do throwError "actual caller temporary chunk changed"
    let some index := (name.drop chunkPrefix.length).toString.toNat? | throwError "actual temporary index changed"
    pure (Lean.mkConst (Lean.Name.str `KProgFormal.ClightRefinement.Arm64CiliumCallerLink
      ("temps_" ++ toString index ++ "_disjoint")))
  else throwError "actual caller temporary append tree changed"

/-- Compose the original balanced temporary tree without normalizing its chunks. -/
private theorem params_temps_disjoint :
    CC.listDisjoint (CC.varNames procedure.fn_params) (CC.varNames procedure.fn_temps) := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerUnit.f_trusted_arm64_arm64_sim_xdp
    let source := info.value!
    unless source.isAppOfArity ``CC.Function.mk 6 do throwError "actual caller function changed"
    let params ← Lean.Elab.Term.elabTerm (← `(procedure.fn_params)) none
    Lean.Elab.Tactic.closeMainGoal `actual_temporary_disjointness
      (← compose_temps params source.getAppArgs[4]!)

private theorem names :
    CC.listNorepet (CC.varNames procedure.fn_vars) ∧
    CC.listNorepet (CC.varNames procedure.fn_params) ∧
    CC.listDisjoint (CC.varNames procedure.fn_params) (CC.varNames procedure.fn_temps) :=
  ⟨vars_norepet,params_norepet,params_temps_disjoint⟩


theorem allocated (m : CC.Mem) :
    CC.AllocVariables ge.genv_cenv CC.emptyEnv m procedure.fn_vars
      (allocation m).1 (allocation m).2 :=
  CC.doAllocVariables_sound _ _ _ _ _ _ (Prod.eta (allocation m)).symm

noncomputable def initialTemps (context : CC.Val) : CC.TempEnv :=
  (CC.createUndefTemps procedure.fn_temps).set _ctx context


theorem entry_valid (m : CC.Mem) (context : CC.Val) :
    CC.FunctionEntry2 ge procedure [context] m
      (allocation m).1 (initialTemps context) (allocation m).2 :=
  .intro names.1 names.2.1 names.2.2 (allocated m) rfl



end KProgFormal.ClightRefinement.Arm64CiliumCallerLink
