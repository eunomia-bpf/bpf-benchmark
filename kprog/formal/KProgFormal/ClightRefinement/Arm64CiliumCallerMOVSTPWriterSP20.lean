import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterGuard20

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterSP20
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)

noncomputable def stage : CC.Stmt := Arm64CiliumCallerMOVSTPWriterGuard20.after
noncomputable def after : CC.Stmt := by
  run_tac do
    let peel (term : Lean.Expr) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do
        throwError "actual original SP writer sequence changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(stage)) none
    let source ← peel original
    let base ← peel source[1]!
    let tail ← peel base[1]!
    Lean.Elab.Tactic.closeMainGoal `actual_sp_writer_loop tail[1]!

theorem source : stage = .Ssequence
    (.Ssequence
      (.Sifthenelse (.Ebinop .Oeq (.Econst_int (32#32) CC.tuint) (.Econst_int (32#32) CC.tuint) CC.tint)
        (.Sset _t'499 (.Ecast (.Econst_int (0#32) CC.tuint) CC.tuint))
        (.Sset _t'499 (.Ecast (.Econst_int (1#32) CC.tuint) CC.tuint)))
      (.Sset ___a64_mwr_bsrc__1 (.Ecast (.Ecast (.Etempvar _t'499 CC.tuint) CC.tuchar) CC.tuchar)))
    (.Ssequence (.Sset ___a64_mwr_base__1 (.Evar ___a64_sp CC.tlong))
      (.Ssequence (.Sifthenelse (.Ebinop .One (.Etempvar ___a64_mwr_bsrc__1 CC.tuchar)
        (.Econst_int (0#32) CC.tuint) CC.tint) (.Ssequence
          (.Sloop s_trusted_arm64_arm64_sim_xdp_434 s_trusted_arm64_arm64_sim_xdp_435)
          s_trusted_arm64_arm64_sim_xdp_436) .Sskip) after)) := rfl

theorem sp_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (block : CC.Block) (sp : BitVec 64)
    (binding : e.get ___a64_sp = some (block,CC.tlong))
    (read : CC.Mem.load .Mint64 memory block 0 = some (.Vlong sp)) :
    CC.doEvalExpr ge e le memory (.Evar ___a64_sp CC.tlong) = some (.Vlong sp) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true]
  change CC.Mem.load .Mint64 memory block 0 = _
  exact read

private theorem pointer_type : CC.typeof (.Ebinop .One (.Etempvar ___a64_mwr_bsrc__1 CC.tuchar)
    (.Econst_int (0#32) CC.tuint) CC.tint) = CC.tint := rfl
private theorem temp_type (id : CC.Ident) (ty : CC.Ty) : CC.typeof (.Etempvar id ty) = ty := rfl

private theorem constant_eq (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Econst_int (32#32) CC.tuint)
      (.Econst_int (32#32) CC.tuint) CC.tint) = some (.Vint (1#32)) := rfl
private theorem zero_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory
      (.Ecast (.Econst_int (0#32) CC.tuint) CC.tuint) = some (.Vint (0#32)) := rfl
private theorem source_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get _t'499 = some (.Vint (0#32))) :
    CC.doEvalExpr ge e le memory
      (.Ecast (.Ecast (.Etempvar _t'499 CC.tuint) CC.tuchar) CC.tuchar) = some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem pointer_false (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_mwr_bsrc__1 = some (.Vint (0#32))) :
    CC.doEvalExpr ge e le memory (.Ebinop .One (.Etempvar ___a64_mwr_bsrc__1 CC.tuchar)
      (.Econst_int (0#32) CC.tuint) CC.tint) = some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem binop_type (op : CC.Binop) (a b : CC.Expr) (ty : CC.Ty) :
    CC.typeof (.Ebinop op a b ty) = ty := rfl
private theorem bool_true (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (1#32)) CC.tint memory = some true := rfl
private theorem bool_false (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (0#32)) CC.tint memory = some false := rfl

noncomputable def resultEnv (le : CC.TempEnv) (sp : BitVec 64) : CC.TempEnv :=
  CC.PTree.set ___a64_mwr_base__1 (CC.Val.Vlong sp)
    (CC.PTree.set ___a64_mwr_bsrc__1 (CC.Val.Vint (0#32)) (CC.PTree.set _t'499 (CC.Val.Vint (0#32)) le))

/-- Thirteen actual steps select the original register32 source, read the real
post-provider SP, and skip the pointer alternative to the original address loop. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (block : CC.Block) (sp : BitVec 64)
    (binding : e.get ___a64_sp = some (block,CC.tlong))
    (read : CC.Mem.load .Mint64 memory block 0 = some (.Vlong sp)) (k : CC.Cont) :
    InternalRun ge 13 (.State procedure stage k e le memory)
      (.State procedure after k e (resultEnv le sp) memory) := by
  have evalSP (temps : CC.TempEnv) :
      CC.doEvalExpr ge e temps memory (.Evar ___a64_sp CC.tlong) = some (.Vlong sp) :=
    sp_value e temps memory block sp binding read
  have sourceFrame : ∀ v w, (CC.PTree.set ___a64_mwr_base__1 v (CC.PTree.set ___a64_mwr_bsrc__1 w
      (CC.PTree.set _t'499 (.Vint (0#32)) le))).get ___a64_mwr_bsrc__1 = some w := by
    intro v w
    rw [CC.PTree.gso ___a64_mwr_base__1 ___a64_mwr_bsrc__1 _ _ (by decide +kernel),CC.PTree.gss]
  apply internalRun_of_steps
  all_goals
    simp only [source,steps,InternalPath,InternalState,CC.doStep,
      constant_eq,zero_value,source_value,evalSP,pointer_false,sourceFrame,pointer_type,temp_type,
      CC.PTree.gss,binop_type,bool_true,bool_false,resultEnv,ite_true,ite_false,Bool.false_eq_true,
      eq_self,true_and,and_true,CC.E0,CC.Eapp,List.nil_append] <;> trivial

theorem temp_frame (le : CC.TempEnv) (sp : BitVec 64) (id : CC.Ident)
    (h0 : id ≠ _t'499) (h1 : id ≠ ___a64_mwr_bsrc__1) (h2 : id ≠ ___a64_mwr_base__1) :
    (resultEnv le sp).get id = le.get id := by
  unfold resultEnv
  rw [CC.PTree.gso ___a64_mwr_base__1 id _ _ (Ne.symm h2),
    CC.PTree.gso ___a64_mwr_bsrc__1 id _ _ (Ne.symm h1),CC.PTree.gso _t'499 id _ _ (Ne.symm h0)]

theorem values (le : CC.TempEnv) (sp : BitVec 64) :
    (resultEnv le sp).get _t'499 = some (.Vint (0#32)) ∧
    (resultEnv le sp).get ___a64_mwr_bsrc__1 = some (.Vint (0#32)) ∧
    (resultEnv le sp).get ___a64_mwr_base__1 = some (.Vlong sp) := by
  refine ⟨?_,?_,?_⟩
  · unfold resultEnv
    rw [CC.PTree.gso ___a64_mwr_base__1 _t'499 _ _ (by decide +kernel),
      CC.PTree.gso ___a64_mwr_bsrc__1 _t'499 _ _ (by decide +kernel)]
    exact CC.PTree.gss _ _ _
  · unfold resultEnv
    rw [CC.PTree.gso ___a64_mwr_base__1 ___a64_mwr_bsrc__1 _ _ (by decide +kernel)]
    exact CC.PTree.gss _ _ _
  · unfold resultEnv
    exact CC.PTree.gss _ _ _

/-- Current prefix/ABI selection and actual post-callback SP read use the same complete heap. -/
theorem from_prefix (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (abiBlock spBlock : CC.Block) (sp : BitVec 64)
    (abiBinding : e.get ___a64_sim_abi_kind = some (abiBlock,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned memory abiBlock 0 = some (.Vint (1#32)))
    (spBinding : e.get ___a64_sp = some (spBlock,CC.tlong))
    (spRead : CC.Mem.load .Mint64 memory spBlock 0 = some (.Vlong sp))
    (offset : le.get ___a64_mwg_off = some (.Vlong (16#64))) (k : CC.Cont) :
    InternalRun ge 44 (.State procedure Arm64CiliumCallerMOVSTPWriterPrefix20.stage k e le memory)
      (.State procedure after (Arm64CiliumCallerMOVSTPWriterPrefix20.continuation k) e
        (resultEnv (Arm64CiliumCallerMOVSTPWriterGuard20.resultEnv
          (Arm64CiliumCallerMOVSTPWriterPrefix20.resultEnv le)) sp) memory) := by
  have guardRun := Arm64CiliumCallerMOVSTPWriterGuard20.from_prefix e le memory abiBlock
    abiBinding abiRead offset k
  have spRun := execute e (Arm64CiliumCallerMOVSTPWriterGuard20.resultEnv
      (Arm64CiliumCallerMOVSTPWriterPrefix20.resultEnv le)) memory spBlock sp spBinding spRead
      (Arm64CiliumCallerMOVSTPWriterPrefix20.continuation k)
  exact guardRun.trans spRun

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterSP20
