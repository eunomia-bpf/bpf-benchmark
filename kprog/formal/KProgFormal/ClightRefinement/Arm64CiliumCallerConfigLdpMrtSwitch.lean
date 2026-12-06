import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtHead
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteDataPointer

set_option Elab.async false
set_option maxRecDepth 4096

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtSwitch
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpComponent
open Arm64CiliumCallerConfigLdpMrtHead (switch setTag)

/-- Like `ldp_component` for closed statements whose steps also read facts:
the first list holds evaluation lemmas applied to the original expressions, the
second the facts about the environment, temporaries and memory. -/
def proveComponentWith (lemmas facts : Lean.Syntax.TSepArray `Lean.Parser.Tactic.simpLemma ",") : Lean.Elab.Tactic.TacticM Unit := do
  let originalGoal ← Lean.Elab.Tactic.getMainGoal
  let otherGoals := (← Lean.Elab.Tactic.getGoals).tail
  let target ← originalGoal.getType
  let countPred := target.getAppArgs[1]!
  let count ← Lean.Meta.mkFreshExprMVar (Lean.mkConst ``Nat) (kind := .natural)
  let inner ← Lean.Meta.whnf (Lean.mkApp countPred count)
  let reachedTy := inner.getAppArgs[0]!
  let reachedPred := inner.getAppArgs[1]!
  let reached ← Lean.Meta.mkFreshExprMVar reachedTy (kind := .natural)
  let pair ← Lean.Meta.whnf (Lean.mkApp reachedPred reached)
  let runGoal ← Lean.Meta.mkFreshExprSyntheticOpaqueMVar pair.getAppArgs[0]!
  let offGoal ← Lean.Meta.mkFreshExprSyntheticOpaqueMVar pair.getAppArgs[1]!
  Lean.Elab.Tactic.setGoals [runGoal.mvarId!]
  let executePrefix : Lean.Elab.Tactic.TacticM Nat := do
    for index in [:3000] do
      let goal ← Lean.Elab.Tactic.getMainGoal
      let runType ← Lean.Meta.withTransparency .reducible (Lean.Meta.whnf (← goal.getType))
      unless runType.isAppOfArity ``InternalRun 4 do throwError "component run goal changed"
      let state ← Lean.Meta.withTransparency .all (Lean.Meta.whnf runType.getAppArgs[2]!)
      unless state.isAppOfArity ``CC.State.State 6 do throwError "component reached non-source state"
      let endpoint ← Lean.Meta.withTransparency .all (Lean.Meta.whnf runType.getAppArgs[3]!)
      let sameStatement ← Lean.Meta.withNewMCtxDepth (Lean.Meta.isDefEq state.getAppArgs[1]! endpoint.getAppArgs[1]!)
      let sameContinuation ← Lean.Meta.withNewMCtxDepth (Lean.Meta.isDefEq state.getAppArgs[2]! endpoint.getAppArgs[2]!)
      if sameStatement && sameContinuation then
        Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))
        return index
      let statement ← Lean.Meta.withTransparency .all (Lean.Meta.whnf state.getAppArgs[1]!)
      let normalizedState := Lean.mkAppN state.getAppFn (state.getAppArgs.set! 1 statement)
      let normalizedType := Lean.mkAppN runType.getAppFn (runType.getAppArgs.set! 2 normalizedState)
      Lean.Elab.Tactic.liftMetaTactic fun current => do
        pure [← current.change normalizedType]
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic| simp only [CC.doStep]))
      if lemmas.getElems.size > 0 then
        Lean.Elab.Tactic.evalTactic (← `(tactic| try simp only [$lemmas,*]))
      Lean.Elab.Tactic.evalTactic (← `(tactic| first | rfl | (simp (disch := decide +kernel) only [CC.doEvalExpr,CC.PTree.gss,CC.PTree.gso,$facts,*] <;> rfl)))
    throwError "component did not reach its end"
  let _ ← executePrefix
  Lean.Elab.Tactic.setGoals [offGoal.mvarId!]
  Lean.Elab.Tactic.evalTactic (← `(tactic| simp (disch := decide +kernel) only [CC.PTree.gss,CC.PTree.gso] <;> first | exact And.intro rfl rfl | rfl | trivial))
  let both ← Lean.Meta.mkAppM ``And.intro #[runGoal,offGoal]
  let existsReached ← Lean.Meta.mkAppOptM ``Exists.intro #[some reachedTy,some reachedPred,some reached,some both]
  let proof ← Lean.Meta.mkAppOptM ``Exists.intro #[some (Lean.mkConst ``Nat),some countPred,some count,some existsReached]
  let proof ← Lean.instantiateMVars proof
  if proof.hasMVar then throwError "component proof contains unresolved inference variables"
  originalGoal.assign proof
  Lean.Elab.Tactic.setGoals otherGoals

syntax (name := ldpComponentWith) "ldp_component_with" "[" Lean.Parser.Tactic.simpLemma,* "]" "[" Lean.Parser.Tactic.simpLemma,* "]" : tactic
open Lean Elab Tactic in
elab_rules : tactic
  | `(tactic| ldp_component_with [$lemmas,*] [$facts,*]) => proveComponentWith lemmas facts

private noncomputable def cellComposite : CC.Composite := by
  run_tac do
    let term ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVReaders.layout.cell)) none
    let type ← Lean.Meta.inferType term
    let rhs := type.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "actual current reader cell layout absent"
    Lean.Elab.Tactic.closeMainGoal `actual_ldp_switch_cell rhs.getAppArgs[1]!
private theorem cell_lookup : ge.genv_cenv.get _arm64_sim_gpr = some cellComposite :=
  Arm64CiliumCallerMOVReaders.layout.cell
private theorem pointer_layout : CC.unionFieldOffset ge.genv_cenv _ptr cellComposite.co_members = .OK (0,.Full) := by decide +kernel

private theorem local_byte (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident) (block : CC.Block) (v : CC.Val)
    (binding : e.get id = some (block,CC.tuchar))
    (read : CC.Mem.load .Mint8unsigned memory block 0 = some v) :
    CC.doEvalExpr ge e le memory (.Evar id CC.tuchar) = some v := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true]
  exact read
private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 19) CC.tuint) CC.tulong) = some (CC.Val.Vlong 19) := rfl
private theorem cell_value (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_cells = some (table,CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (.Vptr cell 0))
    (le : CC.TempEnv) (reg : le.get ___a64_l_reg__164 = some (.Vlong 19)) :
    CC.doEvalExpr ge e le memory (.Ederef
  (.Ebinop .Oadd (.Evar ___a64_cells (CC.tarray (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (.Ecast (.Etempvar ___a64_l_reg__164 CC.tulong) CC.tuchar)
    (CC.tptr (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr))))
  (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr))) = some (CC.Val.Vptr cell 0) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,reg]
  change CC.Mem.load .Mint64 memory table 152 = _
  exact slot
private theorem ptr_value (e : CC.Env) (memory : CC.Mem) (cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (stored : CC.Mem.load .Mint64 memory cell 0 = some (.Vptr ctx ofs))
    (le : CC.TempEnv) (read : le.get _t'13781 = some (.Vptr cell 0)) :
    CC.doEvalExpr ge e le memory (.Efield (.Ederef (.Etempvar _t'13781 (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)))
      (.Tunion _arm64_sim_gpr CC.noattr)) _ptr (CC.tptr CC.tvoid)) = some (.Vptr ctx ofs) := by
  simp only [CC.doEvalExpr,read,CC.doDerefLoc,CC.accessMode,CC.typeof,CC.lvalOfField,cell_lookup,pointer_layout]
  change CC.Mem.load .Mint64 memory cell 0 = _
  exact stored
private theorem helper_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (hb ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (binding : e.get ___a64_sim_helper_ctx = some (hb,CC.tptr CC.tvoid))
    (read : CC.Mem.load .Mint64 memory hb 0 = some (.Vptr ctx ofs)) :
    CC.doEvalExpr ge e le memory (.Evar ___a64_sim_helper_ctx (CC.tptr CC.tvoid)) = some (.Vptr ctx ofs) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,CC.doDerefLoc,CC.accessMode,CC.Mem.loadv,CC.Mptr,CC.Archi.ptr64]
  exact read
private theorem cast_pointer (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (memory : CC.Mem) :
    CC.Cop.semCast (.Vptr ctx ofs) (CC.tptr CC.tvoid) (CC.tptr CC.tuchar) memory = some (.Vptr ctx ofs) := by
  simp [CC.Cop.semCast,CC.Cop.classifyCast,CC.tptr,CC.tvoid,CC.tuchar]
private theorem difference_same (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (memory : CC.Mem) :
    CC.Cop.semBinaryOperation ge.genv_cenv .Osub (.Vptr ctx ofs) (CC.tptr CC.tuchar) (.Vptr ctx ofs) (CC.tptr CC.tuchar) memory =
      some (.Vlong (0#64)) := by
  have oneByte : (1 : Int) ≤ CC.Integers.MI.modulus 64 / 2 - 1 := by decide +kernel
  have hsub : CC.Integers.Ptrofs.sub ofs ofs = (0 : CC.Integers.Ptrofs) := BitVec.sub_self ofs
  simp [CC.Cop.semBinaryOperation,CC.Cop.semSub,CC.Cop.classifySub,CC.typeconv,CC.removeAttributes,
    CC.tptr,CC.tuchar,CC.tattr,CC.sizeof,CC.Archi.ptr64,CC.Val.Vptrofs,hsub,CC.Integers.Ptrofs.repr,
    CC.Integers.MI.repr,CC.Integers.MI.divs,CC.Integers.Ptrofs.max_signed,
    CC.Integers.MI.max_signed,CC.Integers.MI.half_modulus,CC.Archi.ptrWordsize,oneByte,CC.Integers.Ptrofs.to_int64]

private structure Parts where
  arg : CC.Expr
  labels2 : CC.LStmts
  case1 : CC.Stmt
  setKind : CC.Stmt
  ifKind : CC.Stmt
  setCtx : CC.Stmt
  context : CC.Stmt
  abi : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label20 value-tag switch changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(switch)) none
    let dispatch ← peel original ``CC.Stmt.Ssequence 2
    let outer ← peel dispatch[1]! ``CC.Stmt.Sifthenelse 3
    let fallback ← peel outer[2]! ``CC.Stmt.Ssequence 2
    let tagged ← peel fallback[1]! ``CC.Stmt.Sifthenelse 3
    let aa ← peel tagged[1]! ``CC.Stmt.Ssequence 2
    let ifk ← peel aa[1]! ``CC.Stmt.Sifthenelse 3
    let e ← peel ifk[2]! ``CC.Stmt.Ssequence 2
    let e2 ← peel e[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_ldp_switch_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[outer[0]!,Lean.mkConst ``CC.LStmts.LSnil,tagged[1]!,aa[0]!,aa[1]!,e[0]!,e2[0]!,e2[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_ldp_switch_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def labels2 : CC.LStmts := by run_tac cache (← `(parts.labels2))
noncomputable def case1 : CC.Stmt := by run_tac cache (← `(parts.case1))
noncomputable def setKind : CC.Stmt := by run_tac cache (← `(parts.setKind))
noncomputable def ifKind : CC.Stmt := by run_tac cache (← `(parts.ifKind))
noncomputable def setCtx : CC.Stmt := by run_tac cache (← `(parts.setCtx))
noncomputable def context : CC.Stmt := by run_tac cache (← `(parts.context))
noncomputable def abi : CC.Stmt := by run_tac cache (← `(parts.abi))
noncomputable def restSeq : CC.Stmt := CC.seqOfLabeledStatement labels2

theorem source : case1 = .Ssequence setKind ifKind := rfl

/-- The tag and width dispatch selects the ABI-context case; ABI kind 0 clears
    the context offset before the context-pointer computation. -/
theorem enter (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (abiB : CC.Block)
    (abiBinding : e.get ___a64_sim_abi_kind = some (abiB,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned memory abiB 0 = some (.Vint 0))
    (tag : le.get ___a64_mrt_tag__4 = some (.Vint 1))
    (width : le.get ___a64_l_width__6 = some (.Vint 8)) :
    ∃ n, InternalRun ge n (.State procedure switch k e le memory)
      (.State procedure context (.Kseq abi k) e
        (((((((le.set _t'1112 (.Vint 0)).set _t'1112 (.Vint 0)).set _t'1110 (.Vint 1)).set _t'1111 (.Vint 1)).set _t'13776 (.Vint 0)).set ___a64_mrt_context_off__4 (.Vlong (0#64)))) memory) := by
  ldp_walk [] [CC.PTree.gss,local_byte e _ memory _ abiB _ abiBinding abiRead] [tag,width]

/-- With the XDP program, the X19 context pointer minus the helper context is 0. -/
theorem context_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (xdpB cellsTable regCell ctx hb : CC.Block) (ofs : CC.Integers.Ptrofs)
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdpB,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned memory xdpB 0 = some (.Vint 1))
    (cellsBinding : e.get ___a64_cells = some (cellsTable,CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (cellsSlot : CC.Mem.load .Mint64 memory cellsTable 152 = some (.Vptr regCell 0))
    (stored : CC.Mem.load .Mint64 memory regCell 0 = some (.Vptr ctx ofs))
    (helperBinding : e.get ___a64_sim_helper_ctx = some (hb,CC.tptr CC.tvoid))
    (helperRead : CC.Mem.load .Mint64 memory hb 0 = some (.Vptr ctx ofs)) :
    ∃ count reached, InternalRun ge count (.State procedure context k e le memory)
      (.State procedure .Sskip k e reached memory) ∧
      reached.get ___a64_mrt_context_off__4 = some (CC.Val.Vlong (0#64)) ∧
      reached.get ___a64_mrt_off__4 = le.get ___a64_mrt_off__4 ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 ∧
      reached.get ___a64_l_width__6 = le.get ___a64_l_width__6 ∧
      reached.get ___a64_pm_v0__1 = le.get ___a64_pm_v0__1 ∧
      reached.get ___a64_pm_v1__1 = le.get ___a64_pm_v1__1 := by
  ldp_component_with [CC.PTree.gss,reg_value,local_byte e _ memory _ xdpB _ xdpBinding xdpRead,
      cell_value e memory cellsTable regCell cellsBinding cellsSlot,
      ptr_value e memory regCell ctx ofs stored,helper_value e _ memory hb ctx ofs helperBinding helperRead]
    [CC.typeof,cast_pointer ctx ofs memory,difference_same ctx ofs memory]

/-- ABI kind 0 (XDP) with context offset 0 and tag offset 0: ABI offset 0 gives
the value tag 2 (the packet-data pointer). -/
theorem abi_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (abiB : CC.Block)
    (abiBinding : e.get ___a64_sim_abi_kind = some (abiB,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned memory abiB 0 = some (.Vint 0))
    (context : le.get ___a64_mrt_context_off__4 = some (.Vlong (0#64)))
    (off : le.get ___a64_mrt_off__4 = some (.Vlong (0#64))) :
    ∃ count reached, InternalRun ge count (.State procedure abi k e le memory)
      (.State procedure .Sskip k e reached memory) ∧
      reached.get ___a64_mrt_value_tag__4 = some (CC.Val.Vint 2) ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 ∧
      reached.get ___a64_l_width__6 = le.get ___a64_l_width__6 ∧
      reached.get ___a64_pm_v0__1 = le.get ___a64_pm_v0__1 ∧
      reached.get ___a64_pm_v1__1 = le.get ___a64_pm_v1__1 := by
  ldp_component_with [CC.PTree.gss,local_byte e _ memory _ abiB _ abiBinding abiRead] [context,off,CC.typeof]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtSwitch
