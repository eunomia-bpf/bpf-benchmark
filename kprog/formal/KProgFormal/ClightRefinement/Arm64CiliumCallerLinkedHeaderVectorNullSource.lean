import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderEntry
import KProgFormal.ClightRefinement.Arm64CiliumCallerHeaderVectorNullSource

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderVectorNullSource
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerHeaderSource (Header headerType)
open Arm64CiliumCallerHeaderVectorNullSource
  (pointerType arrayType field baseOffset lane arrayExpr lhs rhs pointerOffset)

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
private theorem offsets_generic (env : CC.CompositeEnv) :
    CC.fieldOffset env _vector_lo members = .OK (96,.Full) ∧
    CC.fieldOffset env _vector_hi members = .OK (352,.Full) := by
  constructor <;> rfl

/-- Reuse the SAME actual linked header lookup;both array offsets are checked. -/
theorem layout :
    ge.genv_cenv.get _kprog_arm64_entry = some composite ∧
    (∀ i : Fin 64,CC.fieldOffset ge.genv_cenv (field i) composite.co_members =
      .OK (baseOffset i,.Full)) := by
  refine ⟨Arm64CiliumCallerLinkedHeaderSource.layout.1,?_⟩
  intro i
  rw [composite_members]
  unfold field baseOffset
  split
  · exact (offsets_generic ge.genv_cenv).1
  · exact (offsets_generic ge.genv_cenv).2

private theorem array_values_bound (env : CC.Env) (block : CC.Block)
    (bound : env.get ___a64_entry = some (block,.Tstruct _kprog_arm64_entry CC.noattr))
    (le : CC.TempEnv) (before : CC.Mem) (i : Fin 64) :
    CC.doEvalExpr ge env le before (arrayExpr i) =
      some (.Vptr block
        (CC.Integers.Ptrofs.add CC.Integers.Ptrofs.zero (CC.Integers.Ptrofs.repr (baseOffset i)))) := by
  simp [arrayExpr,headerType,arrayType,pointerType,CC.tarray,CC.doEvalExpr,CC.lvalOfVar,bound,
    CC.doDerefLoc,CC.accessMode,CC.typeof,CC.lvalOfField,layout.1,layout.2 i]

/-- The original array field decays to its real header address without loading memory. -/
theorem array_values {m : CC.Mem} (header : Header m) (le : CC.TempEnv) (before : CC.Mem) :
    ∀ i : Fin 64,CC.doEvalExpr ge (allocation m).1 le before (arrayExpr i) =
      some (.Vptr header.block
        (CC.Integers.Ptrofs.add CC.Integers.Ptrofs.zero (CC.Integers.Ptrofs.repr (baseOffset i)))) :=
  fun i => array_values_bound (allocation m).1 header.block header.binding le before i

private theorem add_array_address (g : CC.CGenv) (env : CC.Env) (le : CC.TempEnv) (before : CC.Mem)
    (a : CC.Expr) (n : BitVec 32) (b : CC.Block) (ofs : CC.Integers.Ptrofs)
    (found : CC.doEvalExpr g env le before a = some (.Vptr b ofs))
    (typed : CC.typeof a = arrayType) :
    CC.doEvalExpr g env le before
      (.Ebinop .Oadd a (.Econst_int n CC.tint) (CC.tptr pointerType)) =
      some (.Vptr b (CC.Integers.Ptrofs.add ofs
        (CC.Integers.Ptrofs.mul (CC.Integers.Ptrofs.repr 8) (CC.Cop.ptrofsOfInt .Signed n)))) := by
  simp only [CC.doEvalExpr,found]
  rw [typed]
  rfl

theorem target_locations {m : CC.Mem} (header : Header m) (le : CC.TempEnv) (before : CC.Mem) :
    ∀ i : Fin 64,CC.doEvalLvalue ge (allocation m).1 le before (lhs i) =
      some (header.block,pointerOffset i,.Full) := by
  intro i
  have binary : CC.doEvalExpr ge (allocation m).1 le before
      (.Ebinop .Oadd (arrayExpr i) (.Econst_int (CC.Integers.Int.repr (lane i)) CC.tint)
        (CC.tptr pointerType)) = some (.Vptr header.block (pointerOffset i)) :=
    add_array_address ge (allocation m).1 le before (arrayExpr i)
      (CC.Integers.Int.repr (lane i)) header.block _
      (array_values header le before i) rfl
  simp only [lhs,CC.doEvalLvalue,binary]

theorem rhs_value (before : CC.Mem) (env : CC.Env) (le : CC.TempEnv) :
    CC.doEvalExpr ge env le before rhs = some (.Vlong (0#64)) := rfl

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedHeaderVectorNullSource
