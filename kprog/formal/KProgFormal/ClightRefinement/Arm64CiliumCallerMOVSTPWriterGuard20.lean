import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterPrefix20

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterGuard20
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  guard : CC.Stmt
  branch : CC.Stmt
  xdp : CC.Stmt
  sp : CC.Stmt
  pointer : CC.Stmt
  otherReg : CC.Stmt
  bsrc : CC.Stmt
  loss : CC.Stmt

private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual original memory writer guard changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPWriterPrefix20.after)) none
    let choose ← peel original ``CC.Stmt.Sifthenelse 3
    let outer ← peel choose[2]! ``CC.Stmt.Ssequence 2
    let test ← peel outer[0]! ``CC.Stmt.Sifthenelse 3
    let reg ← peel test[1]! ``CC.Stmt.Sifthenelse 3
    let branch ← peel outer[1]! ``CC.Stmt.Sifthenelse 3
    let sp ← peel branch[1]! ``CC.Stmt.Ssequence 2
    let base ← peel sp[1]! ``CC.Stmt.Ssequence 2
    let tail ← peel base[1]! ``CC.Stmt.Ssequence 2
    let bsrc ← peel tail[0]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_memory_writer_guard
      (← Lean.Meta.mkAppM ``Parts.mk
        #[outer[0]!,outer[1]!,choose[1]!,branch[1]!,branch[2]!,reg[2]!,bsrc[1]!,tail[1]!])

noncomputable def stage : CC.Stmt := Arm64CiliumCallerMOVSTPWriterPrefix20.after
noncomputable def guard : CC.Stmt := parts.guard
noncomputable def branch : CC.Stmt := parts.branch
noncomputable def after : CC.Stmt := parts.sp

theorem source : stage = .Sifthenelse (.Etempvar _t'548 CC.tint) parts.xdp
    (.Ssequence guard branch) := rfl
theorem guard_source : guard = .Sifthenelse
    (.Ebinop .One (.Econst_int (32#32) CC.tuint)
      (.Eunop .Oneg (.Econst_int (1#32) CC.tint) CC.tint) CC.tint)
    (.Sifthenelse
      (.Ebinop .Oeq (.Econst_int (32#32) CC.tuint) (.Econst_int (32#32) CC.tuint) CC.tint)
      (.Sset _t'547 (.Ecast (.Econst_int (1#32) CC.tint) CC.tbool)) parts.otherReg)
    (.Sset _t'547 (.Econst_int (0#32) CC.tint)) := rfl
theorem branch_source : branch = .Sifthenelse (.Etempvar _t'547 CC.tint)
    after parts.pointer := rfl

theorem sp_source : after = .Ssequence
    (.Ssequence
      (.Sifthenelse (.Ebinop .Oeq (.Econst_int (32#32) CC.tuint) (.Econst_int (32#32) CC.tuint) CC.tint)
        (.Sset _t'503 (.Ecast (.Econst_int (0#32) CC.tuint) CC.tuint))
        (.Sset _t'503 (.Ecast (.Econst_int (1#32) CC.tuint) CC.tuint)))
      (.Sset ___a64_mwr_bsrc__1 (.Ecast (.Ecast (.Etempvar _t'503 CC.tuint) CC.tuchar) CC.tuchar)))
    (.Ssequence (.Sset ___a64_mwr_base__1 (.Evar ___a64_sp CC.tlong))
      (.Ssequence (.Sifthenelse (.Ebinop .One (.Etempvar ___a64_mwr_bsrc__1 CC.tuchar)
        (.Econst_int (0#32) CC.tuint) CC.tint) parts.bsrc .Sskip) parts.loss)) := rfl

private theorem reg_present (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .One (.Econst_int (32#32) CC.tuint)
        (.Eunop .Oneg (.Econst_int (1#32) CC.tint) CC.tint) CC.tint) = some (.Vint (1#32)) := rfl
private theorem reg_sp (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .Oeq (.Econst_int (32#32) CC.tuint) (.Econst_int (32#32) CC.tuint) CC.tint) =
      some (.Vint (1#32)) := rfl
private theorem flag_true (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (1#32) CC.tint) CC.tbool) =
      some (.Vint (1#32)) := rfl
private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident) (ty : CC.Ty) :
    CC.doEvalExpr ge e le memory (.Etempvar id ty) = le.get id := rfl
private theorem binop_type (op : CC.Binop) (a b : CC.Expr) (ty : CC.Ty) :
    CC.typeof (.Ebinop op a b ty) = ty := rfl
private theorem temp_type (id : CC.Ident) (ty : CC.Ty) :
    CC.typeof (.Etempvar id ty) = ty := rfl
private theorem bool_true (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (1#32)) CC.tint memory = some true := rfl
private theorem bool_false (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (0#32)) CC.tint memory = some false := rfl

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  CC.PTree.set _t'547 (CC.Val.Vint (1#32)) le

/-- Seven original steps select the SP branch after the prefix's ABI test.
The complete heap and both unselected branches remain. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (flag : le.get _t'548 = some (.Vint (0#32))) (k : CC.Cont) :
    InternalRun ge 7 (.State procedure stage k e le memory)
      (.State procedure after k e (resultEnv le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp only [source,guard_source,branch_source,steps,InternalPath,InternalState,CC.doStep,
      reg_present,reg_sp,flag_true,temp_value,flag,CC.PTree.gss,binop_type,temp_type,
      bool_true,bool_false,resultEnv,ite_true,ite_false,Bool.false_eq_true,
      eq_self,true_and,and_true,CC.E0,CC.Eapp,List.nil_append] <;> trivial

theorem temp_frame (le : CC.TempEnv) (id : CC.Ident) (h : id ≠ _t'547) :
    (resultEnv le).get id = le.get id := by
  unfold resultEnv
  exact CC.PTree.gso _t'547 id _ _ (Ne.symm h)

theorem values (le : CC.TempEnv) :
    (resultEnv le).get _t'547 = some (.Vint (1#32)) := by
  unfold resultEnv
  exact CC.PTree.gss _ _ _

private theorem prefix_stage : stage = Arm64CiliumCallerMOVSTPWriterPrefix20.after := rfl

/-- Actual current writer prefix and ABI guard compose on the same complete reached heap. -/
theorem from_prefix (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (block : CC.Block)
    (binding : e.get ___a64_sim_abi_kind = some (block,CC.tuchar))
    (read : CC.Mem.load .Mint8unsigned memory block 0 = some (.Vint (1#32)))
    (offset : le.get ___a64_mwg_off = some (.Vlong (16#64))) (k : CC.Cont) :
    InternalRun ge 31 (.State procedure Arm64CiliumCallerMOVSTPWriterPrefix20.stage k e le memory)
      (.State procedure after (Arm64CiliumCallerMOVSTPWriterPrefix20.continuation k) e
        (resultEnv (Arm64CiliumCallerMOVSTPWriterPrefix20.resultEnv le)) memory) := by
  have prefixRun := Arm64CiliumCallerMOVSTPWriterPrefix20.execute e le memory block binding read offset k
  have reached := Arm64CiliumCallerMOVSTPWriterPrefix20.values le
  have guardRun := execute e (Arm64CiliumCallerMOVSTPWriterPrefix20.resultEnv le) memory
    reached.2.2.2 (Arm64CiliumCallerMOVSTPWriterPrefix20.continuation k)
  rw [prefix_stage] at guardRun
  exact prefixRun.trans guardRun

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterGuard20
