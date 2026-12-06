import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteDataRoute

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteDataTagLoop
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

noncomputable def tagEnv (le : CC.TempEnv) (cell : CC.Block) : CC.TempEnv :=
  let a := le.set ___a64_l_reg__88 (CC.Val.Vlong 8)
  let b := a.set _t'14210 (CC.Val.Vptr cell 0)
  let c := b.set _t'14211 (CC.Val.Vint 6)
  let d := c.set _t'675 (CC.Val.Vint 6)
  (d.set _t'675 (CC.Val.Vint 6)).set ___a64_memory_tag__2 (CC.Val.Vint 6)

private noncomputable abbrev pointerExpr : CC.Expr := .Ederef
  (.Ebinop .Oadd (.Evar ___a64_tag_cells (CC.tarray (CC.tptr CC.tuchar) 31))
    (.Ecast (.Etempvar ___a64_l_reg__88 CC.tulong) CC.tuchar) (CC.tptr (CC.tptr CC.tuchar))) (CC.tptr CC.tuchar)
private noncomputable abbrev tagExpr : CC.Expr := .Ederef (.Etempvar _t'14210 (CC.tptr CC.tuchar)) CC.tuchar
private theorem pointer_value (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (CC.Val.Vptr cell 0))
    (le : CC.TempEnv) (reg : le.get ___a64_l_reg__88 = some (CC.Val.Vlong 8)) :
    CC.doEvalExpr ge e le memory pointerExpr = some (CC.Val.Vptr cell 0) := by
  simp only [pointerExpr,CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,reg]
  change CC.Mem.load .Mint64 memory table 64 = _
  exact slot
private theorem tag_value (e : CC.Env) (memory : CC.Mem) (cell : CC.Block)
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (CC.Val.Vint 6))
    (le : CC.TempEnv) (read : le.get _t'14210 = some (CC.Val.Vptr cell 0)) :
    CC.doEvalExpr ge e le memory tagExpr = some (CC.Val.Vint 6) := by
  simp only [tagExpr,CC.doEvalExpr,read]
  exact stored

private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 8) CC.tuint) CC.tulong) = some (CC.Val.Vlong 8) := rfl
private theorem eq_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__88 = some (CC.Val.Vlong 8)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar ___a64_l_reg__88 CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint) = some (CC.Val.Vint 0) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem lt_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__88 = some (CC.Val.Vlong 8)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Olt (.Etempvar ___a64_l_reg__88 CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 31) CC.tuint) CC.tint) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident) (ty : CC.Ty) :
    CC.doEvalExpr ge e le memory (.Etempvar id ty) = le.get id := rfl
private theorem cast_byte (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id CC.tuchar) CC.tuint) = some (CC.Val.Vint 6) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem cast_uint (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id CC.tuint) CC.tuint) = some (CC.Val.Vint 6) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem cast_tag (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id CC.tuint) CC.tuchar) = some (CC.Val.Vint 6) := by
  simp only [CC.doEvalExpr,read]
  rfl

private theorem binop_type (op : CC.Binop) (left right : CC.Expr) (ty : CC.Ty) : CC.typeof (.Ebinop op left right ty) = ty := rfl
private theorem temp_type (id : CC.Ident) (ty : CC.Ty) : CC.typeof (.Etempvar id ty) = ty := rfl
private theorem bools (memory : CC.Mem) :
    CC.Cop.boolVal (CC.Val.Vint 0) CC.tint memory = some false ∧
    CC.Cop.boolVal (CC.Val.Vint 1) CC.tint memory = some true := ⟨rfl,rfl⟩

/-- Original second X8 tag-table walk on the actual post-provider heap. The
selected slot and tag byte are real memory loads; no provider frame or read result
is substituted. -/
theorem tag_run (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (CC.Val.Vptr cell 0))
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (CC.Val.Vint 6))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 21 (.State procedure Arm64CiliumCallerConfigByteDataRoute.tag k e le memory)
      (.State procedure .Sskip k e (tagEnv le cell) memory) := by
  rw [Arm64CiliumCallerConfigByteDataRoute.source.2.2]
  run_tac do
    for _ in [:21] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic|
        simp only [Arm64CiliumCallerConfigByteDataRoute.tagBody,
          CC.doStep,reg_value,eq_value,lt_value,temp_value,cast_byte,cast_uint,cast_tag,binop_type,temp_type,
          (bools $(Lean.mkIdent `memory)).1,(bools $(Lean.mkIdent `memory)).2,
          pointer_value $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `table) $(Lean.mkIdent `cell) $(Lean.mkIdent `binding) $(Lean.mkIdent `slot),
          tag_value $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `cell) $(Lean.mkIdent `stored),
          CC.PTree.gss,CC.PTree.gso,ite_true,ite_false,Bool.false_eq_true] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))


end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteDataTagLoop
