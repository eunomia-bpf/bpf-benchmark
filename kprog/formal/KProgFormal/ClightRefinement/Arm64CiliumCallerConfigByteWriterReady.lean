import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteResultTag

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteWriterReady
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private structure Parts where
  preserveLoop : CC.Stmt
  choice : CC.Stmt
  post : CC.Stmt
  cold : CC.Stmt
  call : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "original scalar writer selection changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigByteTagPrefix.writer)) none
    let outer ← peel original ``CC.Stmt.Ssequence 2
    let tail ← peel outer[1]! ``CC.Stmt.Ssequence 2
    let decision ← peel tail[0]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `original_scalar_writer_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[outer[0]!,tail[0]!,tail[1]!,decision[1]!,decision[2]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `original_scalar_writer_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def preserveLoop : CC.Stmt := by run_tac cache (← `(parts.preserveLoop))
noncomputable def choice : CC.Stmt := by run_tac cache (← `(parts.choice))
noncomputable def post : CC.Stmt := by run_tac cache (← `(parts.post))
noncomputable def cold : CC.Stmt := by run_tac cache (← `(parts.cold))
noncomputable def call : CC.Stmt := by run_tac cache (← `(parts.call))
private noncomputable def writerType : CC.Ty := .Tfunction
  [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tulong,CC.tuchar] CC.tvoid CC.cc_default
private noncomputable def entryExpr : CC.Expr := .Eaddrof
  (.Evar ___a64_entry (.Tstruct _kprog_arm64_entry CC.noattr)) (CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr))
theorem source : Arm64CiliumCallerConfigByteTagPrefix.writer =
    .Ssequence preserveLoop (.Ssequence choice post) ∧
    choice = .Sifthenelse (.Etempvar ___a64_load_preserve CC.tulong) cold call ∧
    call = .Scall none (.Evar _kprog_arm64_program_write writerType)
      [entryExpr,.Econst_int (9#32) CC.tuint,.Etempvar ___a64_load_value CC.tulong,
       .Etempvar ___a64_l_width__4 CC.tuchar] := ⟨rfl,rfl,rfl⟩

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  let a := le.set ___kprog_a64_lt_op (.Vlong (31#64))
  let b := a.set ___kprog_a64_lt_tag (.Vlong (0#64))
  let c := b.set ___kprog_a64_lt_width (.Vlong (1#64))
  let d := c.set ___kprog_a64_lt_preserve (.Vlong (0#64))
  let f := d.set _t'723 (.Vint (0#32))
  (f.set ___kprog_a64_lt_preserve (.Vlong (0#64))).set ___a64_load_preserve (.Vlong (0#64))
noncomputable def continuation (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall none procedure e (resultEnv le) (.Kseq post k)

private theorem op_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 31) CC.tuint) CC.tulong) =
      some (.Vlong (31#64)) := rfl
private theorem tag_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_load_tag = some (.Vint (0#32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar ___a64_load_tag CC.tuchar) CC.tulong) =
      some (.Vlong (0#64)) := by simp only [CC.doEvalExpr,read]; rfl
private theorem width_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_width__4 = some (.Vint (1#32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar ___a64_l_width__4 CC.tuchar) CC.tulong) =
      some (.Vlong (1#64)) := by simp only [CC.doEvalExpr,read]; rfl
private theorem zero_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 0) CC.tint) CC.tulong) =
      some (.Vlong (0#64)) := rfl
private theorem width_eq (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___kprog_a64_lt_width = some (.Vlong (1#64))) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar ___kprog_a64_lt_width CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 8) CC.tuint) CC.tint) = some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem bool_cast (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get _t'723 = some (.Vint (0#32))) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar _t'723 CC.tint) CC.tulong) =
      some (.Vlong (0#64)) := by simp only [CC.doEvalExpr,read]; rfl
private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident) (ty : CC.Ty) :
    CC.doEvalExpr ge e le memory (.Etempvar id ty) = le.get id := rfl
private theorem literal_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Econst_int (CC.Integers.Int.repr 0) CC.tint) = some (.Vint (0#32)) := rfl
private theorem bools (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (0#32)) CC.tint memory = some false ∧
    CC.Cop.boolVal (.Vlong (0#64)) CC.tulong memory = some false := ⟨rfl,rfl⟩

/-- Original op31 preservation logic, with the width-one and scalar-tag values
already derived by the actual read and metadata path. Cold branches stay intact. -/
theorem gate_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (tag : le.get ___a64_load_tag = some (.Vint (0#32)))
    (width : le.get ___a64_l_width__4 = some (.Vint (1#32))) :
    InternalRun ge 33 (.State procedure Arm64CiliumCallerConfigByteTagPrefix.writer k e le memory)
      (.State procedure call (.Kseq post k) e (resultEnv le) memory) := by
  let opEnv := le.set ___kprog_a64_lt_op (.Vlong (31#64))
  let tagEnv := opEnv.set ___kprog_a64_lt_tag (.Vlong (0#64))
  let widthEnv := tagEnv.set ___kprog_a64_lt_width (.Vlong (1#64))
  let initialEnv := widthEnv.set ___kprog_a64_lt_preserve (.Vlong (0#64))
  let boolEnv := initialEnv.set _t'723 (.Vint (0#32))
  have tagRead : opEnv.get ___a64_load_tag = some (.Vint (0#32)) := by
    simpa only [opEnv,CC.PTree.gso _ _ _ _ (by decide +kernel : ___kprog_a64_lt_op ≠ ___a64_load_tag)] using tag
  have widthRead : tagEnv.get ___a64_l_width__4 = some (.Vint (1#32)) := by
    simpa only [tagEnv,opEnv,
      CC.PTree.gso _ _ _ _ (by decide +kernel : ___kprog_a64_lt_tag ≠ ___a64_l_width__4),
      CC.PTree.gso _ _ _ _ (by decide +kernel : ___kprog_a64_lt_op ≠ ___a64_l_width__4)] using width
  have currentWidth : initialEnv.get ___kprog_a64_lt_width = some (.Vlong (1#64)) := by
    simp only [initialEnv,widthEnv,
      CC.PTree.gso _ _ _ _ (by decide +kernel : ___kprog_a64_lt_preserve ≠ ___kprog_a64_lt_width),CC.PTree.gss]
  have opRead : initialEnv.get ___kprog_a64_lt_op = some (.Vlong (31#64)) := by
    simp only [initialEnv,widthEnv,tagEnv,opEnv,
      CC.PTree.gso _ _ _ _ (by decide +kernel : ___kprog_a64_lt_preserve ≠ ___kprog_a64_lt_op),
      CC.PTree.gso _ _ _ _ (by decide +kernel : ___kprog_a64_lt_width ≠ ___kprog_a64_lt_op),
      CC.PTree.gso _ _ _ _ (by decide +kernel : ___kprog_a64_lt_tag ≠ ___kprog_a64_lt_op),CC.PTree.gss]
  simp only [initialEnv,widthEnv,tagEnv,opEnv] at opRead
  have currentBool : boolEnv.get _t'723 = some (.Vint (0#32)) := CC.PTree.gss _ _ _
  have tagEval := tag_value e opEnv memory tagRead
  have widthEval := width_value e tagEnv memory widthRead
  have widthEq := width_eq e initialEnv memory currentWidth
  have boolEval := bool_cast e boolEnv memory currentBool
  simp only [opEnv,tagEnv,widthEnv,initialEnv,boolEnv] at tagEval widthEval widthEq boolEval
  run_tac do
    for _ in [:33] do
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
        simp only [CC.doStep,op_value,($(Lean.mkIdent `tagEval)),($(Lean.mkIdent `widthEval)),zero_value,($(Lean.mkIdent `widthEq)),($(Lean.mkIdent `boolEval)),
          temp_value,literal_value,CC.typeof,($(Lean.mkIdent `opRead)),CC.PTree.gss,CC.PTree.gso,
          ($(Lean.mkIdent `tag)),($(Lean.mkIdent `width)),
          (bools $(Lean.mkIdent `memory)).1,(bools $(Lean.mkIdent `memory)).2,
          CC.Cop.semSwitchArg,CC.seqOfLabeledStatement,CC.selectSwitch,
          CC.selectSwitchCase,CC.selectSwitchDefault,ite_true,ite_false,Bool.false_eq_true] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

theorem frame (le : CC.TempEnv) :
    (resultEnv le).get ___a64_load_value = le.get ___a64_load_value ∧
    (resultEnv le).get ___a64_l_width__4 = le.get ___a64_l_width__4 := by
  constructor <;> simp (disch := decide +kernel) only [resultEnv,CC.PTree.gso]

private theorem callee_resolved :
    (CC.Genv.findSymbol ge.genv_genv _kprog_arm64_program_write).bind
      (CC.Genv.findFunctPtr ge.genv_genv) = some (.Internal Arm64Program.f_kprog_arm64_program_write) := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []
/-- Resolve the scalar writer in the actual current three-unit linked world. -/
theorem callee_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv _kprog_arm64_program_write = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal Arm64Program.f_kprog_arm64_program_write) :=
  Option.bind_eq_some_iff.mp callee_resolved
private theorem absent : _kprog_arm64_program_write ∉ CC.varNames procedure.fn_vars := by decide +kernel
private theorem unshadowed {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) : e.get _kprog_arm64_program_write = none := by
  cases entered with
  | intro _ _ _ allocated _ =>
    simpa only [CC.emptyEnv,CC.PTree.gempty] using CC.allocVariables_env_other allocated absent

/-- Reach the real scalar writer Callstate with its original four arguments. -/
theorem execute {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) (entry : CC.Block)
    (binding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (byte : BitVec 8)
    (tag : le.get ___a64_load_tag = some (.Vint (0#32)))
    (width : le.get ___a64_l_width__4 = some (.Vint (1#32)))
    (loaded : le.get ___a64_load_value = some (.Vlong (byte.setWidth 64))) :
    InternalRun ge 34 (.State procedure Arm64CiliumCallerConfigByteTagPrefix.writer k e le memory)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write)
        [.Vptr entry 0,.Vlong (9#64),.Vlong (byte.setWidth 64),.Vint (1#32)] (continuation e le k) memory) := by
  obtain ⟨b,symbol,found⟩ := callee_lookup
  have fn : CC.doEvalExpr ge e (resultEnv le) memory (.Evar _kprog_arm64_program_write writerType) = some (.Vptr b 0) := by
    simp only [CC.doEvalExpr,CC.lvalOfVar,unshadowed entered,symbol]; rfl
  have arguments : CC.doEvalExprlist ge e (resultEnv le) memory
      [entryExpr,.Econst_int (9#32) CC.tuint,.Etempvar ___a64_load_value CC.tulong,.Etempvar ___a64_l_width__4 CC.tuchar]
      [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tulong,CC.tuchar] =
      some [.Vptr entry 0,.Vlong (9#64),.Vlong (byte.setWidth 64),.Vint (1#32)] := by
    simp only [entryExpr,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,binding,
      (frame le).1,(frame le).2,loaded,width]
    rfl
  have ready : InternalRun ge 1 (.State procedure call (.Kseq post k) e (resultEnv le) memory)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write)
        [.Vptr entry 0,.Vlong (9#64),.Vlong (byte.setWidth 64),.Vint (1#32)] (continuation e le k) memory) := by
    apply InternalRun.step
    · trivial
    · rw [source.2.2]
      apply CC.Step.call
      · rfl
      · exact CC.doEvalExpr_sound _ _ _ _ _ _ fn
      · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ arguments
      · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
      · rfl
    · exact .refl _
  exact (gate_run e le memory k tag width).trans ready

/-- The accepted metadata result supplies tag0; its original environment supplies
both remaining live arguments, without assuming a complete writer execution. -/
theorem from_result {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) (entry : CC.Block)
    (binding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (le : CC.TempEnv) (cell : CC.Block) (memory : CC.Mem) (k : CC.Cont) (byte : BitVec 8)
    (width : le.get ___a64_l_width__4 = some (.Vint (1#32)))
    (loaded : le.get ___a64_load_value = some (.Vlong (byte.setWidth 64))) :
    InternalRun ge 34
      (.State procedure Arm64CiliumCallerConfigByteTagPrefix.writer k e (Arm64CiliumCallerConfigByteResultTag.resultEnv le cell) memory)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write)
        [.Vptr entry 0,.Vlong (9#64),.Vlong (byte.setWidth 64),.Vint (1#32)]
        (continuation e (Arm64CiliumCallerConfigByteResultTag.resultEnv le cell) k) memory) := by
  apply execute entered entry binding _ memory k byte (Arm64CiliumCallerConfigByteResultTag.value le cell)
  · exact (Arm64CiliumCallerConfigByteResultTag.frame le cell).2.trans width
  · exact (Arm64CiliumCallerConfigByteResultTag.frame le cell).1.trans loaded

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteWriterReady
