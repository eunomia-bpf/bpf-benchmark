import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpXdpPointer
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContextCall
import KProgFormal.ClightRefinement.Arm64CiliumCallerXDPField

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpXdpCall
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpComponent
open Arm64CiliumCallerConfigLdpXdpPointer
open Arm64CiliumCallerConfigLdpReadHead (xdp)

private structure Parts where
  thenBranch : CC.Stmt
  elseLoop : CC.Stmt
  choiceIf : CC.Stmt
  widthIf : CC.Stmt
  callLoop : CC.Stmt
  callBody : CC.Stmt
  callStmt : CC.Stmt
  setValue : CC.Stmt
  restChoice : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label20 XDP call changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(finalIf)) none
    let a ← peel original ``CC.Stmt.Sifthenelse 3
    let t ← peel a[1]! ``CC.Stmt.Ssequence 2
    let c ← peel t[0]! ``CC.Stmt.Sifthenelse 3
    let l ← peel c[1]! ``CC.Stmt.Sloop 2
    let b ← peel l[0]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_ldp_xdp_call_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[a[1]!,a[2]!,t[0]!,t[1]!,c[1]!,l[0]!,b[0]!,b[1]!,c[2]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_ldp_xdp_call_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def thenBranch : CC.Stmt := by run_tac cache (← `(parts.thenBranch))
noncomputable def elseLoop : CC.Stmt := by run_tac cache (← `(parts.elseLoop))
noncomputable def choiceIf : CC.Stmt := by run_tac cache (← `(parts.choiceIf))
noncomputable def widthIf : CC.Stmt := by run_tac cache (← `(parts.widthIf))
noncomputable def callLoop : CC.Stmt := by run_tac cache (← `(parts.callLoop))
noncomputable def callBody : CC.Stmt := by run_tac cache (← `(parts.callBody))
noncomputable def callStmt : CC.Stmt := by run_tac cache (← `(parts.callStmt))
noncomputable def restChoice : CC.Stmt := by run_tac cache (← `(parts.restChoice))
noncomputable def setValue : CC.Stmt := by run_tac cache (← `(parts.setValue))

theorem source : finalIf = .Sifthenelse (.Etempvar _t'944 CC.tint) thenBranch elseLoop ∧
    thenBranch = .Ssequence choiceIf widthIf ∧
    choiceIf = .Sifthenelse (.Ebinop .Olt (.Etempvar ___a64_xdp_off__4 CC.tlong) (.Econst_int (CC.Integers.Int.repr 8) CC.tint) CC.tint)
      callLoop restChoice ∧
    callLoop = .Sloop callBody .Sbreak ∧ callBody = .Ssequence callStmt setValue := ⟨rfl,rfl,rfl,rfl,rfl⟩

private theorem helper_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (hb ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (binding : e.get ___a64_sim_helper_ctx = some (hb,CC.tptr CC.tvoid))
    (read : CC.Mem.load .Mint64 memory hb 0 = some (.Vptr ctx ofs)) :
    CC.doEvalExpr ge e le memory (.Evar ___a64_sim_helper_ctx (CC.tptr CC.tvoid)) = some (.Vptr ctx ofs) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,CC.doDerefLoc,CC.accessMode,CC.Mem.loadv,CC.Mptr,CC.Archi.ptr64]
  exact read

private theorem offset_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (ptr : le.get ___a64_xdp_pointer__4 = some (.Vptr ctx ofs))
    (origin : le.get _t'13350 = some (.Vptr ctx ofs))
    (extra : le.get ___a64_memory_off__4 = some (.Vlong (0#64))) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oadd ((CC.Expr.Ebinop CC.Binop.Osub
      ((CC.Expr.Etempvar ___a64_xdp_pointer__4 (CC.tptr CC.tvoid)).Ecast (CC.tptr CC.tuchar))
      ((CC.Expr.Etempvar _t'13350 (CC.tptr CC.tvoid)).Ecast (CC.tptr CC.tuchar)) CC.tlong).Ecast CC.tlong)
      (.Etempvar ___a64_memory_off__4 CC.tlong) CC.tlong) = some (.Vlong (0#64)) := by
  have oneByte : (1 : Int) ≤ CC.Integers.MI.modulus 64 / 2 - 1 := by decide +kernel
  have hsub : CC.Integers.Ptrofs.sub ofs ofs = (0 : CC.Integers.Ptrofs) := BitVec.sub_self ofs
  simp [CC.doEvalExpr,ptr,origin,extra,
    CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.semBinaryOperation,CC.Cop.semSub,CC.Cop.classifySub,
    CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,
    CC.typeof,CC.typeconv,CC.removeAttributes,CC.tptr,CC.tvoid,CC.tuchar,CC.tlong,CC.tattr,
    CC.sizeof,CC.Archi.ptr64,CC.Val.Vptrofs,hsub,
    CC.Integers.Ptrofs.repr,CC.Integers.Int64.add,CC.Integers.MI.sub,CC.Integers.MI.repr,
    CC.Integers.MI.divs,CC.Integers.MI.add,CC.Integers.Ptrofs.max_signed,
    CC.Integers.MI.max_signed,CC.Integers.MI.half_modulus,CC.Archi.ptrWordsize,oneByte]
  simp [CC.Integers.Ptrofs.to_int64]

private theorem pointerEnv_ptr (le : CC.TempEnv) (cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs) :
    (pointerEnv le cell ctx ofs).get ___a64_xdp_pointer__4 = some (.Vptr ctx ofs) := CC.PTree.gss _ _ _
private theorem pointerEnv_off (le : CC.TempEnv) (cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (moff : le.get ___a64_memory_off__4 = some (.Vlong (0#64))) :
    (pointerEnv le cell ctx ofs).get ___a64_memory_off__4 = some (.Vlong (0#64)) := by
  simp only [pointerEnv]
  rw [CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel),
    CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel)]
  exact moff
private theorem pointerEnv_width (le : CC.TempEnv) (cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (width : le.get ___a64_l_width__6 = some (.Vint (8#32))) :
    (pointerEnv le cell ctx ofs).get ___a64_l_width__6 = some (.Vint (8#32)) := by
  simp only [pointerEnv]
  rw [CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel),
    CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel)]
  exact width
private theorem offset_value' (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (moff : le.get ___a64_memory_off__4 = some (.Vlong (0#64))) :
    CC.doEvalExpr ge e ((pointerEnv le cell ctx ofs).set _t'13350 (.Vptr ctx ofs)) memory (.Ebinop .Oadd ((CC.Expr.Ebinop CC.Binop.Osub
      ((CC.Expr.Etempvar ___a64_xdp_pointer__4 (CC.tptr CC.tvoid)).Ecast (CC.tptr CC.tuchar))
      ((CC.Expr.Etempvar _t'13350 (CC.tptr CC.tvoid)).Ecast (CC.tptr CC.tuchar)) CC.tlong).Ecast CC.tlong)
      (.Etempvar ___a64_memory_off__4 CC.tlong) CC.tlong) = some (.Vlong (0#64)) := by
  apply offset_value
  · rw [CC.PTree.gso _ _ _ _ (by decide +kernel)]; exact pointerEnv_ptr _ _ _ _
  · exact CC.PTree.gss _ _ _
  · rw [CC.PTree.gso _ _ _ _ (by decide +kernel)]; exact pointerEnv_off _ _ _ _ moff

private theorem ge0 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_xdp_off__4 = some (.Vlong (0#64))) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oge (.Etempvar ___a64_xdp_off__4 CC.tlong)
      (.Econst_int (CC.Integers.Int.repr 0) CC.tint) CC.tint) = some (.Vint (1#32)) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem lt24 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_xdp_off__4 = some (.Vlong (0#64))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Ebinop .Olt (.Etempvar ___a64_xdp_off__4 CC.tlong)
      (.Econst_int (CC.Integers.Int.repr 24) CC.tint) CC.tint) CC.tbool) = some (.Vint (1#32)) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem lt8 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_xdp_off__4 = some (.Vlong (0#64))) :
    CC.doEvalExpr ge e le memory (.Ebinop .Olt (.Etempvar ___a64_xdp_off__4 CC.tlong)
      (.Econst_int (CC.Integers.Int.repr 8) CC.tint) CC.tint) = some (.Vint (1#32)) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem fits (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_xdp_off__4 = some (.Vlong (0#64)))
    (width : le.get ___a64_l_width__6 = some (.Vint (8#32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Ebinop .Ole (.Ebinop .Oadd (.Ebinop .Oand (.Etempvar ___a64_xdp_off__4 CC.tlong)
      (.Econst_int (CC.Integers.Int.repr 7) CC.tint) CC.tlong) (.Etempvar ___a64_l_width__6 CC.tuchar) CC.tlong)
      (.Econst_int (CC.Integers.Int.repr 8) CC.tint) CC.tint) CC.tbool) = some (.Vint (1#32)) := by
  simp only [CC.doEvalExpr,read,width]; rfl

/-- The temporaries of the first read once its XDP offset is 0: helper context,
offset, context pointer, and the two guard results. -/
noncomputable def callEnv (le : CC.TempEnv) (cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs) : CC.TempEnv :=
  ((((((pointerEnv le cell ctx ofs).set _t'13350 (.Vptr ctx ofs)).set ___a64_xdp_off__4 (.Vlong (0#64))).set
    ___a64_xdp_ctx__4 (.Vptr ctx ofs)).set _t'943 (.Vint (1#32))).set _t'944 (.Vint (1#32)))

/-- The XDP offset (pointer minus helper context, plus memory offset 0) is 0, both
range guards hold for width 8, and the original first branch reaches the context
pointer call statement `_kprog_c_context_pointer(ctx,0,0)`. -/
theorem reach (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (hb cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (k : CC.Cont)
    (helperBinding : e.get ___a64_sim_helper_ctx = some (hb,CC.tptr CC.tvoid))
    (helperRead : CC.Mem.load .Mint64 memory hb 0 = some (.Vptr ctx ofs))
    (moff : le.get ___a64_memory_off__4 = some (.Vlong (0#64)))
    (width : le.get ___a64_l_width__6 = some (.Vint (8#32))) :
    ∃ n, InternalRun ge n (.State procedure afterPtr k e (pointerEnv le cell ctx ofs) memory)
      (.State procedure callStmt (.Kseq setValue (.Kloop1 callBody .Sbreak (.Kseq widthIf (.Kseq memSet k))))
        e (callEnv le cell ctx ofs) memory) := by
  ldp_walk [] [CC.PTree.gss,helper_value e _ memory hb ctx ofs helperBinding helperRead,offset_value' e le memory cell ctx ofs moff]
    [pointerEnv_off le cell ctx ofs moff,pointerEnv_width le cell ctx ofs width]

private theorem callEnv_ctx (le : CC.TempEnv) (cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs) :
    (callEnv le cell ctx ofs).get ___a64_xdp_ctx__4 = some (.Vptr ctx ofs) := by
  simp only [callEnv]
  rw [CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel)]
  exact CC.PTree.gss _ _ _

/-- The original adapter call `_kprog_c_context_pointer(ctx,0,0)` of the first read. -/
theorem call_ready (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (k : CC.Cont)
    (unshadowed : e.get _kprog_c_context_pointer = none) :
    InternalRun ge 1
      (.State procedure callStmt (.Kseq setValue (.Kloop1 callBody .Sbreak (.Kseq widthIf (.Kseq memSet k))))
        e (callEnv le cell ctx ofs) m)
      (.Callstate Arm64CiliumCallerContext.callee [.Vptr ctx ofs,.Vint (0#32),.Vint (0#32)]
        (.Kcall (some _t'938) procedure e (callEnv le cell ctx ofs)
          (.Kseq setValue (.Kloop1 callBody .Sbreak (.Kseq widthIf (.Kseq memSet k))))) m) := by
  obtain ⟨b,symbol,found⟩ := Arm64CiliumCallerMOVContextCall.callee_lookup
  have fn : CC.doEvalExpr ge e (callEnv le cell ctx ofs) m
      (.Evar _kprog_c_context_pointer Arm64CiliumCallerContext.functionType) = some (.Vptr b 0) := by
    simp only [CC.doEvalExpr,CC.lvalOfVar,unshadowed,symbol]
    rfl
  have args : CC.doEvalExprlist ge e (callEnv le cell ctx ofs) m
      [.Etempvar ___a64_xdp_ctx__4 (CC.tptr (.Tstruct _xdp_md CC.noattr)),.Econst_int (CC.Integers.Int.repr 0) CC.tuint,
        .Econst_long (CC.Integers.Int64.repr 0) CC.tulong]
      Arm64CiliumCallerContext.argTypes = some [.Vptr ctx ofs,.Vint (0#32),.Vint (0#32)] := by
    simp only [CC.doEvalExprlist,CC.doEvalExpr,callEnv_ctx,Arm64CiliumCallerContext.argTypes,Arm64CiliumCallerContext.pointerType]
    rfl
  have callable : CC.Genv.findFunct ge.genv_genv (.Vptr b 0) = some Arm64CiliumCallerContext.callee := by
    simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,
      CC.Integers.MI.eq,CC.Integers.MI.zero] using found
  refine .step (by trivial) ?_ (.refl _)
  apply CC.Step.call
  · rfl
  · exact CC.doEvalExpr_sound _ _ _ _ _ _ fn
  · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ args
  · exact callable
  · rfl

/-- The temporaries after the call returned the context data pointer `result`. -/
noncomputable def resultEnv (le : CC.TempEnv) (cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (result : CC.Block) (resultOfs : CC.Integers.Ptrofs) : CC.TempEnv :=
  (((callEnv le cell ctx ofs).set _t'938 (.Vptr result resultOfs)).set ___a64_xdp_value__4 (.Vptr result resultOfs)).set
    ___a64_memory_value__4 (.Vptr result resultOfs)

private theorem callEnv_width (le : CC.TempEnv) (cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (width : le.get ___a64_l_width__6 = some (.Vint (8#32))) :
    (callEnv le cell ctx ofs).get ___a64_l_width__6 = some (.Vint (8#32)) := by
  simp only [callEnv]
  rw [CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel),
    CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel)]
  exact pointerEnv_width _ _ _ _ width

/-- After the call returns pointer `result`, the 64-bit read keeps it through
both casts, skips the numeric-width adapter, ends the loop and copies it to the
memory value. -/
theorem finish (e : CC.Env) (le : CC.TempEnv) (supplied : CC.Mem) (cell ctx result : CC.Block)
    (ofs resultOfs : CC.Integers.Ptrofs) (k : CC.Cont)
    (width : le.get ___a64_l_width__6 = some (.Vint (8#32))) :
    ∃ n, InternalRun ge n
      (.Returnstate (.Vptr result resultOfs)
        (.Kcall (some _t'938) procedure e (callEnv le cell ctx ofs)
          (.Kseq setValue (.Kloop1 callBody .Sbreak (.Kseq widthIf (.Kseq memSet k))))) supplied)
      (.State procedure .Sskip k e (resultEnv le cell ctx ofs result resultOfs) supplied) := by
  have r0 : InternalRun ge 1 (.Returnstate (.Vptr result resultOfs)
        (.Kcall (some _t'938) procedure e (callEnv le cell ctx ofs)
          (.Kseq setValue (.Kloop1 callBody .Sbreak (.Kseq widthIf (.Kseq memSet k))))) supplied)
      (.State procedure .Sskip (.Kseq setValue (.Kloop1 callBody .Sbreak (.Kseq widthIf (.Kseq memSet k)))) e
        ((callEnv le cell ctx ofs).set _t'938 (.Vptr result resultOfs)) supplied) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  obtain ⟨n,r1⟩ : ∃ n, InternalRun ge n (.State procedure .Sskip (.Kseq setValue (.Kloop1 callBody .Sbreak (.Kseq widthIf (.Kseq memSet k)))) e
        ((callEnv le cell ctx ofs).set _t'938 (.Vptr result resultOfs)) supplied)
      (.State procedure .Sskip k e (resultEnv le cell ctx ofs result resultOfs) supplied) := by
    ldp_walk [resultEnv] [CC.PTree.gss] [callEnv_width le cell ctx ofs width]
  exact ⟨1+n,r0.trans r1⟩

private theorem enterSeq (a b : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure (.Ssequence a b) k e le memory)
      (.State procedure a (.Kseq b k) e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem skipSeq (a : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure .Sskip (.Kseq a k) e le memory)
      (.State procedure a k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

/-- The first read's whole XDP context access of register 19: pointer fetch,
offset 0, the guards, the context-pointer adapter call (the same dynamic
outcome and trace, the supplied heap), the pointer kept through the casts and
copied to the memory value. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory supplied : CC.Mem) (table cell ctx hb result : CC.Block)
    (ofs resultOfs : CC.Integers.Ptrofs) (k : CC.Cont) (trace : CC.Trace)
    (tableBinding : e.get ___a64_cells = some (table,CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (.Vptr cell 0))
    (stored : CC.Mem.load .Mint64 memory cell 0 = some (.Vptr ctx ofs))
    (helperBinding : e.get ___a64_sim_helper_ctx = some (hb,CC.tptr CC.tvoid))
    (helperRead : CC.Mem.load .Mint64 memory hb 0 = some (.Vptr ctx ofs))
    (moff : le.get ___a64_memory_off__4 = some (.Vlong (0#64)))
    (width : le.get ___a64_l_width__6 = some (.Vint (8#32)))
    (unshadowed : e.get _kprog_c_context_pointer = none)
    (outcome : CC.externalCall Arm64CiliumCallerContext.effect ge.genv_genv.toSenv
      [.Vptr ctx ofs,.Vint (0#32),.Vint (0#32)] memory trace (.Vptr result resultOfs) supplied) :
    CC.Star (CC.Step2 ge) (.State procedure xdp k e le memory) trace
      (.State procedure .Sskip k e (resultEnv le cell ctx ofs result resultOfs) supplied) := by
  obtain ⟨n1,r1⟩ := pointer_run e le memory table cell ctx ofs k tableBinding slot stored
  obtain ⟨n2,r2⟩ := reach e le memory hb cell ctx ofs k helperBinding helperRead moff width
  obtain ⟨n3,r3⟩ := finish e le supplied cell ctx result ofs resultOfs k width
  have toCall := ((enterSeq ptrLoop afterPtr k e le memory).trans r1 |>.trans (skipSeq afterPtr k e _ memory)).trans
    (r2.trans (call_ready e le memory cell ctx ofs k unshadowed))
  have external : CC.Star (CC.Step2 ge)
      (.Callstate Arm64CiliumCallerContext.callee [.Vptr ctx ofs,.Vint (0#32),.Vint (0#32)]
        (.Kcall (some _t'938) procedure e (callEnv le cell ctx ofs)
          (.Kseq setValue (.Kloop1 callBody .Sbreak (.Kseq widthIf (.Kseq memSet k))))) memory) trace
      (.Returnstate (.Vptr result resultOfs)
        (.Kcall (some _t'938) procedure e (callEnv le cell ctx ofs)
          (.Kseq setValue (.Kloop1 callBody .Sbreak (.Kseq widthIf (.Kseq memSet k))))) supplied) :=
    .step _ _ _ _ _ _ (.external_function _ _ _ _ _ _ _ _ _ _ outcome) (.refl _) (by simp [CC.E0,CC.Eapp])
  rw [Arm64CiliumCallerConfigLdpXdpPointer.source.1]
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using
    star_trans toCall.sound (star_trans external r3.sound)

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpXdpCall
