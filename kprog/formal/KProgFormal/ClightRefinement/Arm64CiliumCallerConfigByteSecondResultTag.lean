import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondTagPrefix

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondResultTag
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  choose : CC.Stmt
  rest : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteSecondTagPrefix.tail)) none
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "original data source-choice sequence changed"
    Lean.Elab.Tactic.closeMainGoal `actual_data_source_choice_parts (← Lean.Meta.mkAppM ``Parts.mk node.getAppArgs)
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_data_source_choice_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def choose : CC.Stmt := by run_tac cache (← `(parts.choose))
noncomputable def rest : CC.Stmt := by run_tac cache (← `(parts.rest))

private def bodyCache (quoted : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let original ← Lean.Elab.Term.elabTerm quoted none
  let loop ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
  unless loop.isAppOfArity ``CC.Stmt.Sloop 2 do throwError "actual second metadata tag/source loop changed"
  Lean.Elab.Tactic.closeMainGoal `actual_second_metadata_loop_body loop.getAppArgs[0]!
private noncomputable def tagBody : CC.Stmt := by
  run_tac bodyCache (← `(Arm64CiliumCallerConfigByteSecondTagPrefix.tag))
private noncomputable def chooseBody : CC.Stmt := by run_tac bodyCache (← `(choose))
private theorem tag_source : Arm64CiliumCallerConfigByteSecondTagPrefix.tag = .Sloop tagBody .Sbreak := rfl

theorem source : Arm64CiliumCallerConfigByteSecondTagPrefix.tail = .Ssequence choose rest ∧
    choose = .Sloop chooseBody .Sbreak := ⟨rfl,rfl⟩

noncomputable def tagEnv (le : CC.TempEnv) (cell : CC.Block) : CC.TempEnv :=
  let a := le.set ___a64_l_reg__122 (CC.Val.Vlong 8)
  let b := a.set _t'13378 (CC.Val.Vptr cell 0)
  let c := b.set _t'13379 (CC.Val.Vint 6)
  let d := c.set _t'841 (CC.Val.Vint 6)
  (d.set _t'841 (CC.Val.Vint 6)).set ___a64_mrt_tag__3 (CC.Val.Vint 6)
noncomputable def sourceEnv (le : CC.TempEnv) : CC.TempEnv :=
  let a := le.set _t'844 (CC.Val.Vint 0)
  let b := a.set _t'843 (CC.Val.Vint 0)
  let c := b.set _t'842 (CC.Val.Vint 0)
  (c.set ___kprog_a64_md_tag__3 (CC.Val.Vint 3)).set ___a64_mrt_src__3 (CC.Val.Vint 3)

private noncomputable abbrev pointerExpr : CC.Expr := .Ederef
  (.Ebinop .Oadd (.Evar ___a64_tag_cells (CC.tarray (CC.tptr CC.tuchar) 31))
    (.Ecast (.Etempvar ___a64_l_reg__122 CC.tulong) CC.tuchar) (CC.tptr (CC.tptr CC.tuchar))) (CC.tptr CC.tuchar)
private noncomputable abbrev tagExpr : CC.Expr := .Ederef (.Etempvar _t'13378 (CC.tptr CC.tuchar)) CC.tuchar
private theorem pointer_value (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (CC.Val.Vptr cell 0))
    (le : CC.TempEnv) (reg : le.get ___a64_l_reg__122 = some (CC.Val.Vlong 8)) :
    CC.doEvalExpr ge e le memory pointerExpr = some (CC.Val.Vptr cell 0) := by
  simp only [pointerExpr,CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,reg]
  change CC.Mem.load .Mint64 memory table 64 = _
  exact slot
private theorem tag_value (e : CC.Env) (memory : CC.Mem) (cell : CC.Block)
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (CC.Val.Vint 6))
    (le : CC.TempEnv) (read : le.get _t'13378 = some (CC.Val.Vptr cell 0)) :
    CC.doEvalExpr ge e le memory tagExpr = some (CC.Val.Vint 6) := by
  simp only [tagExpr,CC.doEvalExpr,read]
  exact stored

private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 8) CC.tuint) CC.tulong) = some (CC.Val.Vlong 8) := rfl
private theorem eq_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__122 = some (CC.Val.Vlong 8)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar ___a64_l_reg__122 CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint) = some (CC.Val.Vint 0) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem lt_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__122 = some (CC.Val.Vlong 8)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Olt (.Etempvar ___a64_l_reg__122 CC.tulong)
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
    InternalRun ge 21 (.State procedure Arm64CiliumCallerConfigByteSecondTagPrefix.tag k e le memory)
      (.State procedure .Sskip k e (tagEnv le cell) memory) := by
  rw [tag_source]
  run_tac do
    for _ in [:21] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic|
        simp only [tagBody,
          CC.doStep,reg_value,eq_value,lt_value,temp_value,cast_byte,cast_uint,cast_tag,binop_type,temp_type,
          (bools $(Lean.mkIdent `memory)).1,(bools $(Lean.mkIdent `memory)).2,
          pointer_value $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `table) $(Lean.mkIdent `cell) $(Lean.mkIdent `binding) $(Lean.mkIdent `slot),
          tag_value $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `cell) $(Lean.mkIdent `stored),
          CC.PTree.gss,CC.PTree.gso,ite_true,ite_false,Bool.false_eq_true] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

private theorem frame651 (le : CC.TempEnv) (v : CC.Val) :
    (le.set _t'844 v).get ___a64_mrt_tag__3 = le.get ___a64_mrt_tag__3 :=
  CC.PTree.gso _ _ _ _ (by decide +kernel : _t'844 ≠ ___a64_mrt_tag__3)
private theorem frame650 (le : CC.TempEnv) (v : CC.Val) :
    (le.set _t'843 v).get ___a64_mrt_tag__3 = le.get ___a64_mrt_tag__3 :=
  CC.PTree.gso _ _ _ _ (by decide +kernel : _t'843 ≠ ___a64_mrt_tag__3)
private theorem frame649 (le : CC.TempEnv) (v : CC.Val) :
    (le.set _t'842 v).get ___a64_mrt_tag__3 = le.get ___a64_mrt_tag__3 :=
  CC.PTree.gso _ _ _ _ (by decide +kernel : _t'842 ≠ ___a64_mrt_tag__3)
private theorem eq_literal (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Econst_int (CC.Integers.Int.repr 8) CC.tuint)
      (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint) = some (CC.Val.Vint 0) := rfl
private theorem tag_eq4 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_mrt_tag__3 = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le memory (.Ecast (.Ebinop .Oeq (.Etempvar ___a64_mrt_tag__3 CC.tuchar)
      (.Econst_int (CC.Integers.Int.repr 4) CC.tuint) CC.tint) CC.tbool) = some (CC.Val.Vint 0) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem tag_eq1 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_mrt_tag__3 = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar ___a64_mrt_tag__3 CC.tuchar)
      (.Econst_int (CC.Integers.Int.repr 1) CC.tuint) CC.tint) = some (CC.Val.Vint 0) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem tag_eq7 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_mrt_tag__3 = some (CC.Val.Vint 6)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar ___a64_mrt_tag__3 CC.tuchar)
      (.Econst_int (CC.Integers.Int.repr 7) CC.tuint) CC.tint) = some (CC.Val.Vint 0) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem three (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 3) CC.tuint) CC.tuchar) =
      some (CC.Val.Vint 3) := rfl
private theorem cast_three (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___kprog_a64_md_tag__3 = some (CC.Val.Vint 3)) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar ___kprog_a64_md_tag__3 CC.tuchar) CC.tuchar) =
      some (CC.Val.Vint 3) := by simp only [CC.doEvalExpr,read]; rfl
private theorem bool_literal (memory : CC.Mem) :
    CC.Cop.boolVal (CC.Val.Vint (CC.Integers.Int.repr 0)) CC.tint memory = some false := rfl

/-- The ORIGINAL tag6 selector chooses memory source3, independently of width.
The actual source interpreter proves the result, rather than assuming a selected
branch or supplying an entire reader execution. -/
theorem source_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (read : le.get ___a64_mrt_tag__3 = some (CC.Val.Vint 6)) :
    InternalRun ge 22 (.State procedure choose k e le memory)
      (.State procedure .Sskip k e (sourceEnv le) memory) := by
  rw [source.2]
  run_tac do
    for _ in [:22] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic|
        simp only [chooseBody,
          CC.doStep,eq_literal,tag_eq4,tag_eq1,tag_eq7,three,cast_three,temp_value,CC.typeof,
          frame651,frame650,frame649,($(Lean.mkIdent `read)),
          (bools $(Lean.mkIdent `memory)).1,(bools $(Lean.mkIdent `memory)).2,
          bool_literal,CC.PTree.gss,CC.PTree.gso,ite_true,ite_false,Bool.false_eq_true] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

/-- Compose the real borrowed-tag read and original source selector, preserving
the current arbitrary post-provider heap and its remaining original statements. -/
private theorem select_run (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (CC.Val.Vptr cell 0))
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (CC.Val.Vint 6))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 46
      (.State procedure Arm64CiliumCallerConfigByteSecondTagPrefix.tag
        (.Kseq Arm64CiliumCallerConfigByteSecondTagPrefix.tail k) e le memory)
      (.State procedure rest k e (sourceEnv (tagEnv le cell)) memory) := by
  have first := tag_run e memory table cell binding slot stored le (.Kseq Arm64CiliumCallerConfigByteSecondTagPrefix.tail k)
  have enter : InternalRun ge 2
      (.State procedure .Sskip (.Kseq Arm64CiliumCallerConfigByteSecondTagPrefix.tail k) e (tagEnv le cell) memory)
      (.State procedure choose (.Kseq rest k) e (tagEnv le cell) memory) := by
    rw [source.1]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))
  have selected := source_run e (tagEnv le cell) memory (.Kseq rest k) (CC.PTree.gss _ _ _)
  have leave : InternalRun ge 1
      (.State procedure .Sskip (.Kseq rest k) e (sourceEnv (tagEnv le cell)) memory)
      (.State procedure rest k e (sourceEnv (tagEnv le cell)) memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  exact first.trans (enter.trans (selected.trans leave))

private theorem source_value (le : CC.TempEnv) :
    (sourceEnv le).get ___a64_mrt_src__3 = some (CC.Val.Vint 3) := CC.PTree.gss _ _ _


private noncomputable def metadataBody : CC.Stmt := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteSecondTagPrefix.continuation CC.Cont.Kstop)) none
    let seq ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless seq.isAppOfArity ``CC.Cont.Kseq 2 do throwError "actual metadata tag continuation changed"
    let loop ← Lean.Meta.withTransparency .all (Lean.Meta.whnf seq.getAppArgs[1]!)
    unless loop.isAppOfArity ``CC.Cont.Kloop1 3 do throwError "actual metadata read loop changed"
    Lean.Elab.Tactic.closeMainGoal `actual_metadata_loop_body
      (← Lean.Meta.withTransparency .all (Lean.Meta.whnf loop.getAppArgs[0]!))
private theorem continuation_source (k : CC.Cont) :
    Arm64CiliumCallerConfigByteSecondTagPrefix.continuation k =
      .Kseq Arm64CiliumCallerConfigByteSecondTagPrefix.tail
        (.Kloop1 metadataBody .Sbreak (.Kseq Arm64CiliumCallerConfigByteSecondTagPrefix.writer k)) := rfl
private noncomputable def finishEnv (le : CC.TempEnv) : CC.TempEnv :=
  (le.set ___a64_mrt_value_tag__3 (.Vint (0#32))).set ___a64_load_tag__1 (.Vint (0#32))
noncomputable def resultEnv (le : CC.TempEnv) (cell : CC.Block) : CC.TempEnv :=
  finishEnv (sourceEnv (tagEnv le cell))
private theorem zero_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 0) CC.tuint) CC.tuchar) =
      some (.Vint (0#32)) := rfl
private theorem zero_cast (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_mrt_value_tag__3 = some (.Vint (0#32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar ___a64_mrt_value_tag__3 CC.tuchar) CC.tuchar) =
      some (.Vint (0#32)) := by simp only [CC.doEvalExpr,read]; rfl

/-- The original source3 metadata switch selects its literal scalar tag0 and
copies it into the original LOAD tag. The other metadata cases stay in the AST. -/
private theorem finish (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (read : le.get ___a64_mrt_src__3 = some (.Vint 3)) :
    InternalRun ge 10 (.State procedure rest k e le memory)
      (.State procedure .Sskip k e (finishEnv le) memory) := by
  run_tac do
    for _ in [:10] do
      let goal ← Lean.Elab.Tactic.getMainGoal
      let target ← Lean.Meta.whnf (← goal.getType)
      let state ← Lean.Meta.withTransparency .all (Lean.Meta.whnf target.getAppArgs[2]!)
      let statement ← Lean.Meta.withTransparency .all (Lean.Meta.whnf state.getAppArgs[1]!)
      let normalizedState := Lean.mkAppN state.getAppFn (state.getAppArgs.set! 1 statement)
      let normalizedType := Lean.mkAppN target.getAppFn (target.getAppArgs.set! 2 normalizedState)
      Lean.Elab.Tactic.liftMetaTactic fun current => do pure [← current.change normalizedType]
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic|
        simp only [CC.doStep,temp_value,CC.typeof,zero_value,zero_cast,CC.PTree.gss,CC.PTree.gso,
          ($(Lean.mkIdent `read)),CC.Cop.semSwitchArg,CC.seqOfLabeledStatement,CC.selectSwitch,
          CC.selectSwitchCase,CC.selectSwitchDefault] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

/-- Execute the ORIGINAL third X8 tag read, source3 selection, metadata switch
and loop exit. Tag0 is derived from the actual loaded tag6. The current heap,
loaded value and live width remain available to the following real writer. -/
theorem execute (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (.Vptr cell 0))
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint 6))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 59
      (.State procedure Arm64CiliumCallerConfigByteSecondTagPrefix.tag
        (Arm64CiliumCallerConfigByteSecondTagPrefix.continuation k) e le memory)
      (.State procedure Arm64CiliumCallerConfigByteSecondTagPrefix.writer k e (resultEnv le cell) memory) := by
  let inner := CC.Cont.Kloop1 metadataBody .Sbreak (.Kseq Arm64CiliumCallerConfigByteSecondTagPrefix.writer k)
  have selected := select_run e memory table cell binding slot stored le inner
  have tagged := finish e (sourceEnv (tagEnv le cell)) memory inner (source_value (tagEnv le cell))
  have leave : InternalRun ge 3 (.State procedure .Sskip inner e (resultEnv le cell) memory)
      (.State procedure Arm64CiliumCallerConfigByteSecondTagPrefix.writer k e (resultEnv le cell) memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl)
        (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))
  rw [continuation_source]
  exact selected.trans (tagged.trans leave)

theorem value (le : CC.TempEnv) (cell : CC.Block) :
    (resultEnv le cell).get ___a64_load_tag__1 = some (.Vint (0#32)) := CC.PTree.gss _ _ _
theorem frame (le : CC.TempEnv) (cell : CC.Block) :
    (resultEnv le cell).get ___a64_load_value__1 = le.get ___a64_load_value__1 ∧
    (resultEnv le cell).get ___a64_l_width__5 = le.get ___a64_l_width__5 := by
  constructor <;> simp (disch := decide +kernel) only [resultEnv,finishEnv,sourceEnv,tagEnv,CC.PTree.gso]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondResultTag
