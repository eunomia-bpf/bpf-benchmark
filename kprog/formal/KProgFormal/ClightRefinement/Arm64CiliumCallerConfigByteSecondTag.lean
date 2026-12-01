import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondWidth

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondTag
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
private structure Parts where
  mainBody : CC.Stmt
  faultBody : CC.Stmt
  mainRest : CC.Stmt
  checks : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "original second-byte tag prefix changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteCBZContinue.fallMemory)) none
    let main ← peel original ``CC.Stmt.Sloop 2
    let mainBody ← peel main[0]! ``CC.Stmt.Ssequence 2
    let fault ← peel mainBody[0]! ``CC.Stmt.Sloop 2
    let faultBody ← peel fault[0]! ``CC.Stmt.Ssequence 2
    let faultRest ← peel faultBody[1]! ``CC.Stmt.Ssequence 2
    let choice ← peel faultRest[0]! ``CC.Stmt.Sifthenelse 3
    let tagGroup ← peel choice[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_second_tag_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[main[0]!,fault[0]!,mainBody[1]!,tagGroup[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_second_tag_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def mainBody : CC.Stmt := by run_tac cache (← `(parts.mainBody))
private noncomputable def faultBody : CC.Stmt := by run_tac cache (← `(parts.faultBody))
private noncomputable def mainRest : CC.Stmt := by run_tac cache (← `(parts.mainRest))
noncomputable def checks : CC.Stmt := by run_tac cache (← `(parts.checks))
theorem source : Arm64CiliumCallerConfigByteCBZContinue.fallMemory = .Sloop mainBody .Sbreak := rfl
noncomputable def checkContinuation (k : CC.Cont) : CC.Cont :=
  .Kseq (.Sset ___a64_load_fault__1 (.Etempvar ___a64_fault_result__2 CC.tint))
    (.Kloop1 faultBody .Sbreak (.Kseq mainRest
      (.Kloop1 mainBody .Sbreak (Arm64CiliumCallerConfigByteSecondWidth.continuation k))))
noncomputable def resultEnv (le : CC.TempEnv) (cell : CC.Block) : CC.TempEnv :=
  let a := (Arm64CiliumCallerConfigByteSecondWidth.resultEnv le).set ___a64_fault_result__2 (.Vint 0)
  let b := a.set ___a64_l_reg__104 (.Vlong 8)
  let c := b.set _t'13496 (.Vptr cell 0)
  let d := c.set _t'13497 (.Vint 6)
  let f := d.set _t'748 (.Vint 6)
  (f.set _t'748 (.Vint 6)).set ___a64_fault_tag__2 (.Vint 6)

private noncomputable abbrev pointerExpr : CC.Expr := .Ederef
  (.Ebinop .Oadd (.Evar ___a64_tag_cells (CC.tarray (CC.tptr CC.tuchar) 31))
    (.Ecast (.Etempvar ___a64_l_reg__104 CC.tulong) CC.tuchar) (CC.tptr (CC.tptr CC.tuchar))) (CC.tptr CC.tuchar)
private noncomputable abbrev tagExpr : CC.Expr := .Ederef (.Etempvar _t'13496 (CC.tptr CC.tuchar)) CC.tuchar
private theorem pointer_value (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (CC.Val.Vptr cell 0))
    (le : CC.TempEnv) (reg : le.get ___a64_l_reg__104 = some (CC.Val.Vlong 8)) :
    CC.doEvalExpr ge e le memory pointerExpr = some (CC.Val.Vptr cell 0) := by
  simp only [pointerExpr,CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,reg]
  change CC.Mem.load .Mint64 memory table 64 = _
  exact slot
private theorem tag_value (e : CC.Env) (memory : CC.Mem) (cell : CC.Block)
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (CC.Val.Vint 6))
    (le : CC.TempEnv) (read : le.get _t'13496 = some (CC.Val.Vptr cell 0)) :
    CC.doEvalExpr ge e le memory tagExpr = some (CC.Val.Vint 6) := by
  simp only [tagExpr,CC.doEvalExpr,read]
  exact stored

private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 8) CC.tuint) CC.tulong) = some (CC.Val.Vlong 8) := rfl
private theorem eq_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__104 = some (CC.Val.Vlong 8)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar ___a64_l_reg__104 CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint) = some (CC.Val.Vint 0) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem lt_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__104 = some (CC.Val.Vlong 8)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Olt (.Etempvar ___a64_l_reg__104 CC.tulong)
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

/-- Original inline X8 tag-table walk reaches the actual address checks with tag6.
No helper call, memory update or supplied completed LOAD execution is substituted. -/
theorem tag_read (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (CC.Val.Vptr cell 0))
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (CC.Val.Vint 6))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 31 (.State procedure Arm64CiliumCallerConfigByteCBZContinue.fallMemory
      (Arm64CiliumCallerConfigByteSecondWidth.continuation k) e (Arm64CiliumCallerConfigByteSecondWidth.resultEnv le) memory)
      (.State procedure checks (checkContinuation k) e (resultEnv le cell) memory) := by
  rw [source]
  run_tac do
    for _ in [:31] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic|
        simp only [s_trusted_arm64_arm64_sim_xdp_732,CC.doStep,reg_value,eq_value,lt_value,temp_value,cast_byte,cast_uint,cast_tag,binop_type,temp_type,
          (bools $(Lean.mkIdent `memory)).1,(bools $(Lean.mkIdent `memory)).2,
          pointer_value $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `table) $(Lean.mkIdent `cell) $(Lean.mkIdent `binding) $(Lean.mkIdent `slot),
          tag_value $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `cell) $(Lean.mkIdent `stored),CC.PTree.gss,CC.PTree.gso,ite_true,ite_false,Bool.false_eq_true] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))


/-- The actual second-byte width call and ORIGINAL X8/tag6 walk execute on the
current reached heap; the following provider call is still unexecuted. -/
theorem execute {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (.Vptr cell 0))
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint 6))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 42
      (.State procedure Arm64CiliumCallerConfigByteCBZContinue.fallCall
        (Arm64CiliumCallerConfigByteCBZContinue.fallCont k) e le memory)
      (.State procedure checks (checkContinuation k) e (resultEnv le cell) memory) :=
  (Arm64CiliumCallerConfigByteSecondWidth.execute entered le memory k).trans
    (tag_read e memory table cell binding slot stored le k)

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondTag
