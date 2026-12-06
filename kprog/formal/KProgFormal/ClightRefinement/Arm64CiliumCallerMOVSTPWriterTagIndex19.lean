import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterScalar19

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterTagIndex19
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  body : CC.Stmt
  action : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "original STP tag index expected {ctor}"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPWriterScalar19.after)) none
    let loop ← peel original ``CC.Stmt.Sloop 2
    let index ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let shift ← peel index[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_stp_tag_index
      (← Lean.Meta.mkAppM ``Parts.mk #[loop[0]!,shift[1]!])

noncomputable def stage : CC.Stmt := Arm64CiliumCallerMOVSTPWriterScalar19.after
noncomputable def body : CC.Stmt := parts.body
noncomputable def after : CC.Stmt := parts.action
noncomputable def continuation (k : CC.Cont) : CC.Cont := .Kloop1 body .Sbreak k

theorem source : stage = .Sloop body .Sbreak := rfl
theorem body_source : body = .Ssequence
    (.Sset ___ti__16 (.Ebinop .Oshr (.Ecast (.Etempvar ___a64_stw_tag_index__4 CC.tulong) CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 3) CC.tint) CC.tulong))
    (.Ssequence (.Sset ___ts__12 (.Ecast
      (.Ebinop .Omul (.Ebinop .Oand (.Etempvar ___ti__16 CC.tulong)
        (.Econst_int (CC.Integers.Int.repr 7) CC.tuint) CC.tulong)
        (.Econst_int (CC.Integers.Int.repr 8) CC.tuint) CC.tulong) CC.tuint)) after) := rfl
theorem after_source : after =
    (CC.Stmt.Sset Arm64CiliumCallerUnit.___tp__12
      (((CC.Expr.Ebinop CC.Binop.Oadd (CC.Expr.Evar Arm64CiliumCallerUnit.___a64_stack_tag (CC.tarray CC.tuchar 8))
                (CC.Expr.Ebinop CC.Binop.Oand
                  ((CC.Expr.Etempvar Arm64CiliumCallerUnit.___ti__16 CC.tulong).Ecast CC.tulong)
                  (CC.Expr.Eunop CC.Unop.Onotint (CC.Expr.Econst_long (CC.Integers.Int64.repr 7) CC.tulong) CC.tulong)
                  CC.tulong)
                (CC.tptr CC.tuchar)).Ecast
            (CC.tptr CC.tvoid)).Ecast
        (CC.tptr CC.tulong))).Ssequence
  (((CC.Stmt.Sbuiltin (some Arm64CiliumCallerUnit._t'580) (CC.ExtFun.EF_vload CC.Chunk.Mint64)
            [CC.tptr (CC.tvolatile CC.tulong)]
            [((CC.Expr.Etempvar Arm64CiliumCallerUnit.___tp__12 (CC.tptr (CC.tvolatile CC.tulong))).Ederef
                    (CC.tvolatile CC.tulong)).Eaddrof
                (CC.tptr (CC.tvolatile CC.tulong))]).Ssequence
        (CC.Stmt.Sset Arm64CiliumCallerUnit.___tv__12
          (CC.Expr.Etempvar Arm64CiliumCallerUnit._t'580 (CC.tvolatile CC.tulong)))).Ssequence
    (CC.Stmt.Sbuiltin none (CC.ExtFun.EF_vstore CC.Chunk.Mint64)
      [CC.tptr (CC.tvolatile CC.tulong), CC.tvolatile CC.tulong]
      [((CC.Expr.Etempvar Arm64CiliumCallerUnit.___tp__12 (CC.tptr (CC.tvolatile CC.tulong))).Ederef
              (CC.tvolatile CC.tulong)).Eaddrof
          (CC.tptr (CC.tvolatile CC.tulong)),
        CC.Expr.Ebinop CC.Binop.Oor
          (CC.Expr.Ebinop CC.Binop.Oand (CC.Expr.Etempvar Arm64CiliumCallerUnit.___tv__12 CC.tulong)
            (CC.Expr.Eunop CC.Unop.Onotint
              (CC.Expr.Ebinop CC.Binop.Oshl (CC.Expr.Econst_long (CC.Integers.Int64.repr 255) CC.tulong)
                (CC.Expr.Etempvar Arm64CiliumCallerUnit.___ts__12 CC.tuint) CC.tulong)
              CC.tulong)
            CC.tulong)
          (CC.Expr.Ebinop CC.Binop.Oshl
            (((CC.Expr.Etempvar Arm64CiliumCallerUnit.___a64_stw_tag__4 CC.tuchar).Ecast CC.tuchar).Ecast CC.tulong)
            (CC.Expr.Etempvar Arm64CiliumCallerUnit.___ts__12 CC.tuint) CC.tulong)
          CC.tulong])) := rfl

private theorem index_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (index : le.get ___a64_stw_tag_index__4 = some (.Vlong (24#64))) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oshr (.Ecast (.Etempvar ___a64_stw_tag_index__4 CC.tulong) CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 3) CC.tint) CC.tulong) = some (.Vlong (3#64)) := by
  simp only [CC.doEvalExpr,index]
  rfl
private theorem shift_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (index : le.get ___ti__16 = some (.Vlong (3#64))) :
    CC.doEvalExpr ge e le memory (.Ecast
      (.Ebinop .Omul (.Ebinop .Oand (.Etempvar ___ti__16 CC.tulong)
        (.Econst_int (CC.Integers.Int.repr 7) CC.tuint) CC.tulong)
        (.Econst_int (CC.Integers.Int.repr 8) CC.tuint) CC.tulong) CC.tuint) = some (.Vint (24#32)) := by
  simp only [CC.doEvalExpr,index]
  rfl

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  CC.PTree.set ___ts__12 (CC.Val.Vint (24#32)) (CC.PTree.set ___ti__16 (CC.Val.Vlong (3#64)) le)

/-- The original index34 computes tag-word index3 and byte shift24 in seven
internal steps, preserving the whole heap and the exact loop continuation. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (index : le.get ___a64_stw_tag_index__4 = some (.Vlong (24#64))) (k : CC.Cont) :
    InternalRun ge 7 (.State procedure stage k e le memory)
      (.State procedure after (continuation k) e (resultEnv le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp only [source,body_source,steps,InternalPath,InternalState,CC.doStep,index_value,shift_value,
      index,CC.PTree.gss,resultEnv,continuation,eq_self,true_and,and_true,CC.E0,CC.Eapp,List.nil_append] <;> trivial

theorem temp_frame (le : CC.TempEnv) (id : CC.Ident)
    (index : id ≠ ___ti__16) (shift : id ≠ ___ts__12) :
    (resultEnv le).get id = le.get id := by
  unfold resultEnv
  rw [CC.PTree.gso ___ts__12 id _ _ (Ne.symm shift),CC.PTree.gso ___ti__16 id _ _ (Ne.symm index)]

theorem values (le : CC.TempEnv) :
    (resultEnv le).get ___ti__16 = some (.Vlong (3#64)) ∧
    (resultEnv le).get ___ts__12 = some (.Vint (24#32)) := by
  constructor
  · unfold resultEnv
    rw [CC.PTree.gso ___ts__12 ___ti__16 _ _ (by decide +kernel),CC.PTree.gss]
  · exact CC.PTree.gss _ _ _

/-- The actual scalar skip and original tag-loop header compose on the same
heap, retaining the complete tagged branch and all real tag-store source. -/
theorem from_scalar (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (tag : le.get ___a64_mwg_tag__1 = some (.Vint (0#32)))
    (index : le.get ___a64_stw_tag_index__4 = some (.Vlong (24#64))) (k : CC.Cont) :
    InternalRun ge 24
      (.State procedure Arm64CiliumCallerMOVSTPWriterScalar19.stage k e le memory)
      (.State procedure after (continuation k) e
        (resultEnv (Arm64CiliumCallerMOVSTPWriterScalar19.resultEnv le)) memory) := by
  have reached := (Arm64CiliumCallerMOVSTPWriterScalar19.temp_frame le ___a64_stw_tag_index__4
    (by decide +kernel) (by decide +kernel) (by decide +kernel)).trans index
  exact (Arm64CiliumCallerMOVSTPWriterScalar19.execute e le memory tag k).trans
    (execute e _ memory reached k)

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterTagIndex19
