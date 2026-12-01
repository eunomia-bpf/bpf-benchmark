import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpFirstRead

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSecondHead
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpComponent
open Arm64CiliumCallerConfigLdpReadHead (rest)

private structure Parts where
  setV1 : CC.Stmt
  afterV1 : CC.Stmt
  ifSecond : CC.Stmt
  afterSecond : CC.Stmt
  secLoop : CC.Stmt
  body : CC.Stmt
  mbo : CC.Stmt
  setOff : CC.Stmt
  tagLoop : CC.Stmt
  srcLoop : CC.Stmt
  prep : CC.Stmt
  route : CC.Stmt
  setV0 : CC.Stmt
  xdp : CC.Stmt
  elseRoute : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label20 second read changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(rest)) none
    let a ← peel original ``CC.Stmt.Ssequence 2
    let b ← peel a[1]! ``CC.Stmt.Ssequence 2
    let c ← peel b[0]! ``CC.Stmt.Sifthenelse 3
    let loop ← peel c[1]! ``CC.Stmt.Sloop 2
    let b1 ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let r2 ← peel b1[1]! ``CC.Stmt.Ssequence 2
    let r3 ← peel r2[1]! ``CC.Stmt.Ssequence 2
    let r4 ← peel r3[1]! ``CC.Stmt.Ssequence 2
    let r5 ← peel r4[1]! ``CC.Stmt.Ssequence 2
    let r6 ← peel r5[0]! ``CC.Stmt.Ssequence 2
    let route ← peel r6[1]! ``CC.Stmt.Sifthenelse 3
    let xdpLoop ← peel route[1]! ``CC.Stmt.Sloop 2
    Lean.Elab.Tactic.closeMainGoal `actual_ldp_second_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[a[0]!,a[1]!,b[0]!,b[1]!,c[1]!,loop[0]!,b1[0]!,r2[0]!,r3[0]!,r4[0]!,r6[0]!,r6[1]!,r5[1]!,xdpLoop[0]!,route[2]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_ldp_second_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def setV1 : CC.Stmt := by run_tac cache (← `(parts.setV1))
noncomputable def afterV1 : CC.Stmt := by run_tac cache (← `(parts.afterV1))
noncomputable def ifSecond : CC.Stmt := by run_tac cache (← `(parts.ifSecond))
noncomputable def afterSecond : CC.Stmt := by run_tac cache (← `(parts.afterSecond))
noncomputable def secLoop : CC.Stmt := by run_tac cache (← `(parts.secLoop))
noncomputable def body : CC.Stmt := by run_tac cache (← `(parts.body))
noncomputable def mbo : CC.Stmt := by run_tac cache (← `(parts.mbo))
noncomputable def setOff : CC.Stmt := by run_tac cache (← `(parts.setOff))
noncomputable def tagLoop : CC.Stmt := by run_tac cache (← `(parts.tagLoop))
noncomputable def srcLoop : CC.Stmt := by run_tac cache (← `(parts.srcLoop))
noncomputable def prep : CC.Stmt := by run_tac cache (← `(parts.prep))
noncomputable def route : CC.Stmt := by run_tac cache (← `(parts.route))
noncomputable def setV0 : CC.Stmt := by run_tac cache (← `(parts.setV0))
noncomputable def xdp : CC.Stmt := by run_tac cache (← `(parts.xdp))
noncomputable def elseRoute : CC.Stmt := by run_tac cache (← `(parts.elseRoute))

theorem source : rest = .Ssequence setV1 afterV1 ∧ afterV1 = .Ssequence ifSecond afterSecond ∧
    ifSecond = .Sifthenelse (.Ebinop .Ogt (.Etempvar ___a64_pm_slots__1 CC.tuint) (.Econst_int (CC.Integers.Int.repr 1) CC.tuint) CC.tint) secLoop .Sskip ∧
    secLoop = .Sloop body .Sbreak ∧
    body = .Ssequence mbo (.Ssequence setOff (.Ssequence tagLoop (.Ssequence srcLoop
      (.Ssequence (.Ssequence prep route) setV0)))) ∧
    route = .Sifthenelse (.Etempvar _t'1028 CC.tint) (.Sloop xdp .Sbreak) elseRoute := ⟨rfl,rfl,rfl,rfl,rfl,rfl⟩

noncomputable def afterTag : CC.Stmt := .Ssequence srcLoop (.Ssequence (.Ssequence prep route) setV0)
noncomputable def afterOff : CC.Stmt := .Ssequence tagLoop afterTag
noncomputable def afterMbo : CC.Stmt := .Ssequence setOff afterOff
/-- The continuation of the second MEM_READ_INTO loop body. -/
noncomputable def loopCont (k : CC.Cont) : CC.Cont := .Kloop1 body .Sbreak (.Kseq afterSecond k)

theorem body_source : body = .Ssequence mbo afterMbo := rfl

/-- The second read is selected (two slots): after the first value slot is
cleared, the loop of the second MEM_READ_INTO enters its address offset. -/
theorem enter (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (slots : le.get ___a64_pm_slots__1 = some (.Vint 2)) :
    ∃ n, InternalRun ge n (.State procedure rest k e le memory)
      (.State procedure mbo (.Kseq afterMbo (loopCont k)) e (le.set ___a64_pm_v1__1 (.Vlong (0#64))) memory) := by
  ldp_walk [] [] [slots]

/-- The address-offset computation of the second read (index absent, immediate 0)
sets the memory offset to 0 and keeps the width, load flag, slot count and high offset. -/
theorem mbo_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ count reached, InternalRun ge count (.State procedure mbo k e le memory)
      (.State procedure .Sskip k e reached memory) ∧
      reached.get ___a64_memory_off__5 = some (CC.Val.Vlong (0#64)) ∧
      reached.get ___a64_l_width__6 = le.get ___a64_l_width__6 ∧
      reached.get ___a64_pm_load__1 = le.get ___a64_pm_load__1 ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 ∧
      reached.get ___a64_pm_v0__1 = le.get ___a64_pm_v0__1 := by ldp_component

/-- Adding the high-half offset (8) to the memory offset 0 gives 8. -/
theorem setOff_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (off : le.get ___a64_memory_off__5 = some (.Vlong (0#64)))
    (hi : le.get ___a64_pm_hi__1 = some (.Vint 8)) :
    ∃ n, InternalRun ge n (.State procedure setOff k e le memory)
      (.State procedure .Sskip k e (le.set ___a64_memory_off__5 (.Vlong (8#64))) memory) := by
  ldp_walk [] [] [off,hi]

private theorem pointer_value (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (CC.Val.Vptr cell 0))
    (le : CC.TempEnv) (reg : le.get ___a64_l_reg__148 = some (CC.Val.Vlong 19)) :
    CC.doEvalExpr ge e le memory (.Ederef
  (.Ebinop .Oadd (.Evar ___a64_tag_cells (CC.tarray (CC.tptr CC.tuchar) 31))
    (.Ecast (.Etempvar ___a64_l_reg__148 CC.tulong) CC.tuchar) (CC.tptr (CC.tptr CC.tuchar))) (CC.tptr CC.tuchar)) = some (CC.Val.Vptr cell 0) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,reg]
  change CC.Mem.load .Mint64 memory table 152 = _
  exact slot
private theorem tag_value (e : CC.Env) (memory : CC.Mem) (cell : CC.Block)
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (CC.Val.Vint 1))
    (le : CC.TempEnv) (read : le.get _t'13303 = some (CC.Val.Vptr cell 0)) :
    CC.doEvalExpr ge e le memory (.Ederef (.Etempvar _t'13303 (CC.tptr CC.tuchar)) CC.tuchar) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,read]
  exact stored

private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 19) CC.tuint) CC.tulong) = some (CC.Val.Vlong 19) := rfl

/-- Register 19 (tag 1) read through the tag table sets the memory tag. -/
noncomputable def tagEnv (le : CC.TempEnv) (cell : CC.Block) : CC.TempEnv :=
  let a := (le.set ___a64_l_reg__148 (.Vlong 19)).set _t'13303 (.Vptr cell 0)
  let b := ((a.set _t'13304 (.Vint 1)).set _t'988 (.Vint 1)).set _t'988 (.Vint 1)
  b.set ___a64_memory_tag__5 (.Vint 1)

/-- Register 19 reads its tag 1 through the tag table. -/
theorem tag_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (table cell : CC.Block) (k : CC.Cont)
    (tableBinding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (.Vptr cell 0))
    (tag : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint 1)) :
    ∃ n, InternalRun ge n (.State procedure tagLoop k e le memory)
      (.State procedure .Sskip k e (tagEnv le cell) memory) := by
  ldp_walk [] [CC.PTree.gss,reg_value,
      pointer_value e memory table cell tableBinding slot,
      tag_value e memory cell tag] []

theorem tagEnv_memory_tag (le : CC.TempEnv) (cell : CC.Block) :
    (tagEnv le cell).get ___a64_memory_tag__5 = some (.Vint 1) := CC.PTree.gss _ _ _
theorem tagEnv_frame (le : CC.TempEnv) (cell : CC.Block) (id : CC.Ident)
    (a : id ≠ ___a64_l_reg__148) (b : id ≠ _t'13303) (c : id ≠ _t'13304) (d : id ≠ _t'988)
    (f : id ≠ ___a64_memory_tag__5) : (tagEnv le cell).get id = le.get id := by
  simp only [tagEnv,CC.PTree.gso _ _ _ _ f.symm,CC.PTree.gso _ _ _ _ d.symm,CC.PTree.gso _ _ _ _ c.symm,
    CC.PTree.gso _ _ _ _ b.symm,CC.PTree.gso _ _ _ _ a.symm]

noncomputable def srcEnv (le : CC.TempEnv) : CC.TempEnv :=
  (((le.set _t'991 (.Vint 0)).set _t'990 (.Vint 1)).set ___kprog_a64_md_src__5 (.Vint 1)).set ___a64_memory_source__5 (.Vint 1)

/-- The data source of the first read is the ABI context (source 1) for tag 1 and width 8. -/
theorem src_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (width : le.get ___a64_l_width__6 = some (.Vint 8))
    (mtag : le.get ___a64_memory_tag__5 = some (.Vint 1)) :
    ∃ n, InternalRun ge n (.State procedure srcLoop k e le memory)
      (.State procedure .Sskip k e (srcEnv le) memory) := by
  ldp_walk [] [CC.PTree.gss] [width,mtag]

noncomputable def routeEnv (le : CC.TempEnv) : CC.TempEnv :=
  (le.set _t'13302 (.Vint 1)).set _t'1028 (.Vint 1)

private theorem xdp_value (e : CC.Env) (memory : CC.Mem) (block : CC.Block)
    (binding : e.get ___a64_sim_is_xdp = some (block,CC.tuchar))
    (read : CC.Mem.load .Mint8unsigned memory block 0 = some (CC.Val.Vint 1)) (le : CC.TempEnv) :
    CC.doEvalExpr ge e le memory (.Evar ___a64_sim_is_xdp CC.tuchar) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true]
  exact read

/-- Under an XDP program the memory tag 1 selects the XDP context read. -/
theorem route_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (xdpBlock : CC.Block) (k : CC.Cont)
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdpBlock,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned memory xdpBlock 0 = some (.Vint 1))
    (mtag : le.get ___a64_memory_tag__5 = some (.Vint 1)) :
    ∃ n, InternalRun ge n (.State procedure (.Ssequence (.Ssequence prep route) setV0) k e le memory)
      (.State procedure xdp (.Kloop1 xdp .Sbreak (.Kseq setV0 k)) e (routeEnv le) memory) := by
  ldp_walk [] [CC.PTree.gss,xdp_value e memory xdpBlock xdpBinding xdpRead] [mtag]

private theorem enterSeq (a b : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure (.Ssequence a b) k e le memory)
      (.State procedure a (.Kseq b k) e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem skipSeq (a : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure .Sskip (.Kseq a k) e le memory)
      (.State procedure a k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

/-- The final temporaries of the first read up to its XDP context access. -/
noncomputable def headEnv (reached : CC.TempEnv) (cell : CC.Block) : CC.TempEnv :=
  routeEnv (srcEnv (tagEnv (reached.set ___a64_memory_off__5 (.Vlong (8#64))) cell))

/-- Two slots, high offset 8 and width 8: the second read's address offset (0 plus
the high offset 8), its tag-1 read of register 19 through the tag table, the
ABI-context source and the XDP route reach the XDP context access. -/
theorem head (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (table cell xdpBlock : CC.Block) (k : CC.Cont)
    (tableBinding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (.Vptr cell 0))
    (tag : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint 1))
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdpBlock,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned memory xdpBlock 0 = some (.Vint 1))
    (slots : le.get ___a64_pm_slots__1 = some (.Vint 2))
    (hi : le.get ___a64_pm_hi__1 = some (.Vint 8))
    (width : le.get ___a64_l_width__6 = some (.Vint 8)) :
    ∃ n reached, InternalRun ge n
      (.State procedure rest k e le memory)
      (.State procedure xdp (.Kloop1 xdp .Sbreak (.Kseq setV0 (loopCont k))) e (headEnv reached cell) memory) ∧
      reached.get ___a64_l_width__6 = some (.Vint 8) ∧
      reached.get ___a64_pm_v0__1 = le.get ___a64_pm_v0__1 ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 := by
  obtain ⟨n1,r1⟩ := enter e le memory k slots
  obtain ⟨n2,reached,r2,off,fw,fl,fs,fh,fv0⟩ := mbo_run e (le.set ___a64_pm_v1__1 (.Vlong (0#64))) memory (.Kseq afterMbo (loopCont k))
  have widthR : reached.get ___a64_l_width__6 = some (.Vint 8) := by
    rw [fw,CC.PTree.gso _ _ _ _ (by decide +kernel)]; exact width
  have hiR : reached.get ___a64_pm_hi__1 = some (.Vint 8) := by
    rw [fh,CC.PTree.gso _ _ _ _ (by decide +kernel)]; exact hi
  obtain ⟨n3,r3⟩ := setOff_run e reached memory (.Kseq afterOff (loopCont k)) off hiR
  obtain ⟨n4,r4⟩ := tag_run e (reached.set ___a64_memory_off__5 (.Vlong (8#64))) memory table cell
    (.Kseq afterTag (loopCont k)) tableBinding slot tag
  have widthT : (tagEnv (reached.set ___a64_memory_off__5 (.Vlong (8#64))) cell).get ___a64_l_width__6 = some (.Vint 8) := by
    rw [tagEnv_frame _ _ _ (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)]
    rw [CC.PTree.gso _ _ _ _ (by decide +kernel)]
    exact widthR
  obtain ⟨n5,r5⟩ := src_run e (tagEnv (reached.set ___a64_memory_off__5 (.Vlong (8#64))) cell) memory
    (.Kseq (.Ssequence (.Ssequence prep route) setV0) (loopCont k)) widthT (tagEnv_memory_tag _ _)
  have mtagS : (srcEnv (tagEnv (reached.set ___a64_memory_off__5 (.Vlong (8#64))) cell)).get ___a64_memory_tag__5 =
      some (.Vint 1) := by
    simp only [srcEnv]
    rw [CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel),
      CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel)]
    exact tagEnv_memory_tag _ _
  obtain ⟨n6,r6⟩ := route_run e (srcEnv (tagEnv (reached.set ___a64_memory_off__5 (.Vlong (8#64))) cell)) memory
    xdpBlock (loopCont k) xdpBinding xdpRead mtagS
  refine ⟨n1 + n2 + 1 + 1 + n3 + 1 + 1 + n4 + 1 + 1 + n5 + 1 + n6, reached, ?_, widthR, ?_, ?_, ?_⟩
  rotate_left
  · rw [fv0,CC.PTree.gso _ _ _ _ (by decide +kernel)]
  · rw [fs,CC.PTree.gso _ _ _ _ (by decide +kernel)]
  · rw [fh,CC.PTree.gso _ _ _ _ (by decide +kernel)]
  rotate_right 3
  have c1 := r1.trans r2
  have c2 := c1.trans (skipSeq afterMbo _ e reached memory)
  have c3 := c2.trans (enterSeq setOff afterOff _ e reached memory)
  have c4 := c3.trans r3
  have c5 := c4.trans (skipSeq afterOff _ e _ memory)
  have c6 := c5.trans (enterSeq tagLoop afterTag _ e _ memory)
  have c7 := c6.trans r4
  have c8 := c7.trans (skipSeq afterTag _ e _ memory)
  have c9 := c8.trans (enterSeq srcLoop _ _ e _ memory)
  have c10 := c9.trans r5
  have c11 := c10.trans (skipSeq _ _ e _ memory)
  exact c11.trans r6

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSecondHead
