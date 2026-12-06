import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriteTag19
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVAllocation

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterPrefix19
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerDefaults (Locals)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

private structure Parts where
  body : CC.Stmt
  tagBody : CC.Stmt
  otherTag : CC.Stmt
  after : CC.Stmt

private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual original memory writer prefix changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPWriteTag19.after)) none
    let loop ← peel original ``CC.Stmt.Sloop 2
    let offset ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let tags ← peel offset[1]! ``CC.Stmt.Ssequence 2
    let tagLoop ← peel tags[0]! ``CC.Stmt.Sloop 2
    let reg ← peel tagLoop[0]! ``CC.Stmt.Ssequence 2
    let tagTail ← peel reg[1]! ``CC.Stmt.Ssequence 2
    let tagChoice ← peel tagTail[0]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_memory_writer_prefix
      (← Lean.Meta.mkAppM ``Parts.mk
        #[loop[0]!,tagLoop[0]!,tagChoice[2]!,tags[1]!])

noncomputable def stage : CC.Stmt := Arm64CiliumCallerMOVSTPWriteTag19.after
noncomputable def body : CC.Stmt := parts.body
noncomputable def writer : CC.Stmt := .Sloop body .Sbreak
noncomputable def tagBody : CC.Stmt := parts.tagBody
noncomputable def tagReader : CC.Stmt := .Sloop tagBody .Sbreak
noncomputable def after : CC.Stmt := parts.after
noncomputable def continuation (k : CC.Cont) : CC.Cont := .Kloop1 body .Sbreak k

theorem source : stage = writer := rfl
theorem body_source : body = .Ssequence
    (.Sset ___a64_mwr_off__2 (.Etempvar ___a64_mwg_off__1 CC.tlong))
    (.Ssequence tagReader after) := rfl
theorem tag_source : tagBody = .Ssequence
    (.Sset ___a64_l_reg__72 (.Ecast (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tulong))
    (.Ssequence
      (.Sifthenelse (.Ebinop .Oeq (.Etempvar ___a64_l_reg__72 CC.tulong)
          (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint)
        (.Sset _t'564 (.Ecast (.Econst_int (CC.Integers.Int.repr 4) CC.tuint) CC.tuint)) parts.otherTag)
      (.Sset ___a64_mwr_tag__2 (.Ecast (.Etempvar _t'564 CC.tuint) CC.tuchar))) := rfl
private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory
      (.Ecast (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tulong) = some (.Vlong (32#64)) := rfl
private theorem reg_eq (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__72 = some (.Vlong (32#64))) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .Oeq (.Etempvar ___a64_l_reg__72 CC.tulong)
        (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint) = some (.Vint (1#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem four_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory
      (.Ecast (.Econst_int (CC.Integers.Int.repr 4) CC.tuint) CC.tuint) = some (.Vint (4#32)) := rfl
private theorem tag_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get _t'564 = some (.Vint (4#32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar _t'564 CC.tuint) CC.tuchar) = some (.Vint (4#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident) (ty : CC.Ty) :
    CC.doEvalExpr ge e le memory (.Etempvar id ty) = le.get id := rfl
private theorem binop_type (op : CC.Binop) (a b : CC.Expr) (ty : CC.Ty) :
    CC.typeof (.Ebinop op a b ty) = ty := rfl
private theorem temp_type (id : CC.Ident) (ty : CC.Ty) :
    CC.typeof (.Etempvar id ty) = ty := rfl
private theorem bool_true (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (1#32)) CC.tint memory = some true := rfl

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  CC.PTree.set ___a64_mwr_tag__2 (CC.Val.Vint (4#32))
    (CC.PTree.set _t'564 (CC.Val.Vint (4#32))
      (CC.PTree.set ___a64_l_reg__72 (CC.Val.Vlong (32#64))
        (CC.PTree.set ___a64_mwr_off__2 (CC.Val.Vlong (24#64)) le)))

/-- The exported writer copies the offset and reads the STACK tag before the ABI guard. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (zero : le.get ___a64_mwg_off__1 = some (.Vlong (24#64))) (k : CC.Cont) :
    InternalRun ge 17 (.State procedure stage k e le memory)
      (.State procedure after (continuation k) e (resultEnv le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp only [source,writer,body_source,tagReader,tag_source,
      steps,InternalPath,InternalState,CC.doStep,reg_value,reg_eq,four_value,
      tag_value,temp_value,zero,binop_type,temp_type,bool_true,
      CC.PTree.gss,resultEnv,continuation,ite_true,eq_self,true_and,and_true,
      CC.E0,CC.Eapp,List.nil_append] <;> trivial

theorem temp_frame (le : CC.TempEnv) (id : CC.Ident)
    (h0 : id ≠ ___a64_mwr_off__2) (h1 : id ≠ ___a64_l_reg__72)
    (h2 : id ≠ _t'564) (h3 : id ≠ ___a64_mwr_tag__2) :
    (resultEnv le).get id = le.get id := by
  unfold resultEnv
  rw [CC.PTree.gso ___a64_mwr_tag__2 id _ _ (Ne.symm h3),
    CC.PTree.gso _t'564 id _ _ (Ne.symm h2),
    CC.PTree.gso ___a64_l_reg__72 id _ _ (Ne.symm h1),
    CC.PTree.gso ___a64_mwr_off__2 id _ _ (Ne.symm h0)]

theorem values (le : CC.TempEnv) :
    (resultEnv le).get ___a64_mwr_off__2 = some (.Vlong (24#64)) ∧
    (resultEnv le).get ___a64_mwr_tag__2 = some (.Vint (4#32)) := by
  constructor
  · unfold resultEnv
    rw [CC.PTree.gso ___a64_mwr_tag__2 ___a64_mwr_off__2 _ _ (by decide +kernel),
      CC.PTree.gso _t'564 ___a64_mwr_off__2 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_l_reg__72 ___a64_mwr_off__2 _ _ (by decide +kernel)]
    exact CC.PTree.gss _ _ _
  · unfold resultEnv
    exact CC.PTree.gss _ _ _

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterPrefix19
