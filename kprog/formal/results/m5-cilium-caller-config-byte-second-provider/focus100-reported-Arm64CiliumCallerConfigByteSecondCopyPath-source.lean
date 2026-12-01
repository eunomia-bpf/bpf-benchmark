import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondCopyRead

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondCopyPath
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

/-- Exact original final width>=2 conditional, inside the exported s810
width8/4/2 dispatch. The actual pointer-prefix endpoint must reach this node. -/
noncomputable def choice : CC.Stmt := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(s_trusted_arm64_arm64_sim_xdp_810)) none
    let mut current := original
    for _ in [:2] do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf current)
      unless node.isAppOfArity ``CC.Stmt.Sifthenelse 3 do throwError "original second byte width dispatch changed"
      current := node.getAppArgs[2]!
    Lean.Elab.Tactic.closeMainGoal `actual_second_copy_choice current

private structure Parts where
  condition : CC.Expr
  other : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(choice)) none
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless node.isAppOfArity ``CC.Stmt.Sifthenelse 3 do throwError "original width1/2 copy selection changed"
    Lean.Elab.Tactic.closeMainGoal `actual_byte_copy_choice
      (← Lean.Meta.mkAppM ``Parts.mk #[node.getAppArgs[0]!,node.getAppArgs[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_byte_copy_choice_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def condition : CC.Expr := by run_tac cache (← `(parts.condition))
private noncomputable def other : CC.Stmt := by run_tac cache (← `(parts.other))

theorem source : choice =
    .Sifthenelse condition other Arm64CiliumCallerConfigByteSecondCopy.one := rfl
private theorem condition_value (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (width : le.get ___kprog_a64_lb_width__11 = some (.Vint (1#32))) :
    CC.doEvalExpr ge e le m condition = some (.Vint (0#32)) := by
  simp only [condition,CC.doEvalExpr,width]
  rfl
private theorem condition_type : CC.typeof condition = CC.tint := rfl
private theorem bool_zero (m : CC.Mem) : CC.Cop.boolVal (.Vint (0#32)) CC.tint m = some false := rfl
private noncomputable def body : CC.Stmt :=
  .Ssequence Arm64CiliumCallerConfigByteSecondCopy.copy Arm64CiliumCallerConfigByteSecondCopy.tail
private noncomputable def outer (k : CC.Cont) : CC.Cont := .Kloop1 body .Sbreak k

/-- Compose the actual selected original width1 branch, real memcpy byte effect,
actual local unsigned read/extension and both loop exits. The source byte and
writable destination create the SAME storebytes witness used by every step. -/
theorem execute {before : CC.Mem} {src dst : CC.Block} (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont)
    (value : BitVec 8)
    (read : CC.Mem.loadbytes before src 0 1 = some [.Byte value])
    (right : CC.Mem.validAccess before .Mint8unsigned dst 0 .Writable = true)
    (binding : e.get ___kprog_c_load_value__51 = some (dst,CC.tuchar))
    (pointer : le.get ___kprog_a64_lb_addr__11 = some (.Vptr src 0))
    (offset : le.get ___a64_memory_off__3 = some (.Vlong 0))
    (width : le.get ___kprog_a64_lb_width__11 = some (.Vint (1#32))) :
    ∃ effect : Arm64CiliumCallerConfigByteCopy.Stores before src dst,
      effect.value = .Byte value ∧
      CC.Star (CC.Step2 ge) (.State procedure choice k e le before) CC.E0
        (.State procedure .Sskip k e (Arm64CiliumCallerConfigByteSecondCopyRead.resultEnv le value) effect.after) := by
  obtain ⟨effect⟩ := Arm64CiliumCallerConfigByteCopy.stores (.Byte value) read right
  have same : effect.value = .Byte value := by
    have equal := effect.read.symm.trans read
    exact List.cons.inj (Option.some.inj equal) |>.1
  have choose : InternalRun ge 1 (.State procedure choice k e le before)
      (.State procedure Arm64CiliumCallerConfigByteSecondCopy.one k e le before) := by
    rw [source]
    refine InternalRun.step trivial (CC.doStep_sound _ _ _ _ ?_) (.refl _)
    simp only [CC.doStep,condition_value e le before width,condition_type,bool_zero,ite_false,Bool.false_eq_true]
  have prepare : InternalRun ge 2 (.State procedure Arm64CiliumCallerConfigByteSecondCopy.one k e le before)
      (.State procedure Arm64CiliumCallerConfigByteSecondCopy.copy
        (.Kseq Arm64CiliumCallerConfigByteSecondCopy.tail (outer k)) e le before) := by
    rw [Arm64CiliumCallerConfigByteSecondCopy.source.1]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))
  have copyStep := Arm64CiliumCallerConfigByteSecondCopy.builtin effect e le
    (.Kseq Arm64CiliumCallerConfigByteSecondCopy.tail (outer k)) binding pointer offset
  have copied : CC.Star (CC.Step2 ge)
      (.State procedure Arm64CiliumCallerConfigByteSecondCopy.copy
        (.Kseq Arm64CiliumCallerConfigByteSecondCopy.tail (outer k)) e le before) CC.E0
      (.State procedure .Sskip (.Kseq Arm64CiliumCallerConfigByteSecondCopy.tail (outer k)) e le effect.after) :=
    .step _ _ _ _ _ _ copyStep (.refl _) rfl
  have next : InternalRun ge 1
      (.State procedure .Sskip (.Kseq Arm64CiliumCallerConfigByteSecondCopy.tail (outer k)) e le effect.after)
      (.State procedure Arm64CiliumCallerConfigByteSecondCopy.tail (outer k) e le effect.after) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have scalar := Arm64CiliumCallerConfigByteSecondCopyRead.execute effect value same e binding le (outer k)
  have leave : InternalRun ge 2
      (.State procedure .Sskip (outer k) e (Arm64CiliumCallerConfigByteSecondCopyRead.resultEnv le value) effect.after)
      (.State procedure .Sskip k e (Arm64CiliumCallerConfigByteSecondCopyRead.resultEnv le value) effect.after) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))
  refine ⟨effect,same,?_⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using
    star_trans ((choose.trans prepare).sound) (star_trans copied ((next.trans (scalar.trans leave)).sound))

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondCopyPath
