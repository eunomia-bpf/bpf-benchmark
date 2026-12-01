import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtTag

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtSecond
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpComponent
open Arm64CiliumCallerConfigLdpMrtHead (afterMrt)

private structure Parts where
  setT1 : CC.Stmt
  afterIf : CC.Stmt
  secLoop : CC.Stmt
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
      unless node.isAppOfArity ctor arity do throwError "actual label20 second value-tag statement changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(afterMrt)) none
    let a ← peel original ``CC.Stmt.Ssequence 2
    let r1 ← peel a[1]! ``CC.Stmt.Ssequence 2
    let c ← peel r1[0]! ``CC.Stmt.Sifthenelse 3
    let loop ← peel c[1]! ``CC.Stmt.Sloop 2
    let b1 ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let r2 ← peel b1[1]! ``CC.Stmt.Ssequence 2
    let r3 ← peel r2[1]! ``CC.Stmt.Ssequence 2
    let r4 ← peel r3[1]! ``CC.Stmt.Ssequence 2
    let r5 ← peel r4[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_ldp_second_tag_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[a[0]!,r1[1]!,c[1]!,loop[0]!,b1[0]!,r2[0]!,r3[0]!,r4[0]!,r5[0]!,r5[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_ldp_second_tag_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def setT1 : CC.Stmt := by run_tac cache (← `(parts.setT1))
noncomputable def afterIf : CC.Stmt := by run_tac cache (← `(parts.afterIf))
noncomputable def secLoop : CC.Stmt := by run_tac cache (← `(parts.secLoop))
noncomputable def body : CC.Stmt := by run_tac cache (← `(parts.body))
noncomputable def addr : CC.Stmt := by run_tac cache (← `(parts.addr))
noncomputable def offAdd : CC.Stmt := by run_tac cache (← `(parts.offAdd))
noncomputable def tagLoop : CC.Stmt := by run_tac cache (← `(parts.tagLoop))
noncomputable def srcLoop : CC.Stmt := by run_tac cache (← `(parts.srcLoop))
noncomputable def switch : CC.Stmt := by run_tac cache (← `(parts.switch))
noncomputable def setTag : CC.Stmt := by run_tac cache (← `(parts.setTag))

theorem source : body = .Ssequence addr (.Ssequence offAdd (.Ssequence tagLoop (.Ssequence srcLoop (.Ssequence switch setTag)))) := rfl

noncomputable def afterSrc : CC.Stmt := .Ssequence switch setTag
noncomputable def afterTag : CC.Stmt := .Ssequence srcLoop afterSrc
noncomputable def afterOff : CC.Stmt := .Ssequence tagLoop afterTag
noncomputable def afterAddr : CC.Stmt := .Ssequence offAdd afterOff
/-- The continuation of the loop of the second value's tag computation. -/
noncomputable def loopCont (k : CC.Cont) : CC.Cont := .Kloop1 body .Sbreak (.Kseq afterIf k)

/-- Two slots select the second value's tag computation: the second pair tag is
cleared and the loop enters its address offset. -/
theorem enter (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (slots : le.get ___a64_pm_slots__1 = some (.Vint 2)) :
    ∃ n, InternalRun ge n (.State procedure afterMrt k e le memory)
      (.State procedure addr (.Kseq afterAddr (loopCont k)) e (le.set ___a64_pm_t1__1 (.Vint 0)) memory) := by
  ldp_walk [] [] [slots]

/-- The address offset of the second value tag (index absent, immediate 0) sets the
tag offset to 0 and keeps the width, load flag, slot count, high offset and first tag. -/
theorem addr_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ count reached, InternalRun ge count (.State procedure addr k e le memory)
      (.State procedure .Sskip k e reached memory) ∧
      reached.get ___a64_mrt_off__5 = some (CC.Val.Vlong (0#64)) ∧
      reached.get ___a64_l_width__6 = le.get ___a64_l_width__6 ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 ∧
      reached.get ___a64_pm_t0__1 = le.get ___a64_pm_t0__1 ∧
      reached.get ___a64_pm_v0__1 = le.get ___a64_pm_v0__1 ∧
      reached.get ___a64_pm_v1__1 = le.get ___a64_pm_v1__1 ∧
      reached.get ___a64_pm_load__1 = le.get ___a64_pm_load__1 := by ldp_component

/-- Adding the high offset 8 to the tag offset 0 gives 8. -/
theorem off_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (off : le.get ___a64_mrt_off__5 = some (.Vlong (0#64)))
    (hi : le.get ___a64_pm_hi__1 = some (.Vint 8)) :
    ∃ n, InternalRun ge n (.State procedure offAdd k e le memory)
      (.State procedure .Sskip k e (le.set ___a64_mrt_off__5 (.Vlong (8#64))) memory) := by
  ldp_walk [] [] [off,hi]

private theorem pointer_value (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (CC.Val.Vptr cell 0))
    (le : CC.TempEnv) (reg : le.get ___a64_l_reg__163 = some (CC.Val.Vlong 19)) :
    CC.doEvalExpr ge e le memory (.Ederef
  (.Ebinop .Oadd (.Evar ___a64_tag_cells (CC.tarray (CC.tptr CC.tuchar) 31))
    (.Ecast (.Etempvar ___a64_l_reg__163 CC.tulong) CC.tuchar) (CC.tptr (CC.tptr CC.tuchar))) (CC.tptr CC.tuchar)) = some (CC.Val.Vptr cell 0) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,reg]
  change CC.Mem.load .Mint64 memory table 152 = _
  exact slot
private theorem tag_value (e : CC.Env) (memory : CC.Mem) (cell : CC.Block)
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (CC.Val.Vint 1))
    (le : CC.TempEnv) (read : le.get _t'13227 = some (CC.Val.Vptr cell 0)) :
    CC.doEvalExpr ge e le memory (.Ederef (.Etempvar _t'13227 (CC.tptr CC.tuchar)) CC.tuchar) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,read]
  exact stored
private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 19) CC.tuint) CC.tulong) = some (CC.Val.Vlong 19) := rfl

/-- The temporaries of the first value's tag read (register 19, tag 1). -/
noncomputable def tagEnv (le : CC.TempEnv) (cell : CC.Block) : CC.TempEnv :=
  let a := (le.set ___a64_l_reg__163 (.Vlong 19)).set _t'13227 (.Vptr cell 0)
  let b := ((a.set _t'13228 (.Vint 1)).set _t'1075 (.Vint 1)).set _t'1075 (.Vint 1)
  b.set ___a64_mrt_tag__5 (.Vint 1)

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
  (((le.set _t'1078 (.Vint 0)).set _t'1077 (.Vint 1)).set ___kprog_a64_md_tag__5 (.Vint 1)).set ___a64_mrt_src__5 (.Vint 1)

/-- Tag 1 with width 8 selects the ABI-context source of the value tag. -/
theorem src_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (width : le.get ___a64_l_width__6 = some (.Vint 8))
    (mtag : le.get ___a64_mrt_tag__5 = some (.Vint 1)) :
    ∃ n, InternalRun ge n (.State procedure srcLoop k e le memory)
      (.State procedure .Sskip k e (srcEnv le) memory) := by
  ldp_walk [] [CC.PTree.gss] [width,mtag]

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
private theorem cell_value (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_cells = some (table,CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (.Vptr cell 0))
    (le : CC.TempEnv) (reg : le.get ___a64_l_reg__165 = some (.Vlong 19)) :
    CC.doEvalExpr ge e le memory (.Ederef
  (.Ebinop .Oadd (.Evar ___a64_cells (CC.tarray (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (.Ecast (.Etempvar ___a64_l_reg__165 CC.tulong) CC.tuchar)
    (CC.tptr (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr))))
  (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr))) = some (CC.Val.Vptr cell 0) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,reg]
  change CC.Mem.load .Mint64 memory table 152 = _
  exact slot
private theorem ptr_value (e : CC.Env) (memory : CC.Mem) (cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (stored : CC.Mem.load .Mint64 memory cell 0 = some (.Vptr ctx ofs))
    (le : CC.TempEnv) (read : le.get _t'13217 = some (.Vptr cell 0)) :
    CC.doEvalExpr ge e le memory (.Efield (.Ederef (.Etempvar _t'13217 (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)))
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



private structure SwParts where
  arg : CC.Expr
  labels2 : CC.LStmts
  case1 : CC.Stmt
  setKind : CC.Stmt
  ifKind : CC.Stmt
  setCtx : CC.Stmt
  context : CC.Stmt
  abi : CC.Stmt
private noncomputable def swParts : SwParts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label20 value-tag switch changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(switch)) none
    let sw ← peel original ``CC.Stmt.Sswitch 2
    let l0 ← peel sw[1]! ``CC.LStmts.LScons 3
    let l1 ← peel l0[2]! ``CC.LStmts.LScons 3
    let c1 ← peel l1[1]! ``CC.Stmt.Ssequence 2
    let aa ← peel c1[0]! ``CC.Stmt.Ssequence 2
    let ifk ← peel aa[1]! ``CC.Stmt.Sifthenelse 3
    let e ← peel ifk[2]! ``CC.Stmt.Ssequence 2
    let e2 ← peel e[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_ldp_switch_parts
      (← Lean.Meta.mkAppM ``SwParts.mk #[sw[0]!,l1[2]!,l1[1]!,aa[0]!,aa[1]!,e[0]!,e2[0]!,e2[1]!])
noncomputable def labels2 : CC.LStmts := by run_tac cache (← `(swParts.labels2))
noncomputable def case1 : CC.Stmt := by run_tac cache (← `(swParts.case1))
noncomputable def setKind : CC.Stmt := by run_tac cache (← `(swParts.setKind))
noncomputable def ifKind : CC.Stmt := by run_tac cache (← `(swParts.ifKind))
noncomputable def setCtx : CC.Stmt := by run_tac cache (← `(swParts.setCtx))
noncomputable def context : CC.Stmt := by run_tac cache (← `(swParts.context))
noncomputable def abi : CC.Stmt := by run_tac cache (← `(swParts.abi))
noncomputable def restSeq : CC.Stmt := CC.seqOfLabeledStatement labels2


theorem sw_source : case1 = .Ssequence (.Ssequence setKind ifKind) .Sbreak := rfl

/-- The source switch selects the ABI-context case (source 1); the ABI kind is
not 2, so the context offset is cleared and the context-pointer computation follows. -/
theorem sw_enter (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (abiB : CC.Block)
    (abiBinding : e.get ___a64_sim_abi_kind = some (abiB,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned memory abiB 0 = some (.Vint 0))
    (src : le.get ___a64_mrt_src__5 = some (.Vint 1)) :
    ∃ n, InternalRun ge n (.State procedure switch k e le memory)
      (.State procedure context (.Kseq abi (.Kseq .Sbreak (.Kseq restSeq (.Kswitch k)))) e
        ((le.set _t'13212 (.Vint 0)).set ___a64_mrt_context_off__5 (.Vlong (0#64))) memory) := by
  ldp_walk [] [CC.PTree.gss,local_byte e _ memory _ abiB _ abiBinding abiRead] [src]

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
      reached.get ___a64_mrt_context_off__5 = some (CC.Val.Vlong (0#64)) ∧
      reached.get ___a64_mrt_off__5 = le.get ___a64_mrt_off__5 ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 ∧
      reached.get ___a64_l_width__6 = le.get ___a64_l_width__6 ∧
      reached.get ___a64_pm_t0__1 = le.get ___a64_pm_t0__1 ∧
      reached.get ___a64_pm_v0__1 = le.get ___a64_pm_v0__1 ∧
      reached.get ___a64_pm_v1__1 = le.get ___a64_pm_v1__1 ∧
      reached.get ___a64_pm_load__1 = le.get ___a64_pm_load__1 := by
  ldp_component_with [CC.PTree.gss,reg_value,local_byte e _ memory _ xdpB _ xdpBinding xdpRead,
      cell_value e memory cellsTable regCell cellsBinding cellsSlot,
      ptr_value e memory regCell ctx ofs stored,helper_value e _ memory hb ctx ofs helperBinding helperRead]
    [CC.typeof,cast_pointer ctx ofs memory,difference_same ctx ofs memory]

/-- ABI kind 0 (XDP) with context offset 0 and tag offset 8: ABI offset 8 gives
the value tag 3 (the packet-end pointer). -/
theorem abi_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (abiB : CC.Block)
    (abiBinding : e.get ___a64_sim_abi_kind = some (abiB,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned memory abiB 0 = some (.Vint 0))
    (context : le.get ___a64_mrt_context_off__5 = some (.Vlong (0#64)))
    (off : le.get ___a64_mrt_off__5 = some (.Vlong (8#64))) :
    ∃ count reached, InternalRun ge count (.State procedure abi k e le memory)
      (.State procedure .Sskip k e reached memory) ∧
      reached.get ___a64_mrt_value_tag__5 = some (CC.Val.Vint 3) ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 ∧
      reached.get ___a64_l_width__6 = le.get ___a64_l_width__6 ∧
      reached.get ___a64_pm_t0__1 = le.get ___a64_pm_t0__1 ∧
      reached.get ___a64_pm_v0__1 = le.get ___a64_pm_v0__1 ∧
      reached.get ___a64_pm_v1__1 = le.get ___a64_pm_v1__1 ∧
      reached.get ___a64_pm_load__1 = le.get ___a64_pm_load__1 := by
  ldp_component_with [CC.PTree.gss,local_byte e _ memory _ abiB _ abiBinding abiRead] [context,off,CC.typeof]


end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtSecond
