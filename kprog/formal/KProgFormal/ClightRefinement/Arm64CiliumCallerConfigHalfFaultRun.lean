import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfCopy
import KProgFormal.ClightRefinement.Arm64OriginCache
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteFault

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfFaultRun
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)

variable (world : CC.CGenv)

noncomputable def faultLoop : CC.Stmt := .Sloop s_trusted_arm64_arm64_sim_xdp_1408 .Sbreak

private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (id : CC.Ident) (ty : CC.Ty) :
    CC.doEvalExpr world e le m (.Etempvar id ty) = le.get id := rfl
private theorem const_int (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (n : CC.Integers.Int) (ty : CC.Ty) :
    CC.doEvalExpr world e le m (.Econst_int n ty) = some (CC.Val.Vint n) := rfl

/-- The tag cell pointer of register 9 through the tag table, for any register temporary holding 9. -/
private theorem tag_cell (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 72 = some (CC.Val.Vptr cell 0))
    (le : CC.TempEnv) (id : CC.Ident) (reg : le.get id = some (CC.Val.Vlong 9)) :
    CC.doEvalExpr world e le memory (.Ederef
  (.Ebinop .Oadd (.Evar ___a64_tag_cells (CC.tarray (CC.tptr CC.tuchar) 31))
    (.Ecast (.Etempvar id CC.tulong) CC.tuchar) (CC.tptr (CC.tptr CC.tuchar))) (CC.tptr CC.tuchar)) = some (CC.Val.Vptr cell 0) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,reg]
  change CC.Mem.load .Mint64 memory table 72 = _
  exact slot
private theorem tag_read (e : CC.Env) (memory : CC.Mem) (cell : CC.Block)
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (CC.Val.Vint 2))
    (le : CC.TempEnv) (id : CC.Ident) (read : le.get id = some (CC.Val.Vptr cell 0)) :
    CC.doEvalExpr world e le memory (.Ederef (.Etempvar id (CC.tptr CC.tuchar)) CC.tuchar) = some (CC.Val.Vint 2) := by
  simp only [CC.doEvalExpr,read]
  exact stored
private theorem xdp_value (e : CC.Env) (memory : CC.Mem) (block : CC.Block)
    (binding : e.get ___a64_sim_is_xdp = some (block,CC.tuchar))
    (read : CC.Mem.load .Mint8unsigned memory block 0 = some (CC.Val.Vint 1)) (le : CC.TempEnv) :
    CC.doEvalExpr world e le memory (.Evar ___a64_sim_is_xdp CC.tuchar) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true]
  exact read

/-- The temporaries the label 30 read-fault statement sets before its kind 6 input call:
register 9 read from the tag table, tag 2, and the non-XDP-context-tag checks. -/
noncomputable def resultEnv (tagCell : CC.Block) (le : CC.TempEnv) : CC.TempEnv :=
  let a := (le.set ___a64_fault_result__4 (.Vint (CC.Integers.Int.repr 0))).set ___a64_l_reg__198
    (.Vlong (CC.Cop.castIntLong .Unsigned (CC.Integers.Int.repr 9)))
  let b := (a.set _t'13645 (.Vptr tagCell 0)).set _t'13646 (.Vint 2)
  let c := ((b.set _t'1368 (.Vint 2)).set _t'1368 (.Vint 2)).set ___a64_fault_tag__4 (.Vint (CC.Integers.Int.zero_ext 8 2))
  let checked := (c.set _t'1387 (.Vint CC.Integers.Int.one)).set _t'1388 (.Vint CC.Integers.Int.one)
  let d := (checked.set _t'13640 (.Vint 1)).set _t'1390 (.Vint (CC.Integers.Int.repr 1))
  (d.set _t'1391 (.Vint CC.Integers.Int.zero)).set _t'1389 (.Vint CC.Integers.Int.one)

noncomputable def setFault : CC.Stmt := .Sset ___a64_fault_result__4
  (.Eunop .Onotbool (.Eunop .Onotbool (.Etempvar _t'1386 CC.tulong) CC.tint) CC.tint)
noncomputable def setLoad : CC.Stmt := .Sset ___a64_load_fault__2 (.Etempvar ___a64_fault_result__4 CC.tint)

/-- The continuation of the kind 6 input call: its result sets the fault result, which is
copied into the load-fault flag, and the fault loop leaves for the rest of the access. -/
noncomputable def continuation (e : CC.Env) (tagCell : CC.Block) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'1386) procedure e (resultEnv tagCell le)
    (.Kseq setFault (.Kseq setLoad (.Kloop1 s_trusted_arm64_arm64_sim_xdp_1408 .Sbreak k)))

private theorem absent : _native_lab_entry_input ∉ CC.varNames procedure.fn_vars :=
  Arm64CiliumCallerConfigByteFault.absent
private theorem unshadowed {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 world procedure args initial e temps heap) : e.get _native_lab_entry_input = none := by
  cases entered with
  | intro _ _ _ allocated _ =>
    simpa only [CC.emptyEnv,CC.PTree.gempty] using CC.allocVariables_env_other allocated absent

theorem run (callee : CC.Block)
    (symbol : CC.Genv.findSymbol world.genv_genv _native_lab_entry_input = some callee)
    (found : CC.Genv.findFunctPtr world.genv_genv callee = some Arm64OriginCache.inputFunction)
    {args : List CC.Val} {initial heap : CC.Mem} {temps : CC.TempEnv} {e : CC.Env}
    (entered : CC.FunctionEntry2 world procedure args initial e temps heap)
    (le : CC.TempEnv) (memory : CC.Mem) (tagTable tagCell xdp : CC.Block)
    (k : CC.Cont)
    (tagBinding : e.get ___a64_tag_cells = some (tagTable,CC.tarray (CC.tptr CC.tuchar) 31))
    (tagSlot : CC.Mem.load .Mint64 memory tagTable 72 = some (.Vptr tagCell 0))
    (tag : CC.Mem.load .Mint8unsigned memory tagCell 0 = some (.Vint 2))
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdp,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned memory xdp 0 = some (.Vint 1)) :
    ∃ n, InternalRun world n
      (.State procedure faultLoop k e le memory)
      (.Callstate Arm64OriginCache.inputFunction [CC.Val.Vint 6] (continuation e tagCell le k) memory) := by
  have hidden := unshadowed world entered
  apply Exists.intro
  run_tac do
    let mut done := false
    for _ in [:700] do
      if !done then
        try
          Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
          Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
          Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
          Lean.Elab.Tactic.evalTactic (← `(tactic|
            simp (config := {decide := true}) only [faultLoop,
              CC.doStep,CC.typeof,const_int,temp_value,
              ↓tag_cell $(Lean.mkIdent `world) $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `tagTable) $(Lean.mkIdent `tagCell) $(Lean.mkIdent `tagBinding) $(Lean.mkIdent `tagSlot),
              ↓tag_read $(Lean.mkIdent `world) $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `tagCell) $(Lean.mkIdent `tag),
              ↓xdp_value $(Lean.mkIdent `world) $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `xdp) $(Lean.mkIdent `xdpBinding) $(Lean.mkIdent `xdpRead),
              CC.doEvalExpr,CC.Cop.semBinaryOperation,CC.Cop.semCmp,CC.Cop.classifyCmp,CC.Cop.semBinarith,CC.Cop.classifyBinarith,
              CC.Cop.binarithType,CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,CC.Cop.boolVal,CC.Cop.classifyBool,CC.Val.ofBool,
              CC.PTree.gss,CC.PTree.gso,ite_true,ite_false,Bool.false_eq_true] <;> rfl))
        catch _ => done := true
  refine InternalRun.step (mid := .Callstate Arm64OriginCache.inputFunction [CC.Val.Vint 6]
    (continuation e tagCell le k) memory) trivial ?_ (.refl _)
  apply CC.Step.call (tyargs := [CC.tuint]) (tyres := CC.tulong) (cconv := CC.cc_default) (vf := .Vptr callee 0)
  · rfl
  · apply CC.doEvalExpr_sound
    simp only [CC.doEvalExpr,CC.lvalOfVar,hidden,symbol]
    rfl
  · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ rfl
  · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
  · rfl

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfFaultRun
