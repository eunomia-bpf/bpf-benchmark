import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtSecondDone

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtRoute
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpComponent
open Arm64CiliumCallerConfigLdpMrtSecond (afterIf)
open Arm64CiliumCallerConfigLdpMrtSwitch (proveComponentWith)

private structure Parts where
  route : CC.Stmt
  afterRoute : CC.Stmt
  payload0 : CC.Stmt
  afterPayload0 : CC.Stmt
  payload1 : CC.Stmt
  afterPayload1 : CC.Stmt
  writeLow : CC.Stmt
  writeHigh : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label20 pair route statement changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(afterIf)) none
    let a ← peel original ``CC.Stmt.Ssequence 2
    let b ← peel a[1]! ``CC.Stmt.Ssequence 2
    let c ← peel b[1]! ``CC.Stmt.Ssequence 2
    let d ← peel c[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_ldp_route_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[a[0]!,a[1]!,b[0]!,b[1]!,c[0]!,c[1]!,d[0]!,d[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_ldp_route_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def route : CC.Stmt := by run_tac cache (← `(parts.route))
noncomputable def afterRoute : CC.Stmt := by run_tac cache (← `(parts.afterRoute))
noncomputable def payload0 : CC.Stmt := by run_tac cache (← `(parts.payload0))
noncomputable def afterPayload0 : CC.Stmt := by run_tac cache (← `(parts.afterPayload0))
noncomputable def payload1 : CC.Stmt := by run_tac cache (← `(parts.payload1))
noncomputable def afterPayload1 : CC.Stmt := by run_tac cache (← `(parts.afterPayload1))
noncomputable def writeLow : CC.Stmt := by run_tac cache (← `(parts.writeLow))
noncomputable def writeHigh : CC.Stmt := by run_tac cache (← `(parts.writeHigh))

theorem source : afterIf = .Ssequence route afterRoute ∧ afterRoute = .Ssequence payload0 afterPayload0 ∧
    afterPayload0 = .Ssequence payload1 afterPayload1 ∧ afterPayload1 = .Ssequence writeLow writeHigh := ⟨rfl,rfl,rfl,rfl⟩

/-- The route of the pair load (opcode LDP, width 8, both tags non-scalar) sets
both route bits: the mask is 3. -/
theorem route_stmt (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (width : le.get ___a64_l_width__6 = some (.Vint 8))
    (t0 : le.get ___a64_pm_t0__1 = some (.Vint 2))
    (t1 : le.get ___a64_pm_t1__1 = some (.Vint 3)) :
    ∃ count reached, InternalRun ge count (.State procedure route k e le memory)
      (.State procedure .Sskip k e reached memory) ∧
      reached.get ___a64_pm_mask__1 = some (CC.Val.Vlong (3#64)) ∧
      reached.get ___a64_pm_t0__1 = le.get ___a64_pm_t0__1 ∧
      reached.get ___a64_pm_t1__1 = le.get ___a64_pm_t1__1 ∧
      reached.get ___a64_pm_v0__1 = le.get ___a64_pm_v0__1 ∧
      reached.get ___a64_pm_v1__1 = le.get ___a64_pm_v1__1 ∧
      reached.get ___a64_l_width__6 = le.get ___a64_l_width__6 ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 ∧
      reached.get ___a64_pm_load__1 = le.get ___a64_pm_load__1 := by
  ldp_component_with [] [width,t0,t1]

/-- From the statements after the second tag: the route leaves the mask 3 and keeps
the tags, values, width, slot count, high offset and load flag. -/
theorem route_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (width : le.get ___a64_l_width__6 = some (.Vint 8))
    (t0 : le.get ___a64_pm_t0__1 = some (.Vint 2))
    (t1 : le.get ___a64_pm_t1__1 = some (.Vint 3)) :
    ∃ n reached, InternalRun ge n (.State procedure afterIf k e le memory)
      (.State procedure afterRoute k e reached memory) ∧
      reached.get ___a64_pm_mask__1 = some (CC.Val.Vlong (3#64)) ∧
      reached.get ___a64_pm_t0__1 = le.get ___a64_pm_t0__1 ∧
      reached.get ___a64_pm_t1__1 = le.get ___a64_pm_t1__1 ∧
      reached.get ___a64_pm_v0__1 = le.get ___a64_pm_v0__1 ∧
      reached.get ___a64_pm_v1__1 = le.get ___a64_pm_v1__1 ∧
      reached.get ___a64_l_width__6 = le.get ___a64_l_width__6 ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 ∧
      reached.get ___a64_pm_load__1 = le.get ___a64_pm_load__1 := by
  obtain ⟨n,reached,r,h⟩ := route_stmt e le memory (.Kseq afterRoute k) width t0 t1
  refine ⟨1 + n + 1,reached,?_,h⟩
  have enter : InternalRun ge 1 (.State procedure afterIf k e le memory)
      (.State procedure route (.Kseq afterRoute k) e le memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have leave : InternalRun ge 1 (.State procedure .Sskip (.Kseq afterRoute k) e reached memory)
      (.State procedure afterRoute k e reached memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  exact (enter.trans r).trans leave

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtRoute
