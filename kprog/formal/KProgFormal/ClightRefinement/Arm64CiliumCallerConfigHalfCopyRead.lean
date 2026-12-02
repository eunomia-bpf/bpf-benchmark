import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfCopy

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfCopyRead
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)

variable (world : CC.CGenv)

private structure Parts where
  read : CC.Stmt
  extend : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigHalfCopy.tail)) none
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual halfword read/extension changed"
    Lean.Elab.Tactic.closeMainGoal `actual_copied_half_tail
      (← Lean.Meta.mkAppM ``Parts.mk node.getAppArgs)
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_copied_half_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def readStmt : CC.Stmt := by run_tac cache (← `(parts.read))
private noncomputable def extendStmt : CC.Stmt := by run_tac cache (← `(parts.extend))

theorem source : Arm64CiliumCallerConfigHalfCopy.tail = .Ssequence readStmt extendStmt ∧
    readStmt = .Sset _t'13036 (.Evar ___kprog_c_load_value__89 CC.tushort) ∧
    extendStmt = .Sset ___kprog_a64_lb_value__20 (.Ecast (.Etempvar _t'13036 CC.tushort) CC.tulong) := ⟨rfl,rfl,rfl⟩

/-- The unsigned halfword decoded from the two original packet bytes. -/
def word (lo hi : CC.Byte) : CC.Integers.Int :=
  CC.Integers.Int.zero_ext 16 (CC.Integers.Int.repr (CC.decodeInt [lo,hi]))
def widened (lo hi : CC.Byte) : CC.Integers.Int64 := CC.Cop.castIntLong .Unsigned (word lo hi)
theorem decode_bytes (lo hi : CC.Byte) :
    CC.decodeVal .Mint16unsigned [.Byte lo,.Byte hi] = .Vint (word lo hi) := rfl

noncomputable def resultEnv (le : CC.TempEnv) (lo hi : CC.Byte) : CC.TempEnv :=
  (le.set _t'13036 (.Vint (word lo hi))).set ___kprog_a64_lb_value__20 (.Vlong (widened lo hi))

private theorem read_value {before : CC.Mem} {src dst : CC.Block}
    (effect : Arm64CiliumCallerConfigHalfCopy.Stores before src dst) (lo hi : CC.Byte)
    (low : effect.lo = .Byte lo) (high : effect.hi = .Byte hi) (e : CC.Env)
    (binding : e.get ___kprog_c_load_value__89 = some (dst,CC.tushort)) (le : CC.TempEnv) :
    CC.doEvalExpr world e le effect.after (.Evar ___kprog_c_load_value__89 CC.tushort) =
      some (.Vint (word lo hi)) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true]
  have actual := Arm64CiliumCallerConfigHalfCopy.readback effect
  rw [low,high,decode_bytes] at actual
  exact actual
private theorem extend_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (lo hi : CC.Byte)
    (read : le.get _t'13036 = some (.Vint (word lo hi))) :
    CC.doEvalExpr world e le memory (.Ecast (.Etempvar _t'13036 CC.tushort) CC.tulong) =
      some (.Vlong (widened lo hi)) := by
  simp only [CC.doEvalExpr,read]
  rfl

/-- The exported local read and unsigned extension execute on the same heap
that the original two-byte memcpy produced. -/
theorem execute {before : CC.Mem} {src dst : CC.Block}
    (effect : Arm64CiliumCallerConfigHalfCopy.Stores before src dst) (lo hi : CC.Byte)
    (low : effect.lo = .Byte lo) (high : effect.hi = .Byte hi) (e : CC.Env)
    (binding : e.get ___kprog_c_load_value__89 = some (dst,CC.tushort))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun world 4 (.State procedure Arm64CiliumCallerConfigHalfCopy.tail k e le effect.after)
      (.State procedure .Sskip k e (resultEnv le lo hi) effect.after) := by
  apply internalRun_of_steps
  all_goals
    simp only [source.1,source.2.1,source.2.2,steps,InternalPath,InternalState,CC.doStep,
      read_value world effect lo hi low high e binding,
      extend_value world e (le.set _t'13036 (.Vint (word lo hi))) effect.after lo hi (CC.PTree.gss _ _ _),
      resultEnv,CC.PTree.gss,CC.E0,CC.Eapp,List.nil_append] <;> trivial

theorem value (le : CC.TempEnv) (lo hi : CC.Byte) :
    (resultEnv le lo hi).get ___kprog_a64_lb_value__20 = some (.Vlong (widened lo hi)) := CC.PTree.gss _ _ _


/-- The complete exported halfword branch copies the two packet bytes at
source offset 12, reads the actual unsigned local, extends it, and exits its
original loop on the same destination heap. -/
theorem packet_read {before : CC.Mem} {src dst : CC.Block}
    (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) (lo hi : CC.Byte)
    (read : CC.Mem.loadbytes before src 12 2 = some [.Byte lo,.Byte hi])
    (right : CC.Mem.validAccess before .Mint16unsigned dst 0 .Writable = true)
    (binding : e.get ___kprog_c_load_value__89 = some (dst,CC.tushort))
    (pointer : le.get ___kprog_a64_lb_addr__20 = some (.Vptr src 0))
    (offset : le.get ___a64_memory_off__6 = some (.Vlong 12)) :
    ∃ effect : Arm64CiliumCallerConfigHalfCopy.Stores before src dst,
      effect.lo = .Byte lo ∧ effect.hi = .Byte hi ∧
      CC.Star (CC.Step2 world)
        (.State procedure Arm64CiliumCallerConfigHalfCopy.two k e le before) CC.E0
        (.State procedure .Sskip k e (resultEnv le lo hi) effect.after) := by
  obtain ⟨effect⟩ := Arm64CiliumCallerConfigHalfCopy.stores (.Byte lo) (.Byte hi) read right
  have same := List.cons.inj (Option.some.inj (effect.read.symm.trans read))
  have low : effect.lo = .Byte lo := same.1
  have high : effect.hi = .Byte hi := (List.cons.inj same.2).1
  let body := CC.Stmt.Ssequence Arm64CiliumCallerConfigHalfCopy.copy Arm64CiliumCallerConfigHalfCopy.tail
  let outer := CC.Cont.Kloop1 body .Sbreak k
  have prepare : InternalRun world 2
      (.State procedure Arm64CiliumCallerConfigHalfCopy.two k e le before)
      (.State procedure Arm64CiliumCallerConfigHalfCopy.copy
        (.Kseq Arm64CiliumCallerConfigHalfCopy.tail outer) e le before) := by
    rw [Arm64CiliumCallerConfigHalfCopy.source.1]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))
  have copied : CC.Star (CC.Step2 world)
      (.State procedure Arm64CiliumCallerConfigHalfCopy.copy
        (.Kseq Arm64CiliumCallerConfigHalfCopy.tail outer) e le before) CC.E0
      (.State procedure .Sskip (.Kseq Arm64CiliumCallerConfigHalfCopy.tail outer) e le effect.after) :=
    .step _ _ _ _ _ _
      (Arm64CiliumCallerConfigHalfCopy.builtin world effect e le _ binding pointer offset) (.refl _) rfl
  have next : InternalRun world 1
      (.State procedure .Sskip (.Kseq Arm64CiliumCallerConfigHalfCopy.tail outer) e le effect.after)
      (.State procedure Arm64CiliumCallerConfigHalfCopy.tail outer e le effect.after) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have scalar := execute world effect lo hi low high e binding le outer
  have leave : InternalRun world 2
      (.State procedure .Sskip outer e (resultEnv le lo hi) effect.after)
      (.State procedure .Sskip k e (resultEnv le lo hi) effect.after) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))
  refine ⟨effect,low,high,?_⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using
    star_trans prepare.sound (star_trans copied ((next.trans (scalar.trans leave)).sound))

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfCopyRead
