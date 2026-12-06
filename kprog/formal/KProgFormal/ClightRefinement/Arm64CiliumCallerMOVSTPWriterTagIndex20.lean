import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterScalar20

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterTagIndex20
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  body : CC.Stmt
  action : CC.Stmt
  pointer : CC.Stmt
  tail : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "original STP tag index expected {ctor}"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPWriterScalar20.after)) none
    let loop ← peel original ``CC.Stmt.Sloop 2
    let index ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let shift ← peel index[1]! ``CC.Stmt.Ssequence 2
    let tags ← peel shift[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_stp_tag_index
      (← Lean.Meta.mkAppM ``Parts.mk #[loop[0]!,shift[1]!,tags[0]!,tags[1]!])

noncomputable def stage : CC.Stmt := Arm64CiliumCallerMOVSTPWriterScalar20.after
noncomputable def body : CC.Stmt := parts.body
noncomputable def after : CC.Stmt := parts.action
noncomputable def continuation (k : CC.Cont) : CC.Cont := .Kloop1 body .Sbreak k

theorem source : stage = .Sloop body .Sbreak := rfl
theorem body_source : body = .Ssequence
    (.Sset ___ti__10 (.Ebinop .Oshr (.Ecast (.Etempvar ___a64_stw_tag_index__2 CC.tulong) CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 3) CC.tint) CC.tulong))
    (.Ssequence (.Sset ___ts__6 (.Ecast
      (.Ebinop .Omul (.Ebinop .Oand (.Etempvar ___ti__10 CC.tulong)
        (.Econst_int (CC.Integers.Int.repr 7) CC.tuint) CC.tulong)
        (.Econst_int (CC.Integers.Int.repr 8) CC.tuint) CC.tulong) CC.tuint)) after) := rfl
theorem after_source : after = .Ssequence parts.pointer parts.tail := rfl

private theorem index_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (index : le.get ___a64_stw_tag_index__2 = some (.Vlong (16#64))) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oshr (.Ecast (.Etempvar ___a64_stw_tag_index__2 CC.tulong) CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 3) CC.tint) CC.tulong) = some (.Vlong (2#64)) := by
  simp only [CC.doEvalExpr,index]
  rfl
private theorem shift_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (index : le.get ___ti__10 = some (.Vlong (2#64))) :
    CC.doEvalExpr ge e le memory (.Ecast
      (.Ebinop .Omul (.Ebinop .Oand (.Etempvar ___ti__10 CC.tulong)
        (.Econst_int (CC.Integers.Int.repr 7) CC.tuint) CC.tulong)
        (.Econst_int (CC.Integers.Int.repr 8) CC.tuint) CC.tulong) CC.tuint) = some (.Vint (16#32)) := by
  simp only [CC.doEvalExpr,index]
  rfl

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  CC.PTree.set ___ts__6 (CC.Val.Vint (16#32)) (CC.PTree.set ___ti__10 (CC.Val.Vlong (2#64)) le)

/-- The original index16 computes tag-word index2 and byte shift16 in seven
internal steps, preserving the whole heap and the exact loop continuation. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (index : le.get ___a64_stw_tag_index__2 = some (.Vlong (16#64))) (k : CC.Cont) :
    InternalRun ge 7 (.State procedure stage k e le memory)
      (.State procedure after (continuation k) e (resultEnv le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp only [source,body_source,steps,InternalPath,InternalState,CC.doStep,index_value,shift_value,
      index,CC.PTree.gss,resultEnv,continuation,eq_self,true_and,and_true,CC.E0,CC.Eapp,List.nil_append] <;> trivial

theorem temp_frame (le : CC.TempEnv) (id : CC.Ident)
    (index : id ≠ ___ti__10) (shift : id ≠ ___ts__6) :
    (resultEnv le).get id = le.get id := by
  unfold resultEnv
  rw [CC.PTree.gso ___ts__6 id _ _ (Ne.symm shift),CC.PTree.gso ___ti__10 id _ _ (Ne.symm index)]

theorem values (le : CC.TempEnv) :
    (resultEnv le).get ___ti__10 = some (.Vlong (2#64)) ∧
    (resultEnv le).get ___ts__6 = some (.Vint (16#32)) := by
  constructor
  · unfold resultEnv
    rw [CC.PTree.gso ___ts__6 ___ti__10 _ _ (by decide +kernel),CC.PTree.gss]
  · exact CC.PTree.gss _ _ _

/-- The actual scalar skip and original tag-loop header compose on the same
heap, retaining the complete tagged branch and all real tag-store source. -/
theorem from_scalar (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (tag : le.get ___a64_mwg_tag = some (.Vint (0#32)))
    (index : le.get ___a64_stw_tag_index__2 = some (.Vlong (16#64))) (k : CC.Cont) :
    InternalRun ge 24
      (.State procedure Arm64CiliumCallerMOVSTPWriterScalar20.stage k e le memory)
      (.State procedure after (continuation k) e
        (resultEnv (Arm64CiliumCallerMOVSTPWriterScalar20.resultEnv le)) memory) := by
  have reached := (Arm64CiliumCallerMOVSTPWriterScalar20.temp_frame le ___a64_stw_tag_index__2
    (by decide +kernel) (by decide +kernel) (by decide +kernel)).trans index
  exact (Arm64CiliumCallerMOVSTPWriterScalar20.execute e le memory tag k).trans
    (execute e _ memory reached k)

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterTagIndex20
