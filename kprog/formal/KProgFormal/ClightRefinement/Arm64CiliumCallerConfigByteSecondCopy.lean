import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondDataPointer
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteCopy
import CCLib.MemoryLemmas

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondCopy
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  one : CC.Stmt
  copy : CC.Stmt
  tail : CC.Stmt
  arguments : List CC.Expr
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual original width1 byte copy changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteSecondDataPointer.choice)) none
    let mut selected := original
    for _ in [:1] do
      let choice ← peel selected ``CC.Stmt.Sifthenelse 3
      selected := choice[2]!
    let loop ← peel selected ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let copy ← peel body[0]! ``CC.Stmt.Sbuiltin 4
    Lean.Elab.Tactic.closeMainGoal `actual_byte_copy_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[selected,body[0]!,body[1]!,copy[3]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_byte_copy_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def one : CC.Stmt := by run_tac cache (← `(parts.one))
noncomputable def copy : CC.Stmt := by run_tac cache (← `(parts.copy))
noncomputable def tail : CC.Stmt := by run_tac cache (← `(parts.tail))
private noncomputable def arguments : List CC.Expr := by run_tac cache (← `(parts.arguments))

theorem source : one = .Sloop (.Ssequence copy tail) .Sbreak ∧
    copy = .Sbuiltin none (.EF_memcpy 1 1) [CC.tptr CC.tuchar,CC.tptr CC.tuchar] arguments := ⟨rfl,rfl⟩

/- Reuse the same raw loadbytes/storebytes effect and its published full
permission/frontier/disjoint-load frames, without duplicating memory semantics. -/
open Arm64CiliumCallerConfigByteCopy (Stores)
variable {before : CC.Mem} {src dst : CC.Block}

private theorem arguments_eval (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (src dst : CC.Block)
    (binding : e.get ___kprog_c_load_value__51 = some (dst,CC.tuchar))
    (pointer : le.get ___kprog_a64_lb_addr__11 = some (.Vptr src 0))
    (offset : le.get ___a64_memory_off__3 = some (.Vlong 0)) :
    CC.doEvalExprlist ge e le memory arguments [CC.tptr CC.tuchar,CC.tptr CC.tuchar] =
      some [.Vptr dst 0,.Vptr src 0] := by
  simp only [arguments,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,binding,pointer,offset,
    CC.Cop.semBinaryOperation,CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semAddPtrLong,
    CC.Cop.semCast,CC.Cop.classifyCast,CC.typeof,CC.typeconv,CC.removeAttributes,CC.tattr,
    CC.tptr,CC.tvolatile,CC.tuchar,CC.tulong,CC.tlong,CC.sizeof,CC.alignof,CC.Archi.ptr64,
    CC.Integers.Int64.unsigned,CC.Integers.MI.unsigned,CC.Integers.Ptrofs.add,CC.Integers.Ptrofs.mul,
    CC.Integers.Ptrofs.repr,CC.Integers.Ptrofs.of_int64,CC.Integers.MI.add,CC.Integers.MI.mul,
    BitVec.zero_add,BitVec.one_mul,ite_true,ite_false]
  rfl

/-- The ORIGINAL builtin uses the real memcpy relation and SAME actual raw
loadbytes/storebytes effect, including self-copy. No external result oracle. -/
theorem builtin (effect : Stores before src dst) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont)
    (binding : e.get ___kprog_c_load_value__51 = some (dst,CC.tuchar))
    (pointer : le.get ___kprog_a64_lb_addr__11 = some (.Vptr src 0))
    (offset : le.get ___a64_memory_off__3 = some (.Vlong 0)) :
    CC.Step2 ge (.State procedure copy k e le before) CC.E0
      (.State procedure .Sskip k e le effect.after) := by
  rw [source.2]
  apply CC.Step.builtin (vargs := [.Vptr dst 0,.Vptr src 0]) (vres := .Vundef)
  · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ (arguments_eval e le before src dst binding pointer offset)
  · exact CC.ExtcallMemcpySem.intro _ _ _ _ _ _ _ _ (.inl rfl) (by decide +kernel)
      (by decide +kernel) (by intro _; rfl) (by intro _; rfl) (.inr (.inl rfl)) effect.read effect.write

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondCopy
