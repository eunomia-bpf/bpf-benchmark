import KProgFormal.ClightRefinement.Arm64CiliumCallerADRPMOVGOTFragment

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigBytePrefix
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  widthCall : CC.Stmt
  setWidth : CC.Stmt
  main : CC.Stmt
  checks : CC.Stmt
  mainBody : CC.Stmt
  faultBody : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label14 byte-load prefix changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerGOTSource.rest)) none
    let source ← peel original ``CC.Stmt.Ssequence 2
    let label ← peel source[0]! ``CC.Stmt.Slabel 2
    let loop ← peel label[1]! ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let width ← peel body[0]! ``CC.Stmt.Ssequence 2
    let main ← peel body[1]! ``CC.Stmt.Sloop 2
    let mainBody ← peel main[0]! ``CC.Stmt.Ssequence 2
    let fault ← peel mainBody[0]! ``CC.Stmt.Sloop 2
    let faultBody ← peel fault[0]! ``CC.Stmt.Ssequence 2
    let faultRest ← peel faultBody[1]! ``CC.Stmt.Ssequence 2
    let choice ← peel faultRest[0]! ``CC.Stmt.Sifthenelse 3
    let tagGroup ← peel choice[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_byte_prefix_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[width[0]!,width[1]!,body[1]!,tagGroup[1]!,main[0]!,fault[0]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_byte_prefix_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def widthCall : CC.Stmt := by run_tac cache (← `(parts.widthCall))
private noncomputable def setWidth : CC.Stmt := by run_tac cache (← `(parts.setWidth))
noncomputable def main : CC.Stmt := by run_tac cache (← `(parts.main))
noncomputable def checks : CC.Stmt := by run_tac cache (← `(parts.checks))
private noncomputable def mainBody : CC.Stmt := by run_tac cache (← `(parts.mainBody))
private noncomputable def faultBody : CC.Stmt := by run_tac cache (← `(parts.faultBody))
private noncomputable def body : CC.Stmt := .Ssequence (.Ssequence widthCall setWidth) main
private noncomputable def rest : CC.Stmt := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerGOTSource.rest)) none
    let source ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    Lean.Elab.Tactic.closeMainGoal `actual_byte_rest source.getAppArgs[1]!

theorem source : Arm64CiliumCallerGOTSource.rest =
    .Ssequence (.Slabel _arm64_l_14 (.Sloop body .Sbreak)) rest := rfl
noncomputable def continuation (k : CC.Cont) : CC.Cont := .Kloop1 body .Sbreak (.Kseq rest k)
noncomputable def checkContinuation (k : CC.Cont) : CC.Cont :=
  .Kseq (.Sset ___a64_load_fault (.Etempvar ___a64_fault_result__1 CC.tint))
    (.Kloop1 faultBody .Sbreak (.Kseq (by
      run_tac do
        let original ← Lean.Elab.Term.elabTerm (← `(mainBody)) none
        let source ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
        Lean.Elab.Tactic.closeMainGoal `actual_byte_main_tail source.getAppArgs[1]!)
      (.Kloop1 mainBody .Sbreak (continuation k))))
private noncomputable def widthCont (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'607) procedure e le (.Kseq setWidth (.Kseq main (continuation k)))
noncomputable def widthEnv (le : CC.TempEnv) : CC.TempEnv :=
  (le.set _t'607 (CC.Val.Vint (1#32))).set ___a64_l_width__4 (CC.Val.Vint (1#32))
noncomputable def resultEnv (le : CC.TempEnv) (cell : CC.Block) : CC.TempEnv :=
  let a := (widthEnv le).set ___a64_fault_result__1 (CC.Val.Vint 0)
  let b := a.set ___a64_l_reg__78 (CC.Val.Vlong 8)
  let c := b.set _t'13609 (CC.Val.Vptr cell 0)
  let d := c.set _t'13610 (CC.Val.Vint 6)
  let f := d.set _t'608 (CC.Val.Vint 6)
  (f.set _t'608 (CC.Val.Vint 6)).set ___a64_fault_tag__1 (CC.Val.Vint 6)

private theorem width_absent : _arm64_width_effective ∉ CC.varNames procedure.fn_vars := by decide +kernel
private theorem unshadowed {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) : e.get _arm64_width_effective = none := by
  cases entered with
  | intro _ _ _ allocated _ =>
    simpa only [CC.emptyEnv,CC.PTree.gempty] using CC.allocVariables_env_other allocated width_absent

/-- Actual width1 caller setup, helper entry/return and local cast, on the SAME heap. -/
theorem width {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 16 (.State procedure Arm64CiliumCallerGOTSource.rest k e le memory)
      (.State procedure main (continuation k) e (widthEnv le) memory) := by
  obtain ⟨b,symbol,found⟩ := Arm64CiliumCallerLinkedMOVProgram.width_lookup
  have ready : InternalRun ge 6 (.State procedure Arm64CiliumCallerGOTSource.rest k e le memory)
      (.Callstate (.Internal f_arm64_width_effective) [.Vint 1] (widthCont e le k) memory) := by
    rw [source]
    run_tac do
      for _ in [:5] do
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
        Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
        Lean.Elab.Tactic.evalTactic (← `(tactic| rfl))
    obtain hidden := unshadowed entered
    refine InternalRun.step (mid := .Callstate (.Internal f_arm64_width_effective)
      [CC.Val.Vint 1] (widthCont e le k) memory) trivial ?_ (.refl _)
    unfold widthCont
    apply CC.Step.call (tyargs := [CC.tuchar]) (tyres := CC.tuchar) (cconv := CC.cc_default) (vf := .Vptr b 0)
    · rfl
    · apply CC.doEvalExpr_sound
      simp only [widthCall,CC.doEvalExpr,CC.lvalOfVar,hidden,symbol]
      rfl
    · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ rfl
    · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
    · rfl
  have helper : InternalRun ge 6
      (.Callstate (.Internal f_arm64_width_effective) [CC.Val.Vint 1] (widthCont e le k) memory)
      (.Returnstate (CC.Val.Vint 1) (widthCont e le k) memory) := by
    have empty : (CC.PTree.empty : CC.Env).elements = [] := rfl
    have ids : _code ≠ _t'1 := by decide +kernel
    apply internalRun_of_steps
    all_goals
      simp [empty,ids,widthCont,CC.callCont,steps,InternalPath,InternalState,CC.doStep,CC.doFunctionEntry2,
        f_arm64_width_effective,CC.listNorepet,CC.varNames,CC.listDisjoint,CC.doAllocVariables,
        CC.bindParameterTemps,CC.createUndefTemps,CC.doEvalExpr,CC.typeof,CC.typeconv,
        CC.removeAttributes,CC.tattr,CC.tuchar,CC.tuint,CC.tint,
        CC.Cop.semBinaryOperation,CC.Cop.semCmp,CC.Cop.classifyCmp,
        CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,
        CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,
        CC.Cop.boolVal,CC.Cop.classifyBool,CC.Val.ofBool,
        CC.Integers.Int.cmpu,CC.Integers.MI.cmpu,CC.Integers.Int.eq,CC.Integers.MI.eq,
        CC.Integers.Int.zero,CC.Integers.Int.one,CC.Integers.MI.zero,CC.Integers.MI.one,
        CC.Integers.Int.repr,CC.Integers.MI.repr,CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,
        CC.Eapp,CC.E0,CC.Val.Vtrue,CC.Val.Vfalse,CC.blocksOfEnv,CC.emptyEnv,CC.Mem.freeList]
  have leave : InternalRun ge 4 (.Returnstate (CC.Val.Vint 1) (widthCont e le k) memory)
      (.State procedure main (continuation k) e (widthEnv le) memory) := by
    run_tac do
      for _ in [:4] do
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
        Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
        Lean.Elab.Tactic.evalTactic (← `(tactic| simp only [setWidth,CC.doStep,CC.doEvalExpr,CC.setOpttemp,CC.PTree.gss] <;> rfl))
      Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))
  exact ready.trans (helper.trans leave)

private noncomputable abbrev pointerExpr : CC.Expr := .Ederef
  (.Ebinop .Oadd (.Evar ___a64_tag_cells (CC.tarray (CC.tptr CC.tuchar) 31))
    (.Ecast (.Etempvar ___a64_l_reg__78 CC.tulong) CC.tuchar) (CC.tptr (CC.tptr CC.tuchar))) (CC.tptr CC.tuchar)
private noncomputable abbrev tagExpr : CC.Expr := .Ederef (.Etempvar _t'13609 (CC.tptr CC.tuchar)) CC.tuchar
private theorem pointer_value (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (CC.Val.Vptr cell 0))
    (le : CC.TempEnv) (reg : le.get ___a64_l_reg__78 = some (CC.Val.Vlong 8)) :
    CC.doEvalExpr ge e le memory pointerExpr = some (CC.Val.Vptr cell 0) := by
  simp only [pointerExpr,CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,reg]
  change CC.Mem.load .Mint64 memory table 64 = _
  exact slot
private theorem tag_value (e : CC.Env) (memory : CC.Mem) (cell : CC.Block)
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (CC.Val.Vint 6))
    (le : CC.TempEnv) (read : le.get _t'13609 = some (CC.Val.Vptr cell 0)) :
    CC.doEvalExpr ge e le memory tagExpr = some (CC.Val.Vint 6) := by
  simp only [tagExpr,CC.doEvalExpr,read]
  exact stored

private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 8) CC.tuint) CC.tulong) = some (CC.Val.Vlong 8) := rfl
private theorem eq_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__78 = some (CC.Val.Vlong 8)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar ___a64_l_reg__78 CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint) = some (CC.Val.Vint 0) := by
  simp only [CC.doEvalExpr,read]
  rfl
private theorem lt_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__78 = some (CC.Val.Vlong 8)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Olt (.Etempvar ___a64_l_reg__78 CC.tulong)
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
    InternalRun ge 31 (.State procedure main (continuation k) e (widthEnv le) memory)
      (.State procedure checks (checkContinuation k) e (resultEnv le cell) memory) := by
  run_tac do
    for _ in [:31] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic|
        simp only [s_trusted_arm64_arm64_sim_xdp_592,CC.doStep,reg_value,eq_value,lt_value,temp_value,cast_byte,cast_uint,cast_tag,binop_type,temp_type,
          (bools $(Lean.mkIdent `memory)).1,(bools $(Lean.mkIdent `memory)).2,
          pointer_value $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `table) $(Lean.mkIdent `cell) $(Lean.mkIdent `binding) $(Lean.mkIdent `slot),
          tag_value $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `cell) $(Lean.mkIdent `stored),CC.PTree.gss,CC.PTree.gso,ite_true,ite_false,Bool.false_eq_true] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

/-- Full original label14 prefix through its inline tag read, on the reached heap. -/
theorem execute {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (CC.Val.Vptr cell 0))
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (CC.Val.Vint 6))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 47 (.State procedure Arm64CiliumCallerGOTSource.rest k e le memory)
      (.State procedure checks (checkContinuation k) e (resultEnv le cell) memory) :=
  (width entered le memory k).trans (tag_read e memory table cell binding slot stored le k)

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigBytePrefix
