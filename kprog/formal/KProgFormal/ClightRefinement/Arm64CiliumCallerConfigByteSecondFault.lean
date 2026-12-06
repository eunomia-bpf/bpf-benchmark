import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondTag
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVReturnProvider

set_option Elab.async false
set_option maxRecDepth 4096

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFault
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  call : CC.Stmt
  setFault : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual byte-load kind6 fault call changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteSecondTag.checks)) none
    let choose ← peel original ``CC.Stmt.Sifthenelse 3
    let group ← peel choose[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_byte_fault_parts (← Lean.Meta.mkAppM ``Parts.mk #[group[0]!,group[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_byte_fault_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def call : CC.Stmt := by run_tac cache (← `(parts.call))
private noncomputable def setFault : CC.Stmt := by run_tac cache (← `(parts.setFault))
noncomputable def resultEnv (le : CC.TempEnv) (cell word target : CC.Block) : CC.TempEnv :=
  let a := (Arm64CiliumCallerConfigByteSecondTag.resultEnv le cell).set ___a64_l_reg__107 (CC.Val.Vlong 8)
  let b := a.set _t'14044 (CC.Val.Vptr word 0)
  let c := b.set _t'14045 (CC.Val.Vptr target 0)
  let d := c.set _t'779 (CC.Val.Vptr target 0)
  (d.set _t'779 (CC.Val.Vptr target 0)).set ___a64_fault_pointer__2 (CC.Val.Vptr target 0)
noncomputable def continuation (k : CC.Cont) : CC.Cont :=
  Arm64CiliumCallerConfigByteSecondTag.checkContinuation k

private theorem absent : _native_lab_entry_input ∉ CC.varNames procedure.fn_vars :=
  Arm64CiliumCallerConfigByteFault.absent
private theorem unshadowed {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) : e.get _native_lab_entry_input = none := by
  cases entered with
  | intro _ _ _ allocated _ =>
    simpa only [CC.emptyEnv,CC.PTree.gempty] using CC.allocVariables_env_other allocated absent

private noncomputable abbrev tagExpr : CC.Expr := .Etempvar ___a64_fault_tag__2 CC.tuchar
private theorem neq4 (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (tag : le.get ___a64_fault_tag__2 = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le m (.Ebinop .One tagExpr (.Econst_int (CC.Integers.Int.repr 4) CC.tuint) CC.tint) = some (CC.Val.Vint 1) := by
  simp only [tagExpr,CC.doEvalExpr,tag]; rfl
private theorem neq7 (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (tag : le.get ___a64_fault_tag__2 = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le m (.Ecast (.Ebinop .One tagExpr (.Econst_int (CC.Integers.Int.repr 7) CC.tuint) CC.tint) CC.tbool) = some (CC.Val.Vint 1) := by
  simp only [tagExpr,CC.doEvalExpr,tag]; rfl
private theorem eq1 (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (tag : le.get ___a64_fault_tag__2 = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le m (.Ecast (.Ebinop .Oeq tagExpr (.Econst_int (CC.Integers.Int.repr 1) CC.tuint) CC.tint) CC.tbool) = some (CC.Val.Vint 0) := by
  simp only [tagExpr,CC.doEvalExpr,tag]; rfl
private theorem eq0 (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (tag : le.get ___a64_fault_tag__2 = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le m (.Ebinop .Oeq tagExpr (.Econst_int (CC.Integers.Int.repr 0) CC.tuint) CC.tint) = some (CC.Val.Vint 0) := by
  simp only [tagExpr,CC.doEvalExpr,tag]; rfl
private theorem not_zero (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (CC.Val.Vint 0)) :
    CC.doEvalExpr ge e le m (.Eunop .Onotbool (.Etempvar id CC.tint) CC.tint) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem not_cast_zero (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (CC.Val.Vint 0)) :
    CC.doEvalExpr ge e le m (.Ecast (.Eunop .Onotbool (.Etempvar id CC.tint) CC.tint) CC.tbool) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem xdp_value (e : CC.Env) (memory : CC.Mem) (block : CC.Block)
    (binding : e.get ___a64_sim_is_xdp = some (block,CC.tuchar))
    (read : CC.Mem.load .Mint8unsigned memory block 0 = some (CC.Val.Vint 1)) (le : CC.TempEnv) :
    CC.doEvalExpr ge e le memory (.Evar ___a64_sim_is_xdp CC.tuchar) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true]
  exact read
private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (id : CC.Ident) (ty : CC.Ty) :
    CC.doEvalExpr ge e le m (.Etempvar id ty) = le.get id := rfl
private theorem bool_int (m : CC.Mem) :
    CC.Cop.boolVal (CC.Val.Vint 0) CC.tint m = some false ∧
    CC.Cop.boolVal (CC.Val.Vint 1) CC.tint m = some true := ⟨rfl,rfl⟩
private theorem bool_byte (m : CC.Mem) :
    CC.Cop.boolVal (CC.Val.Vint 0) CC.tuchar m = some false ∧
    CC.Cop.boolVal (CC.Val.Vint 1) CC.tuchar m = some true := ⟨rfl,rfl⟩

private theorem bool_int_literal (m : CC.Mem) :
    CC.Cop.boolVal (CC.Val.Vint (CC.Integers.Int.repr 0)) CC.tint m = some false ∧
    CC.Cop.boolVal (CC.Val.Vint (CC.Integers.Int.repr 1)) CC.tint m = some true := ⟨rfl,rfl⟩

private theorem frame624 (le : CC.TempEnv) (value : CC.Val) :
    (le.set _t'766 value).get ___a64_fault_tag__2 = le.get ___a64_fault_tag__2 ∧
    (le.set _t'766 value).get ___a64_fault_result__2 = le.get ___a64_fault_result__2 := by
  exact ⟨CC.PTree.gso _ _ _ _ (by decide +kernel : _t'766 ≠ ___a64_fault_tag__2),
    CC.PTree.gso _ _ _ _ (by decide +kernel : _t'766 ≠ ___a64_fault_result__2)⟩
private theorem frame13569 (le : CC.TempEnv) (value : CC.Val) :
    (le.set _t'13494 value).get ___a64_fault_tag__2 = le.get ___a64_fault_tag__2 ∧
    (le.set _t'13494 value).get ___a64_fault_result__2 = le.get ___a64_fault_result__2 := by
  exact ⟨CC.PTree.gso _ _ _ _ (by decide +kernel : _t'13494 ≠ ___a64_fault_tag__2),
    CC.PTree.gso _ _ _ _ (by decide +kernel : _t'13494 ≠ ___a64_fault_result__2)⟩
private theorem frame626 (le : CC.TempEnv) (value : CC.Val) :
    (le.set _t'768 value).get ___a64_fault_tag__2 = le.get ___a64_fault_tag__2 ∧
    (le.set _t'768 value).get ___a64_fault_result__2 = le.get ___a64_fault_result__2 := by
  exact ⟨CC.PTree.gso _ _ _ _ (by decide +kernel : _t'768 ≠ ___a64_fault_tag__2),
    CC.PTree.gso _ _ _ _ (by decide +kernel : _t'768 ≠ ___a64_fault_result__2)⟩
private theorem frame627 (le : CC.TempEnv) (value : CC.Val) :
    (le.set _t'769 value).get ___a64_fault_tag__2 = le.get ___a64_fault_tag__2 ∧
    (le.set _t'769 value).get ___a64_fault_result__2 = le.get ___a64_fault_result__2 := by
  exact ⟨CC.PTree.gso _ _ _ _ (by decide +kernel : _t'769 ≠ ___a64_fault_tag__2),
    CC.PTree.gso _ _ _ _ (by decide +kernel : _t'769 ≠ ___a64_fault_result__2)⟩
private theorem frame625 (le : CC.TempEnv) (value : CC.Val) :
    (le.set _t'767 value).get ___a64_fault_tag__2 = le.get ___a64_fault_tag__2 ∧
    (le.set _t'767 value).get ___a64_fault_result__2 = le.get ___a64_fault_result__2 := by
  exact ⟨CC.PTree.gso _ _ _ _ (by decide +kernel : _t'767 ≠ ___a64_fault_tag__2),
    CC.PTree.gso _ _ _ _ (by decide +kernel : _t'767 ≠ ___a64_fault_result__2)⟩

private theorem initial_tag (le : CC.TempEnv) (cell : CC.Block) :
    (Arm64CiliumCallerConfigByteSecondTag.resultEnv le cell).get ___a64_fault_tag__2 = some (CC.Val.Vint 6) := by
  unfold Arm64CiliumCallerConfigByteSecondTag.resultEnv
  exact CC.PTree.gss _ _ _
private theorem initial_fault (le : CC.TempEnv) (cell : CC.Block) :
    (Arm64CiliumCallerConfigByteSecondTag.resultEnv le cell).get ___a64_fault_result__2 = some (CC.Val.Vint 0) := by
  simp (disch := decide +kernel) only [Arm64CiliumCallerConfigByteSecondTag.resultEnv, CC.PTree.gss, CC.PTree.gso]

private noncomputable abbrev pointerExpr : CC.Expr := .Ederef
  (.Ebinop .Oadd (.Evar ___a64_cells (CC.tarray (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (.Ecast (.Etempvar ___a64_l_reg__107 CC.tulong) CC.tuchar) (CC.tptr (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr)))) (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr))
private theorem pointer_value (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_cells = some (table,CC.tarray (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (CC.Val.Vptr cell 0))
    (le : CC.TempEnv) (reg : le.get ___a64_l_reg__107 = some (CC.Val.Vlong 8)) :
    CC.doEvalExpr ge e le memory pointerExpr = some (CC.Val.Vptr cell 0) := by
  simp only [pointerExpr,CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,reg]
  change CC.Mem.load .Mint64 memory table 64 = _
  exact slot
private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 8) CC.tuint) CC.tulong) = some (CC.Val.Vlong 8) := rfl
private theorem eq_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__107 = some (CC.Val.Vlong 8)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar ___a64_l_reg__107 CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint) = some (CC.Val.Vint 0) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem lt_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__107 = some (CC.Val.Vlong 8)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Olt (.Etempvar ___a64_l_reg__107 CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 31) CC.tuint) CC.tint) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,read]
  rfl
private noncomputable abbrev fieldExpr : CC.Expr := .Efield
  (.Ederef (.Etempvar _t'14044 (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr)))
    (CC.Ty.Tunion _arm64_sim_gpr CC.noattr)) _ptr (CC.tptr CC.tvoid)
private theorem field_value (e : CC.Env) (memory : CC.Mem) (word target : CC.Block)
    (stored : CC.Mem.load .Mint64 memory word 0 = some (CC.Val.Vptr target 0))
    (le : CC.TempEnv) (read : le.get _t'14044 = some (CC.Val.Vptr word 0)) :
    CC.doEvalExpr ge e le memory fieldExpr = some (CC.Val.Vptr target 0) := by
  simp only [fieldExpr,CC.doEvalExpr,CC.doEvalLvalue,read,CC.lvalOfField,CC.typeof,
    Arm64CiliumCallerMOVContextGPR.pointer_layout.1,Arm64CiliumCallerMOVContextGPR.pointer_layout.2]
  exact stored
private theorem eq6 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_fault_tag__2 = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar ___a64_fault_tag__2 CC.tuchar)
      (.Econst_int (CC.Integers.Int.repr 6) CC.tuint) CC.tint) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem cast_pointer (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (target : CC.Block) (read : le.get id = some (CC.Val.Vptr target 0)) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id (CC.tptr CC.tvoid)) (CC.tptr CC.tvoid)) = some (CC.Val.Vptr target 0) := by
  simp only [CC.doEvalExpr,read]; rfl
/-- Resolve the second tag6 pointer using the reached memory. -/
theorem execute (e : CC.Env) (memory : CC.Mem) (table cell word target : CC.Block)
    (binding : e.get ___a64_cells = some (table,CC.tarray (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (CC.Val.Vptr word 0))
    (stored : CC.Mem.load .Mint64 memory word 0 = some (CC.Val.Vptr target 0))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 24
      (.State procedure Arm64CiliumCallerConfigByteSecondTag.checks
        (Arm64CiliumCallerConfigByteSecondTag.checkContinuation k) e
        (Arm64CiliumCallerConfigByteSecondTag.resultEnv le cell) memory)
      (.State procedure setFault (continuation k) e (resultEnv le cell word target) memory) := by
  run_tac do
    for _ in [:24] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic|
        simp only [Arm64CiliumCallerConfigByteSecondTag.checks,
          CC.doStep,reg_value,eq_value,lt_value,eq6,initial_tag,temp_value,CC.typeof,
          cast_pointer $(Lean.mkIdent `e) _ $(Lean.mkIdent `memory) _ $(Lean.mkIdent `target),
          (bool_int $(Lean.mkIdent `memory)).1,(bool_int $(Lean.mkIdent `memory)).2,
          pointer_value $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `table) $(Lean.mkIdent `word) $(Lean.mkIdent `binding) $(Lean.mkIdent `slot),
          field_value $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `word) $(Lean.mkIdent `target) $(Lean.mkIdent `stored),
          CC.PTree.gss,CC.PTree.gso,ite_true,ite_false,Bool.false_eq_true] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

/-- Compose the nonzero fallthrough with the second tag6 pointer readback. -/
theorem from_fallthrough {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    (memory : CC.Mem) (table wordTable cell word target : CC.Block)
    (tableBinding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (.Vptr cell 0))
    (tag : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint 6))
    (wordBinding : e.get ___a64_cells = some (wordTable,CC.tarray (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (wordSlot : CC.Mem.load .Mint64 memory wordTable 64 = some (.Vptr word 0))
    (stored : CC.Mem.load .Mint64 memory word 0 = some (.Vptr target 0))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 66
      (.State procedure Arm64CiliumCallerConfigByteCBZContinue.fallCall
        (Arm64CiliumCallerConfigByteCBZContinue.fallCont k) e le memory)
      (.State procedure setFault (continuation k) e (resultEnv le cell word target) memory) :=
  (Arm64CiliumCallerConfigByteSecondTag.execute entered memory table cell tableBinding slot tag le k).trans
    (execute e memory wordTable cell word target wordBinding wordSlot stored le k)

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFault
