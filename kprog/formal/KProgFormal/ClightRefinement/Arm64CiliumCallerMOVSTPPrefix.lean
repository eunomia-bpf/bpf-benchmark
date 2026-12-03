import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVEntryFirstSTR

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPPrefix
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)

noncomputable def widthCall : CC.Stmt := .Scall (some _t'213)
  (.Evar _arm64_width_effective (.Tfunction [CC.tuchar] CC.tuchar CC.cc_default))
  [.Econst_int (8#32) CC.tuint]
noncomputable def setWidth : CC.Stmt :=
  .Sset ___a64_l_width__1 (.Ecast (.Etempvar _t'213 CC.tuchar) CC.tuchar)
noncomputable def next : CC.Stmt := s_trusted_arm64_arm64_sim_xdp_585
noncomputable def body : CC.Stmt := .Ssequence (.Ssequence widthCall setWidth) next
noncomputable def loop : CC.Stmt := .Sloop body .Sbreak
noncomputable def rest : CC.Stmt := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerWidthPrefix.rest)) none
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual STP successor changed"
    Lean.Elab.Tactic.closeMainGoal `actual_stp_rest node.getAppArgs[1]!

theorem source : Arm64CiliumCallerWidthPrefix.rest = .Ssequence (.Slabel _arm64_l_4 loop) rest := rfl
noncomputable def continuation (k : CC.Cont) : CC.Cont :=
  .Kloop1 body .Sbreak (.Kseq rest k)
private noncomputable def widthCont {m : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'213) procedure (allocation m).1 le
    (.Kseq setWidth (.Kseq next (continuation k)))
noncomputable def widthEnv (le : CC.TempEnv) : CC.TempEnv :=
  (le.set _t'213 (.Vint (8#32))).set ___a64_l_width__1 (.Vint (8#32))

private theorem call_ready_bound (e : CC.Env) (memory : CC.Mem) (le : CC.TempEnv) (k : CC.Cont)
    (unshadowed : e.get _arm64_width_effective = none) :
    InternalRun ge 6 (.State procedure Arm64CiliumCallerWidthPrefix.rest k e le memory)
      (.Callstate (.Internal f_arm64_width_effective) [.Vint (8#32)] (.Kcall (some _t'213) procedure e le (.Kseq setWidth (.Kseq next (continuation k)))) memory) := by
  obtain ⟨block,symbol,function⟩ := Arm64CiliumCallerMOVWidthPrefix.callee_lookup
  apply internalRun_of_steps
  all_goals
    simp [source,loop,body,widthCall,steps,InternalPath,InternalState,CC.doStep,
      CC.doEvalExpr,CC.doEvalExprlist,CC.typeof,CC.Cop.classifyFun,CC.lvalOfVar,
      unshadowed,symbol,function,CC.doDerefLoc,CC.accessMode,
      CC.Genv.findFunct,continuation,CC.typeOfFundef,CC.typeOfFunction,CC.typeOfParams,
      CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,f_arm64_width_effective,
      CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero,
      CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,CC.tuchar,CC.tuint,CC.E0,CC.Eapp]

private theorem call_ready {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 6 (.State procedure Arm64CiliumCallerWidthPrefix.rest k (allocation m).1 le memory)
      (.Callstate (.Internal f_arm64_width_effective) [.Vint (8#32)] (widthCont (m := m) le k) memory) :=
  call_ready_bound (allocation m).1 memory le k (Arm64CiliumCallerMOVWidthPrefix.unshadowed m)

private theorem width_leave_bound (e : CC.Env) (memory : CC.Mem) (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 4
      (.Returnstate (.Vint (8#32)) (.Kcall (some _t'213) procedure e le (.Kseq setWidth (.Kseq next (continuation k)))) memory)
      (.State procedure next (continuation k) e (widthEnv le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp [steps,InternalPath,InternalState,CC.doStep,CC.callCont,
      CC.setOpttemp,setWidth,widthEnv,CC.doEvalExpr,CC.typeof,CC.PTree.gss,
      CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,
      CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,CC.tuchar,CC.tuint,CC.E0,CC.Eapp]

private theorem width_leave {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 4
      (.Returnstate (.Vint (8#32)) (widthCont (m := m) le k) memory)
      (.State procedure next (continuation k) (allocation m).1 (widthEnv le) memory) :=
  width_leave_bound (allocation m).1 memory le k

/-- Execute the original label4 call and actual helper in the CURRENT world. -/
theorem width {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 16 (.State procedure Arm64CiliumCallerWidthPrefix.rest k (allocation m).1 le memory)
      (.State procedure next (continuation k) (allocation m).1 (widthEnv le) memory) := by
  have run := (call_ready (m := m) (memory := memory) le k).trans
    ((Arm64CiliumCallerWidthPrefix.helper_in ge memory (widthCont (m := m) le k)).trans
      (width_leave (m := m) (memory := memory) le k))
  simpa only [CC.callCont] using run

private structure Parts where
  index : CC.Stmt
  setup : CC.Stmt
  guards : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual STP dispatch changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(next)) none
    let outer ← peel original ``CC.Stmt.Sloop 2
    let body ← peel outer[0]! ``CC.Stmt.Ssequence 2
    let setup ← peel body[1]! ``CC.Stmt.Ssequence 2
    let load ← peel setup[1]! ``CC.Stmt.Ssequence 2
    let slots ← peel load[1]! ``CC.Stmt.Ssequence 2
    let high ← peel slots[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_stp_dispatch
      (← Lean.Meta.mkAppM ``Parts.mk #[body[0]!,body[1]!,high[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_stp_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def index : CC.Stmt := by run_tac cache (← `(parts.index))
private noncomputable def setup : CC.Stmt := by run_tac cache (← `(parts.setup))
noncomputable def guards : CC.Stmt := by run_tac cache (← `(parts.guards))
private theorem dispatch_source : next = .Sloop (.Ssequence index setup) .Sbreak := rfl
private noncomputable def dispatchBody : CC.Stmt := .Ssequence index setup
noncomputable def guardCont (k : CC.Cont) : CC.Cont :=
  .Kloop1 dispatchBody .Sbreak (continuation k)
noncomputable def dispatchEnv (le : CC.TempEnv) : CC.TempEnv :=
  let a := le.set ___kprog_a64_pair_idx (CC.Val.Vint (1#32))
  let b := a.set ___a64_pm_index (CC.Val.Vint (1#32))
  let c := b.set _t'214 (CC.Val.Vint (1#32))
  let d := c.set ___a64_pm_access (CC.Val.Vint (1#32))
  let e := d.set ___a64_pm_load (CC.Val.Vint (0#32))
  let f := e.set ___a64_pm_slots (CC.Val.Vint (2#32))
  f.set ___a64_pm_hi (CC.Val.Vint (8#32))

private theorem index_source : index = .Sloop
    (.Ssequence (.Sifthenelse
      (.Ebinop .Oeq (.Econst_int (34#32) CC.tuint) (.Econst_int (33#32) CC.tuint) CC.tint)
      (.Sset ___kprog_a64_pair_idx (.Econst_int (0#32) CC.tuint))
      (.Sset ___kprog_a64_pair_idx (.Econst_int (1#32) CC.tuint)))
      (.Sset ___a64_pm_index (.Etempvar ___kprog_a64_pair_idx CC.tuint))) .Sbreak := rfl
private theorem setup_source : setup = .Ssequence
    (.Ssequence (.Sifthenelse
      (.Ebinop .Oeq (.Etempvar ___a64_pm_index CC.tuint) (.Econst_int (0#32) CC.tuint) CC.tint)
      (.Sset _t'214 (.Ecast (.Econst_int (0#32) CC.tuint) CC.tuint))
      (.Sset _t'214 (.Ecast (.Econst_int (1#32) CC.tuint) CC.tuint)))
      (.Sset ___a64_pm_access (.Etempvar _t'214 CC.tuint)))
    (.Ssequence (.Sset ___a64_pm_load
      (.Ebinop .Oeq (.Etempvar ___a64_pm_access CC.tuint) (.Econst_int (0#32) CC.tuint) CC.tint))
      (.Ssequence (.Sset ___a64_pm_slots (.Econst_int (2#32) CC.tuint))
        (.Ssequence (.Sset ___a64_pm_hi (.Etempvar ___a64_l_width__1 CC.tuchar)) guards))) := rfl
private theorem temp_type (id : CC.Ident) (ty : CC.Ty) : CC.typeof (.Etempvar id ty) = ty := rfl
private theorem literal_type (n : BitVec 32) (ty : CC.Ty) : CC.typeof (.Econst_int n ty) = ty := rfl
private theorem cast_type (e : CC.Expr) (ty : CC.Ty) : CC.typeof (.Ecast e ty) = ty := rfl
private theorem compare_type (op : CC.Binop) (x y : CC.Expr) :
    CC.typeof (.Ebinop op x y CC.tint) = CC.tint := rfl
private theorem temp_eval (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (id : CC.Ident) (ty : CC.Ty) : CC.doEvalExpr ge e le memory (.Etempvar id ty) = le.get id := rfl
private theorem literal_eval (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (n : BitVec 32) (ty : CC.Ty) : CC.doEvalExpr ge e le memory (.Econst_int n ty) = some (.Vint n) := rfl
private theorem index_compare (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory
      (.Ebinop .Oeq (.Econst_int (34#32) CC.tuint) (.Econst_int (33#32) CC.tuint) CC.tint) =
      some (.Vint (0#32)) := rfl
private theorem temp_compare (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (.Vint (1#32))) : CC.doEvalExpr ge e le memory
      (.Ebinop .Oeq (.Etempvar id CC.tuint) (.Econst_int (0#32) CC.tuint) CC.tint) =
      some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem cast_one (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (1#32) CC.tuint) CC.tuint) = some (.Vint (1#32)) := rfl
private theorem bool_zero (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (0#32)) CC.tint memory = some false := rfl

/-- Original pair-index/access/load/slots/width setup; no callback or memory write. -/
theorem dispatch (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (width : le.get ___a64_l_width__1 = some (.Vint (8#32))) :
    InternalRun ge 27 (.State procedure next (continuation k) e le memory)
      (.State procedure guards (guardCont k) e (dispatchEnv le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp +decide only [dispatch_source,index_source,setup_source,dispatchBody,guardCont,dispatchEnv,
      steps,InternalPath,InternalState,CC.doStep,temp_eval,literal_eval,index_compare,temp_compare,
      cast_one,temp_type,literal_type,cast_type,compare_type,bool_zero,CC.PTree.gss,CC.PTree.gso,width,
      ite_true,ite_false,Bool.false_eq_true,true_and,and_true,CC.E0,CC.Eapp,List.nil_append]


/-- The SAME reached firstSTR heap passes through the actual next43 internal steps. -/
theorem execute {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 43 (.State procedure Arm64CiliumCallerWidthPrefix.rest k (allocation m).1 le memory)
      (.State procedure guards (guardCont k) (allocation m).1 (dispatchEnv (widthEnv le)) memory) :=
  (width le k).trans (dispatch (allocation m).1 (widthEnv le) memory k (CC.PTree.gss _ _ _))

/-- Dispatch derives the concrete store mode and two64-bit slots. -/
theorem values (le : CC.TempEnv) :
    (dispatchEnv le).get ___a64_pm_index = some (.Vint (1#32)) ∧
    (dispatchEnv le).get ___a64_pm_access = some (.Vint (1#32)) ∧
    (dispatchEnv le).get ___a64_pm_load = some (.Vint (0#32)) ∧
    (dispatchEnv le).get ___a64_pm_slots = some (.Vint (2#32)) ∧
    (dispatchEnv le).get ___a64_pm_hi = some (.Vint (8#32)) := by
  simp +decide [dispatchEnv,CC.PTree.gss,CC.PTree.gso]

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPPrefix
