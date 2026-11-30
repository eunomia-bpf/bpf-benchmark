import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPGuards
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterSP

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPAlignment
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerSPPreindex (delta)

private structure Parts where
  alignment : CC.Stmt
  preindex : CC.Stmt
  after : CC.Stmt
  condition : CC.Expr
  update : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual STP alignment changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPGuards.after)) none
    let outer ← peel original ``CC.Stmt.Ssequence 2
    let loop ← peel outer[0]! ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let tail ← peel body[1]! ``CC.Stmt.Sloop 2
    let tailBody ← peel tail[0]! ``CC.Stmt.Ssequence 2
    let setup ← peel tailBody[0]! ``CC.Stmt.Ssequence 2
    let condition ← peel setup[0]! ``CC.Stmt.Sifthenelse 3
    let update ← peel tailBody[1]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_stp_alignment
      (← Lean.Meta.mkAppM ``Parts.mk #[body[0]!,body[1]!,outer[1]!,condition[0]!,update[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_stp_alignment_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def alignment : CC.Stmt := by run_tac cache (← `(parts.alignment))
private noncomputable def preindex : CC.Stmt := by run_tac cache (← `(parts.preindex))
noncomputable def after : CC.Stmt := by run_tac cache (← `(parts.after))
private noncomputable def condition : CC.Expr := by run_tac cache (← `(parts.condition))
private noncomputable def update : CC.Stmt := by run_tac cache (← `(parts.update))
private noncomputable def unsupported : CC.Stmt := .Sloop
  (.Scall none (.Evar _arm64_sim_unsupported_opcode (.Tfunction [] CC.tvoid CC.cc_default)) []) .Sbreak
private noncomputable def mask : CC.Expr := .Ecast
  (.Ebinop .Oand (.Ecast (.Etempvar _t'13835 CC.tlong) CC.tulong)
    (.Econst_int (15#32) CC.tuint) CC.tulong) CC.tbool

theorem source : Arm64CiliumCallerMOVSTPGuards.after =
    .Ssequence (.Sloop (.Ssequence alignment preindex) .Sbreak) after := rfl
private theorem alignment_source : alignment = .Sloop
    (.Ssequence (.Sifthenelse
      (.Ebinop .Oeq (.Econst_int (32#32) CC.tuint) (.Econst_int (32#32) CC.tuint) CC.tint)
      (.Ssequence (.Sset _t'13835 (.Evar ___a64_sp CC.tlong)) (.Sset _t'244 mask))
      (.Sset _t'244 (.Econst_int (0#32) CC.tint)))
      (.Sifthenelse (.Etempvar _t'244 CC.tint) unsupported .Sskip)) .Sbreak := rfl
private theorem preindex_source : preindex = .Sloop
    (.Ssequence (.Ssequence (.Sifthenelse condition
      (.Sset _t'245 (.Ecast (.Econst_long (16#64) CC.tulong) CC.tulong))
      (.Sset _t'245 (.Ecast (.Econst_int (0#32) CC.tint) CC.tulong)))
      (.Sset ___a64_l_pp__2 (.Ecast (.Etempvar _t'245 CC.tulong) CC.tlong)))
      (.Sifthenelse (.Ebinop .One (.Etempvar ___a64_l_pp__2 CC.tlong)
        (.Econst_int (0#32) CC.tint) CC.tint) update .Sskip)) .Sbreak := rfl
private theorem compare_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .Oeq (.Econst_int (32#32) CC.tuint) (.Econst_int (32#32) CC.tuint) CC.tint) =
      some (.Vint (1#32)) := rfl
private theorem condition_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory condition = some (.Vint (0#32)) := rfl
private theorem condition_type : CC.typeof condition = CC.tuint := rfl
private theorem temp_eval (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (id : CC.Ident) (ty : CC.Ty) : CC.doEvalExpr ge e le memory (.Etempvar id ty) = le.get id := rfl
private theorem temp_type (id : CC.Ident) (ty : CC.Ty) : CC.typeof (.Etempvar id ty) = ty := rfl
private theorem mask_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get _t'13835 = some (.Vlong delta)) :
    CC.doEvalExpr ge e le memory mask = some (.Vint (0#32)) := by
  simp only [mask,CC.doEvalExpr,read]
  rfl
private theorem mask_type : CC.typeof mask = CC.tbool := rfl
private theorem compare_type (op : CC.Binop) (a b : CC.Expr) :
    CC.typeof (.Ebinop op a b CC.tint) = CC.tint := rfl
private theorem sp_type : CC.typeof (.Evar ___a64_sp CC.tlong) = CC.tlong := rfl
private theorem zero_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (0#32) CC.tint) CC.tulong) =
      some (.Vlong (0#64)) := rfl
private theorem cast_type (x : CC.Expr) (ty : CC.Ty) : CC.typeof (.Ecast x ty) = ty := rfl
private theorem pp_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get _t'245 = some (.Vlong (0#64))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar _t'245 CC.tulong) CC.tlong) = some (.Vlong (0#64)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem nonzero_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_pp__2 = some (.Vlong (0#64))) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .One (.Etempvar ___a64_l_pp__2 CC.tlong) (.Econst_int (0#32) CC.tint) CC.tint) =
      some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem bool_one (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (1#32)) CC.tint memory = some true := rfl
private theorem bool_zero (ty : CC.Ty) (memory : CC.Mem)
    (kind : ty = CC.tint ∨ ty = CC.tuint ∨ ty = CC.tbool) :
    CC.Cop.boolVal (.Vint (0#32)) ty memory = some false := by
  rcases kind with rfl | rfl | rfl <;> rfl

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  let a := le.set _t'13835 (CC.Val.Vlong delta)
  let b := a.set _t'244 (CC.Val.Vint (0#32))
  let c := b.set _t'245 (CC.Val.Vlong (0#64))
  c.set ___a64_l_pp__2 (CC.Val.Vlong (0#64))

/-- Actual reached SP=-32 supplies the original alignment read. The encoded
preindex flag is zero, so the preserved pointer-writer alternative is skipped. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (block : CC.Block)
    (binding : e.get ___a64_sp = some (block,CC.tlong))
    (read : CC.Mem.load .Mint64 memory block 0 = some (.Vlong delta)) (k : CC.Cont) :
    InternalRun ge 29 (.State procedure Arm64CiliumCallerMOVSTPGuards.after k e le memory)
      (.State procedure after k e (resultEnv le) memory) := by
  have currentSP (temps : CC.TempEnv) :
      CC.doEvalExpr ge e temps memory (.Evar ___a64_sp CC.tlong) = some (.Vlong delta) :=
    Arm64CiliumCallerMOVMemoryWriterSP.sp_value e temps memory block delta binding read
  apply internalRun_of_steps
  all_goals
    simp +decide only [source,alignment_source,preindex_source,resultEnv,steps,InternalPath,
      InternalState,CC.doStep,currentSP,sp_type,compare_value,compare_type,condition_value,
      condition_type,temp_eval,temp_type,mask_value,mask_type,zero_value,cast_type,pp_value,
      nonzero_value,bool_one,bool_zero,CC.PTree.gss,ite_true,ite_false,Bool.false_eq_true,
      true_and,and_true,CC.E0,CC.Eapp,List.nil_append]

/-- The exact original update sequence leaves all other dispatch/caller temps alone. -/
theorem temp_frame (le : CC.TempEnv) (id : CC.Ident)
    (a : _t'13835 ≠ id) (b : _t'244 ≠ id) (c : _t'245 ≠ id) (d : ___a64_l_pp__2 ≠ id) :
    (resultEnv le).get id = le.get id := by
  unfold resultEnv
  rw [CC.PTree.gso ___a64_l_pp__2 id _ _ d,CC.PTree.gso _t'245 id _ _ c,
    CC.PTree.gso _t'244 id _ _ b,CC.PTree.gso _t'13835 id _ _ a]

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPAlignment
