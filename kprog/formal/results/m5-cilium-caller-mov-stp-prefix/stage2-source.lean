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
noncomputable def next : CC.Stmt := s_trusted_arm64_arm64_sim_xdp_583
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

private theorem call_ready {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 6 (.State procedure Arm64CiliumCallerWidthPrefix.rest k (allocation m).1 le memory)
      (.Callstate (.Internal f_arm64_width_effective) [.Vint (8#32)] (widthCont (m := m) le k) memory) := by
  obtain ⟨block,symbol,function⟩ := Arm64CiliumCallerMOVWidthPrefix.callee_lookup
  apply internalRun_of_steps
  all_goals
    simp [source,loop,body,widthCall,steps,InternalPath,InternalState,CC.doStep,
      CC.doEvalExpr,CC.doEvalExprlist,CC.typeof,CC.Cop.classifyFun,CC.lvalOfVar,
      Arm64CiliumCallerMOVWidthPrefix.unshadowed m,symbol,function,CC.doDerefLoc,CC.accessMode,
      CC.Genv.findFunct,widthCont,continuation,CC.typeOfFundef,CC.typeOfFunction,CC.typeOfParams,
      CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,f_arm64_width_effective,
      CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero,
      CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,CC.tuchar,CC.tuint,CC.E0,CC.Eapp]

private theorem width_leave {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 4
      (.Returnstate (.Vint (8#32)) (widthCont (m := m) le k) memory)
      (.State procedure next (continuation k) (allocation m).1 (widthEnv le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp [steps,InternalPath,InternalState,CC.doStep,widthCont,CC.callCont,
      CC.setOpttemp,setWidth,widthEnv,CC.doEvalExpr,CC.typeof,CC.PTree.gss,
      CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,
      CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,CC.tuchar,CC.tuint,CC.E0,CC.Eapp]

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
  ((((((le.set ___kprog_a64_pair_idx (CC.Val.Vint (1#32))).set ___a64_pm_index (CC.Val.Vint (1#32)))
    .set _t'214 (.Vint (1#32))).set ___a64_pm_access (.Vint (1#32)))
    .set ___a64_pm_load (.Vint (0#32))).set ___a64_pm_slots (.Vint (2#32)))
    .set ___a64_pm_hi (.Vint (8#32))

/-- Original pair-index/access/load/slots/width setup; no callback or memory write. -/
theorem dispatch (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (width : le.get ___a64_l_width__1 = some (.Vint (8#32))) :
    InternalRun ge 27 (.State procedure next (continuation k) e le memory)
      (.State procedure guards (guardCont k) e (dispatchEnv le) memory) := by
  apply internalRun_of_steps
  all_goals
    simp +decide [dispatch_source,index,setup,dispatchBody,guardCont,dispatchEnv,steps,InternalPath,
      InternalState,CC.doStep,CC.doEvalExpr,CC.typeof,CC.typeconv,CC.removeAttributes,CC.tattr,CC.PTree.gss,CC.PTree.gso,
      CC.Cop.semBinaryOperation,CC.Cop.semCmp,CC.Cop.classifyCmp,CC.Cop.semBinarith,
      CC.Cop.classifyBinarith,CC.Cop.binarithType,CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,
      CC.Cop.boolVal,CC.Cop.classifyBool,CC.Val.ofBool,CC.Integers.Int.cmpu,CC.Integers.MI.cmpu,
      CC.Integers.Int.eq,CC.Integers.MI.eq,CC.Integers.Int.zero,CC.Integers.MI.zero,
      CC.Integers.Int.one,CC.Integers.MI.one,CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,
      CC.Integers.Int.repr,CC.Integers.MI.repr,CC.tuchar,CC.tuint,CC.tint,CC.E0,CC.Eapp,width]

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
  simp [dispatchEnv,CC.PTree.gss,CC.PTree.gso]

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPPrefix
