import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriteTag20
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVAllocation

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterPrefix20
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
  abiBody : CC.Stmt
  otherABI : CC.Stmt
  after : CC.Stmt

private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual original memory writer prefix changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPWriteTag20.after)) none
    let loop ← peel original ``CC.Stmt.Sloop 2
    let offset ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let tags ← peel offset[1]! ``CC.Stmt.Ssequence 2
    let tagLoop ← peel tags[0]! ``CC.Stmt.Sloop 2
    let reg ← peel tagLoop[0]! ``CC.Stmt.Ssequence 2
    let tagTail ← peel reg[1]! ``CC.Stmt.Ssequence 2
    let tagChoice ← peel tagTail[0]! ``CC.Stmt.Sifthenelse 3
    let afterTag ← peel tags[1]! ``CC.Stmt.Ssequence 2
    let abi ← peel afterTag[0]! ``CC.Stmt.Ssequence 2
    let abiChoice ← peel abi[1]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_memory_writer_prefix
      (← Lean.Meta.mkAppM ``Parts.mk
        #[loop[0]!,tagLoop[0]!,tagChoice[2]!,afterTag[0]!,abiChoice[2]!,afterTag[1]!])

noncomputable def stage : CC.Stmt := Arm64CiliumCallerMOVSTPWriteTag20.after
noncomputable def body : CC.Stmt := parts.body
noncomputable def writer : CC.Stmt := .Sloop body .Sbreak
noncomputable def tagBody : CC.Stmt := parts.tagBody
noncomputable def tagReader : CC.Stmt := .Sloop tagBody .Sbreak
noncomputable def abiBody : CC.Stmt := parts.abiBody
noncomputable def after : CC.Stmt := parts.after
noncomputable def continuation (k : CC.Cont) : CC.Cont := .Kloop1 body .Sbreak k

theorem source : stage = writer := rfl
theorem body_source : body = .Ssequence
    (.Sset ___a64_mwr_off__1 (.Etempvar ___a64_mwg_off CC.tlong))
    (.Ssequence tagReader (.Ssequence abiBody after)) := rfl
theorem tag_source : tagBody = .Ssequence
    (.Sset ___a64_l_reg__62 (.Ecast (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tulong))
    (.Ssequence
      (.Sifthenelse (.Ebinop .Oeq (.Etempvar ___a64_l_reg__62 CC.tulong)
          (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint)
        (.Sset _t'497 (.Ecast (.Econst_int (CC.Integers.Int.repr 4) CC.tuint) CC.tuint)) parts.otherTag)
      (.Sset ___a64_mwr_tag__1 (.Ecast (.Etempvar _t'497 CC.tuint) CC.tuchar))) := rfl
theorem abi_source : abiBody = .Ssequence
    (.Sset _t'14308 (.Evar ___a64_sim_abi_kind CC.tuchar))
    (.Sifthenelse
      (.Ebinop .Oeq (.Etempvar _t'14308 CC.tuchar)
        (.Econst_int (CC.Integers.Int.repr 1) CC.tuint) CC.tint)
      (.Sset _t'548 (.Ecast
        (.Ebinop .Oeq (.Etempvar ___a64_mwr_tag__1 CC.tuchar)
          (.Econst_int (CC.Integers.Int.repr 1) CC.tuint) CC.tint) CC.tbool))
      parts.otherABI) := rfl


private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory
      (.Ecast (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tulong) = some (.Vlong (32#64)) := rfl
private theorem reg_eq (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__62 = some (.Vlong (32#64))) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .Oeq (.Etempvar ___a64_l_reg__62 CC.tulong)
        (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint) = some (.Vint (1#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem abi_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (block : CC.Block)
    (binding : e.get ___a64_sim_abi_kind = some (block,CC.tuchar))
    (read : CC.Mem.load .Mint8unsigned memory block 0 = some (.Vint (1#32))) :
    CC.doEvalExpr ge e le memory (.Evar ___a64_sim_abi_kind CC.tuchar) = some (.Vint (1#32)) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true]
  change CC.Mem.load .Mint8unsigned memory block 0 = _
  exact read
private theorem abi_eq (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get _t'14308 = some (.Vint (1#32))) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .Oeq (.Etempvar _t'14308 CC.tuchar)
        (.Econst_int (CC.Integers.Int.repr 1) CC.tuint) CC.tint) = some (.Vint (1#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem tag_false (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_mwr_tag__1 = some (.Vint (4#32))) :
    CC.doEvalExpr ge e le memory
      (.Ecast (.Ebinop .Oeq (.Etempvar ___a64_mwr_tag__1 CC.tuchar)
        (.Econst_int (CC.Integers.Int.repr 1) CC.tuint) CC.tint) CC.tbool) = some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem four_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory
      (.Ecast (.Econst_int (CC.Integers.Int.repr 4) CC.tuint) CC.tuint) = some (.Vint (4#32)) := rfl
private theorem tag_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get _t'497 = some (.Vint (4#32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar _t'497 CC.tuint) CC.tuchar) = some (.Vint (4#32)) := by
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
  CC.PTree.set _t'548 (CC.Val.Vint (0#32))
    (CC.PTree.set _t'14308 (CC.Val.Vint (1#32))
      (CC.PTree.set ___a64_mwr_tag__1 (CC.Val.Vint (4#32))
        (CC.PTree.set _t'497 (CC.Val.Vint (4#32))
          (CC.PTree.set ___a64_l_reg__62 (CC.Val.Vlong (32#64))
            (CC.PTree.set ___a64_mwr_off__1 (CC.Val.Vlong (16#64)) le)))))

/-- The current writer copies offset16, reads the STACK tag and observes the ABI-kind local.
The run retains the whole heap and stops at the conditional following the ABI test. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (block : CC.Block)
    (binding : e.get ___a64_sim_abi_kind = some (block,CC.tuchar))
    (read : CC.Mem.load .Mint8unsigned memory block 0 = some (.Vint (1#32)))
    (offset : le.get ___a64_mwg_off = some (.Vlong (16#64))) (k : CC.Cont) :
    InternalRun ge 24 (.State procedure stage k e le memory)
      (.State procedure after (continuation k) e (resultEnv le) memory) := by
  have abiRead := fun temps => abi_value e temps memory block binding read
  have tagFrame : ∀ (v : CC.Val) (temps : CC.TempEnv),
      (CC.PTree.set _t'14308 v temps).get ___a64_mwr_tag__1 = temps.get ___a64_mwr_tag__1 := by
    intro v temps
    exact CC.PTree.gso _t'14308 ___a64_mwr_tag__1 _ _ (by decide +kernel)
  apply internalRun_of_steps
  all_goals
    simp only [source,writer,body_source,tagReader,tag_source,abi_source,
      steps,InternalPath,InternalState,CC.doStep,reg_value,reg_eq,four_value,
      tag_value,abiRead,abi_eq,tag_false,tagFrame,temp_value,offset,binop_type,temp_type,bool_true,
      CC.PTree.gss,resultEnv,continuation,ite_true,eq_self,true_and,and_true,
      CC.E0,CC.Eapp,List.nil_append] <;> trivial

theorem temp_frame (le : CC.TempEnv) (id : CC.Ident)
    (h0 : id ≠ ___a64_mwr_off__1)
    (h1 : id ≠ ___a64_l_reg__62)
    (h2 : id ≠ _t'497)
    (h3 : id ≠ ___a64_mwr_tag__1)
    (h4 : id ≠ _t'14308)
    (h5 : id ≠ _t'548) :
    (resultEnv le).get id = le.get id := by
  unfold resultEnv
  rw [CC.PTree.gso _t'548 id _ _ (Ne.symm h5),
    CC.PTree.gso _t'14308 id _ _ (Ne.symm h4),
    CC.PTree.gso ___a64_mwr_tag__1 id _ _ (Ne.symm h3),
    CC.PTree.gso _t'497 id _ _ (Ne.symm h2),
    CC.PTree.gso ___a64_l_reg__62 id _ _ (Ne.symm h1),
    CC.PTree.gso ___a64_mwr_off__1 id _ _ (Ne.symm h0)]

theorem values (le : CC.TempEnv) :
    (resultEnv le).get ___a64_mwr_off__1 = some (.Vlong (16#64)) ∧
    (resultEnv le).get ___a64_mwr_tag__1 = some (.Vint (4#32)) ∧
    (resultEnv le).get _t'14308 = some (.Vint (1#32)) ∧
    (resultEnv le).get _t'548 = some (.Vint (0#32)) := by
  refine ⟨?_,?_,?_,?_⟩
  · unfold resultEnv
    rw [CC.PTree.gso _t'548 ___a64_mwr_off__1 _ _ (by decide +kernel),
      CC.PTree.gso _t'14308 ___a64_mwr_off__1 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_mwr_tag__1 ___a64_mwr_off__1 _ _ (by decide +kernel),
      CC.PTree.gso _t'497 ___a64_mwr_off__1 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_l_reg__62 ___a64_mwr_off__1 _ _ (by decide +kernel)]
    exact CC.PTree.gss _ _ _
  · unfold resultEnv
    rw [CC.PTree.gso _t'548 ___a64_mwr_tag__1 _ _ (by decide +kernel),
      CC.PTree.gso _t'14308 ___a64_mwr_tag__1 _ _ (by decide +kernel)]
    exact CC.PTree.gss _ _ _
  · unfold resultEnv
    rw [CC.PTree.gso _t'548 _t'14308 _ _ (by decide +kernel)]
    exact CC.PTree.gss _ _ _
  · unfold resultEnv
    exact CC.PTree.gss _ _ _

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterPrefix20
