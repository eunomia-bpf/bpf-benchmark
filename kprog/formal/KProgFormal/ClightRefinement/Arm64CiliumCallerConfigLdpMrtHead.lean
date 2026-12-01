import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSecondRead

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtHead
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpComponent
open Arm64CiliumCallerConfigLdpSecondHead (afterSecond)

private structure Parts where
  mrtLoop : CC.Stmt
  afterMrt : CC.Stmt
  body : CC.Stmt
  addr : CC.Stmt
  offAdd : CC.Stmt
  tagLoop : CC.Stmt
  srcLoop : CC.Stmt
  switch : CC.Stmt
  setTag : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label20 value-tag statement changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(afterSecond)) none
    let a ← peel original ``CC.Stmt.Ssequence 2
    let loop ← peel a[0]! ``CC.Stmt.Sloop 2
    let b1 ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let r2 ← peel b1[1]! ``CC.Stmt.Ssequence 2
    let r3 ← peel r2[1]! ``CC.Stmt.Ssequence 2
    let r4 ← peel r3[1]! ``CC.Stmt.Ssequence 2
    let r5 ← peel r4[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_ldp_mrt_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[a[0]!,a[1]!,loop[0]!,b1[0]!,r2[0]!,r3[0]!,r4[0]!,r5[0]!,r5[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_ldp_mrt_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def mrtLoop : CC.Stmt := by run_tac cache (← `(parts.mrtLoop))
noncomputable def afterMrt : CC.Stmt := by run_tac cache (← `(parts.afterMrt))
noncomputable def body : CC.Stmt := by run_tac cache (← `(parts.body))
noncomputable def addr : CC.Stmt := by run_tac cache (← `(parts.addr))
noncomputable def offAdd : CC.Stmt := by run_tac cache (← `(parts.offAdd))
noncomputable def tagLoop : CC.Stmt := by run_tac cache (← `(parts.tagLoop))
noncomputable def srcLoop : CC.Stmt := by run_tac cache (← `(parts.srcLoop))
noncomputable def switch : CC.Stmt := by run_tac cache (← `(parts.switch))
noncomputable def setTag : CC.Stmt := by run_tac cache (← `(parts.setTag))

theorem source : afterSecond = .Ssequence mrtLoop afterMrt ∧ mrtLoop = .Sloop body .Sbreak ∧
    body = .Ssequence addr (.Ssequence offAdd (.Ssequence tagLoop (.Ssequence srcLoop (.Ssequence switch setTag)))) := ⟨rfl,rfl,rfl⟩

noncomputable def afterSrc : CC.Stmt := .Ssequence switch setTag
noncomputable def afterTag : CC.Stmt := .Ssequence srcLoop afterSrc
noncomputable def afterOff : CC.Stmt := .Ssequence tagLoop afterTag
noncomputable def afterAddr : CC.Stmt := .Ssequence offAdd afterOff
/-- The continuation of the loop of the first value's tag computation. -/
noncomputable def loopCont (k : CC.Cont) : CC.Cont := .Kloop1 body .Sbreak (.Kseq afterMrt k)

/-- The statements after the second read enter the first value's tag computation. -/
theorem enter (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ n, InternalRun ge n (.State procedure afterSecond k e le memory)
      (.State procedure addr (.Kseq afterAddr (loopCont k)) e le memory) := by
  ldp_walk [] [] []

/-- The address offset of the first value tag (index absent, immediate 0) sets the
tag offset to 0 and keeps the width, load flag, slot count and high offset. -/
theorem addr_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ count reached, InternalRun ge count (.State procedure addr k e le memory)
      (.State procedure .Sskip k e reached memory) ∧
      reached.get ___a64_mrt_off__4 = some (CC.Val.Vlong (0#64)) ∧
      reached.get ___a64_l_width__6 = le.get ___a64_l_width__6 ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 ∧
      reached.get ___a64_pm_v0__1 = le.get ___a64_pm_v0__1 ∧
      reached.get ___a64_pm_v1__1 = le.get ___a64_pm_v1__1 := by ldp_component

/-- Adding the zero offset keeps the tag offset 0. -/
theorem off_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (off : le.get ___a64_mrt_off__4 = some (.Vlong (0#64))) :
    ∃ n, InternalRun ge n (.State procedure offAdd k e le memory)
      (.State procedure .Sskip k e (le.set ___a64_mrt_off__4 (.Vlong (0#64))) memory) := by
  ldp_walk [] [] [off]

private theorem pointer_value (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (CC.Val.Vptr cell 0))
    (le : CC.TempEnv) (reg : le.get ___a64_l_reg__158 = some (CC.Val.Vlong 19)) :
    CC.doEvalExpr ge e le memory (.Ederef
  (.Ebinop .Oadd (.Evar ___a64_tag_cells (CC.tarray (CC.tptr CC.tuchar) 31))
    (.Ecast (.Etempvar ___a64_l_reg__158 CC.tulong) CC.tuchar) (CC.tptr (CC.tptr CC.tuchar))) (CC.tptr CC.tuchar)) = some (CC.Val.Vptr cell 0) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,reg]
  change CC.Mem.load .Mint64 memory table 152 = _
  exact slot
private theorem tag_value (e : CC.Env) (memory : CC.Mem) (cell : CC.Block)
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (CC.Val.Vint 1))
    (le : CC.TempEnv) (read : le.get _t'13251 = some (CC.Val.Vptr cell 0)) :
    CC.doEvalExpr ge e le memory (.Ederef (.Etempvar _t'13251 (CC.tptr CC.tuchar)) CC.tuchar) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,read]
  exact stored
private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 19) CC.tuint) CC.tulong) = some (CC.Val.Vlong 19) := rfl

/-- The temporaries of the first value's tag read (register 19, tag 1). -/
noncomputable def tagEnv (le : CC.TempEnv) (cell : CC.Block) : CC.TempEnv :=
  let a := (le.set ___a64_l_reg__158 (.Vlong 19)).set _t'13251 (.Vptr cell 0)
  let b := ((a.set _t'13252 (.Vint 1)).set _t'1043 (.Vint 1)).set _t'1043 (.Vint 1)
  b.set ___a64_mrt_tag__4 (.Vint 1)

theorem tag_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (table cell : CC.Block) (k : CC.Cont)
    (tableBinding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (.Vptr cell 0))
    (tag : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint 1)) :
    ∃ n, InternalRun ge n (.State procedure tagLoop k e le memory)
      (.State procedure .Sskip k e (tagEnv le cell) memory) := by
  ldp_walk [] [CC.PTree.gss,reg_value,
      pointer_value e memory table cell tableBinding slot,
      tag_value e memory cell tag] []

noncomputable def srcEnv (le : CC.TempEnv) : CC.TempEnv :=
  (((le.set _t'1046 (.Vint 0)).set _t'1045 (.Vint 1)).set ___kprog_a64_md_tag__4 (.Vint 1)).set ___a64_mrt_src__4 (.Vint 1)

/-- Tag 1 with width 8 selects the ABI-context source of the value tag. -/
theorem src_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (width : le.get ___a64_l_width__6 = some (.Vint 8))
    (mtag : le.get ___a64_mrt_tag__4 = some (.Vint 1)) :
    ∃ n, InternalRun ge n (.State procedure srcLoop k e le memory)
      (.State procedure .Sskip k e (srcEnv le) memory) := by
  ldp_walk [] [CC.PTree.gss] [width,mtag]

theorem tagEnv_mrt_tag (le : CC.TempEnv) (cell : CC.Block) :
    (tagEnv le cell).get ___a64_mrt_tag__4 = some (.Vint 1) := CC.PTree.gss _ _ _

private theorem enterSeq (a b : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure (.Ssequence a b) k e le memory)
      (.State procedure a (.Kseq b k) e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem skipSeq (a : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure .Sskip (.Kseq a k) e le memory)
      (.State procedure a k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

/-- The temporaries when the first value's source switch is reached. -/
noncomputable def headEnv (reached : CC.TempEnv) (cell : CC.Block) : CC.TempEnv :=
  srcEnv (tagEnv (reached.set ___a64_mrt_off__4 (.Vlong (0#64))) cell)

/-- From the statements after the second read: the first value's tag offset (0),
its tag-1 read of register 19 through the tag table and the ABI-context source
reach the source switch. -/
theorem head (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (table cell : CC.Block) (k : CC.Cont)
    (tableBinding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (.Vptr cell 0))
    (tag : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint 1))
    (width : le.get ___a64_l_width__6 = some (.Vint 8)) :
    ∃ n reached, InternalRun ge n (.State procedure afterSecond k e le memory)
      (.State procedure switch (.Kseq setTag (loopCont k)) e (headEnv reached cell) memory) ∧
      reached.get ___a64_l_width__6 = some (.Vint 8) ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 ∧
      reached.get ___a64_pm_v0__1 = le.get ___a64_pm_v0__1 ∧
      reached.get ___a64_pm_v1__1 = le.get ___a64_pm_v1__1 := by
  obtain ⟨n1,r1⟩ := enter e le memory k
  obtain ⟨n2,reached,r2,off,fw,fs,fh,fv0,fv1⟩ := addr_run e le memory (.Kseq afterAddr (loopCont k))
  have widthR : reached.get ___a64_l_width__6 = some (.Vint 8) := fw.trans width
  obtain ⟨n3,r3⟩ := off_run e reached memory (.Kseq afterOff (loopCont k)) off
  obtain ⟨n4,r4⟩ := tag_run e (reached.set ___a64_mrt_off__4 (.Vlong (0#64))) memory table cell
    (.Kseq afterTag (loopCont k)) tableBinding slot tag
  have widthT : (tagEnv (reached.set ___a64_mrt_off__4 (.Vlong (0#64))) cell).get ___a64_l_width__6 = some (.Vint 8) := by
    simp only [tagEnv]
    rw [CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel),
      CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel),
      CC.PTree.gso _ _ _ _ (by decide +kernel)]
    exact widthR
  obtain ⟨n5,r5⟩ := src_run e (tagEnv (reached.set ___a64_mrt_off__4 (.Vlong (0#64))) cell) memory
    (.Kseq afterSrc (loopCont k)) widthT (tagEnv_mrt_tag _ _)
  refine ⟨n1 + n2 + 1 + 1 + n3 + 1 + 1 + n4 + 1 + 1 + n5 + 1 + 1, reached, ?_, widthR, fs, fh, fv0, fv1⟩
  have c1 := r1.trans r2
  have c2 := c1.trans (skipSeq afterAddr _ e reached memory)
  have c3 := c2.trans (enterSeq offAdd afterOff _ e reached memory)
  have c4 := c3.trans r3
  have c5 := c4.trans (skipSeq afterOff _ e _ memory)
  have c6 := c5.trans (enterSeq tagLoop afterTag _ e _ memory)
  have c7 := c6.trans r4
  have c8 := c7.trans (skipSeq afterTag _ e _ memory)
  have c9 := c8.trans (enterSeq srcLoop afterSrc _ e _ memory)
  have c10 := c9.trans r5
  have c11 := c10.trans (skipSeq afterSrc _ e _ memory)
  exact c11.trans (enterSeq switch setTag _ e _ memory)

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtHead
