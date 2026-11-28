import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderVectorNullEntry
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderTailSymbols
import KProgFormal.ClightRefinement.Arm64CiliumCallerHeaderTailSource

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderTailSource
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerHeaderSource (Header headerType)
open Arm64CiliumCallerHeaderTailSource (site lhs offset pointerOffset)

private noncomputable def composite : CC.Composite := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerLinkedHeaderSource.layout
    let lookup := info.type.getAppArgs[0]!
    unless lookup.isAppOfArity ``Eq 3 do throwError "linked header lookup certificate changed"
    let rhs := lookup.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "linked header composite absent"
    Lean.Elab.Tactic.closeMainGoal `actual_linked_header_composite_data rhs.getAppArgs[1]!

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
private noncomputable def field (i : Fin 16) : CC.Ident :=
  (#[_b,_q,_payload,_payload_load,_payload_store,_stack_tags,_capacity,_payload_words,
      _tag_bytes,_bias,_helper_context,_helper_abi_base,_is_xdp,_abi_kind,_skb_context,_abi])[i.val]'(by change i.val < 16;exact i.isLt)
private theorem fields : ∀ i : Fin 16,(site i).field = field i := by decide +kernel

private theorem member_maps (env : CC.CompositeEnv) :
    ∀ m,m ∈ members → ∀ pos : Int,
      CC.nextField env pos m = CC.nextField (CC.PTree.empty : CC.CompositeEnv) pos m ∧
      CC.layoutField env pos m = CC.layoutField (CC.PTree.empty : CC.CompositeEnv) pos m := by
  intro m contained
  simp only [members,List.mem_cons,List.not_mem_nil,or_false] at contained
  rcases contained with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  all_goals intro pos
  all_goals constructor <;> rfl

private theorem field_map_eq (env ref : CC.CompositeEnv) (id : CC.Ident) :
    ∀ (ms : List CC.Member),
      (∀ m,m ∈ ms → ∀ pos : Int,
        CC.nextField env pos m = CC.nextField ref pos m ∧
        CC.layoutField env pos m = CC.layoutField ref pos m) →
      ∀ pos : Int,CC.fieldOffsetRec env id pos ms = CC.fieldOffsetRec ref id pos ms := by
  intro ms
  induction ms with
  | nil => intro same pos;rfl
  | cons m ms ih =>
    intro same pos
    by_cases found : id = m.name
    · simp only [CC.fieldOffsetRec,ite_eq_left found]
      exact (same m List.mem_cons_self pos).2
    · simp only [CC.fieldOffsetRec,ite_eq_right found]
      rw [(same m List.mem_cons_self pos).1]
      exact ih (fun x member p => same x (List.mem_cons_of_mem m member) p)
        (CC.nextField ref pos m)

private theorem offsets_empty :
    ∀ i : Fin 16,CC.fieldOffset (CC.PTree.empty : CC.CompositeEnv) (field i) members =
      .OK (offset i,.Full) := by decide +kernel

private theorem offsets_generic (env : CC.CompositeEnv) :
    ∀ i : Fin 16,CC.fieldOffset env (field i) members = .OK (offset i,.Full) := by
  intro i
  change CC.fieldOffsetRec env (field i) 0 members = _
  rw [field_map_eq env CC.PTree.empty (field i) members (member_maps env) 0]
  exact offsets_empty i

theorem layout :
    ge.genv_cenv.get _kprog_arm64_entry = some composite ∧
    (∀ i : Fin 16,CC.fieldOffset ge.genv_cenv (site i).field composite.co_members =
      .OK (offset i,.Full)) := by
  refine ⟨Arm64CiliumCallerLinkedHeaderSource.layout.1,?_⟩
  intro i
  rw [fields i,composite_members]
  exact offsets_generic ge.genv_cenv i

theorem target_locations {m : CC.Mem} (header : Header m) (le : CC.TempEnv) (before : CC.Mem) :
    ∀ i : Fin 16,CC.doEvalLvalue ge (allocation m).1 le before (lhs i) =
      some (header.block,pointerOffset i,.Full) := by
  intro i
  have bound : (allocation m).1.get ___a64_entry =
      some (header.block,.Tstruct _kprog_arm64_entry CC.noattr) := header.binding
  simp [lhs,headerType,CC.doEvalLvalue,CC.doEvalExpr,CC.lvalOfVar,bound,
    CC.doDerefLoc,CC.accessMode,CC.typeof,CC.lvalOfField,layout.1,layout.2 i,pointerOffset]

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderTailSource
