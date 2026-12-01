import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondCopy
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCopyRead

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondCopyRead
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  read : CC.Stmt
  extend : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteSecondCopy.tail)) none
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual copied-byte read/extension changed"
    Lean.Elab.Tactic.closeMainGoal `actual_copied_byte_tail
      (← Lean.Meta.mkAppM ``Parts.mk node.getAppArgs)
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_copied_byte_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def readStmt : CC.Stmt := by run_tac cache (← `(parts.read))
private noncomputable def extendStmt : CC.Stmt := by run_tac cache (← `(parts.extend))

theorem source : Arm64CiliumCallerConfigByteSecondCopy.tail = .Ssequence readStmt extendStmt ∧
    readStmt = .Sset _t'13425 (.Evar ___kprog_c_load_value__51 CC.tuchar) ∧
    extendStmt = .Sset ___kprog_a64_lb_value__11 (.Ecast (.Etempvar _t'13425 CC.tuchar) CC.tulong) := ⟨rfl,rfl,rfl⟩

open Arm64CiliumCallerConfigByteCopyRead (decode_byte)
private theorem widen_byte : ∀ value : BitVec 8,
    CC.Cop.castIntLong .Unsigned (value.setWidth 32) = value.setWidth 64 := by decide +kernel

noncomputable def resultEnv (le : CC.TempEnv) (value : BitVec 8) : CC.TempEnv :=
  (le.set _t'13425 (.Vint (value.setWidth 32))).set ___kprog_a64_lb_value__11 (.Vlong (value.setWidth 64))

private theorem read_value {before : CC.Mem} {src dst : CC.Block}
    (effect : Arm64CiliumCallerConfigByteCopy.Stores before src dst) (value : BitVec 8)
    (byte : effect.value = .Byte value) (e : CC.Env)
    (binding : e.get ___kprog_c_load_value__51 = some (dst,CC.tuchar)) (le : CC.TempEnv) :
    CC.doEvalExpr ge e le effect.after (.Evar ___kprog_c_load_value__51 CC.tuchar) = some (.Vint (value.setWidth 32)) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true]
  have actual := Arm64CiliumCallerConfigByteCopy.readback effect
  rw [byte,decode_byte value] at actual
  exact actual
private theorem extend_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (value : BitVec 8)
    (read : le.get _t'13425 = some (.Vint (value.setWidth 32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar _t'13425 CC.tuchar) CC.tulong) =
      some (.Vlong (value.setWidth 64)) := by
  simp only [CC.doEvalExpr,read,CC.Cop.semCast,CC.Cop.classifyCast,CC.typeof,
    CC.typeconv,CC.removeAttributes,CC.tattr,CC.tuchar,CC.tulong]
  change some (CC.Val.Vlong (CC.Cop.castIntLong .Unsigned (value.setWidth 32))) = _
  rw [widen_byte value]

/-- Execute the actual four source steps on the SAME storebytes result heap.
The scalar byte is justified by the actual copied MemVal constructor; a
completed reader result or native register agreement is not supplied. -/
theorem execute {before : CC.Mem} {src dst : CC.Block}
    (effect : Arm64CiliumCallerConfigByteCopy.Stores before src dst) (value : BitVec 8)
    (byte : effect.value = .Byte value) (e : CC.Env)
    (binding : e.get ___kprog_c_load_value__51 = some (dst,CC.tuchar))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 4 (.State procedure Arm64CiliumCallerConfigByteSecondCopy.tail k e le effect.after)
      (.State procedure .Sskip k e (resultEnv le value) effect.after) := by
  apply internalRun_of_steps
  all_goals
    simp only [source.1,source.2.1,source.2.2,steps,InternalPath,InternalState,CC.doStep,
      read_value effect value byte e binding,
      extend_value e (le.set _t'13425 (.Vint (value.setWidth 32))) effect.after value (CC.PTree.gss _ _ _),resultEnv,CC.PTree.gss,
      CC.E0,CC.Eapp,List.nil_append] <;> trivial

theorem value (le : CC.TempEnv) (byte : BitVec 8) :
    (resultEnv le byte).get ___kprog_a64_lb_value__11 = some (.Vlong (byte.setWidth 64)) :=
  CC.PTree.gss _ _ _

/-- An undefined decoded byte is NOT silently replaced by a successful
unsigned cast. The actual exported cast refuses this source value. -/
theorem undefined_cast (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get _t'13425 = some CC.Val.Vundef) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar _t'13425 CC.tuchar) CC.tulong) = none := by
  simp only [CC.doEvalExpr,read]
  rfl

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondCopyRead
