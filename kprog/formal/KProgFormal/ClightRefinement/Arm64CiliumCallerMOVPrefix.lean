import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMOVProgram
import KProgFormal.ClightRefinement.Arm64CiliumCallerWidthPrefix

set_option Elab.async false
set_option maxRecDepth 65536

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVPrefix
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

noncomputable def loop : CC.Stmt := by
  run_tac do
    let term ← Lean.Elab.Term.elabTerm (← `((CC.findLabel _arm64_l_c procedure.fn_body .Kstop).map Prod.fst)) none
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
    unless node.isAppOfArity ``Option.some 2 do throwError "original MOV label missing"
    Lean.Elab.Tactic.closeMainGoal `actual_mov_loop node.getAppArgs[1]!
private noncomputable def loopBody : CC.Stmt :=
  match loop with | .Sloop body _ => body | _ => .Sskip
private noncomputable def loopIncrement : CC.Stmt :=
  match loop with | .Sloop _ increment => increment | _ => .Sskip

private theorem loop_source : loop = .Sloop loopBody loopIncrement := rfl

/-- Locate the ORIGINAL inline MOV in the actual complete caller export. -/
theorem source : (CC.findLabel _arm64_l_c procedure.fn_body .Kstop).map Prod.fst = some loop := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

private structure Parts where
  pair : CC.Stmt
  width : CC.Stmt
  setWidth : CC.Stmt
  rest : CC.Stmt
  path : CC.Stmt
  branch : CC.Stmt
  yes : CC.Stmt
  readers : CC.Stmt
  pointer : CC.Stmt
  tag : CC.Stmt
  writer : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "original MOV source changed"
      pure node.getAppArgs
    let root ← peel (← Lean.Elab.Term.elabTerm (← `(loopBody)) none) ``CC.Stmt.Ssequence 2
    let pair ← peel root[0]! ``CC.Stmt.Ssequence 2
    let rest ← peel root[1]! ``CC.Stmt.Ssequence 2
    let branch ← peel rest[1]! ``CC.Stmt.Sifthenelse 3
    let yes ← peel branch[1]! ``CC.Stmt.Ssequence 2
    let readers ← peel yes[0]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_original_mov_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[root[0]!,pair[0]!,pair[1]!,root[1]!,rest[0]!,rest[1]!,branch[1]!,yes[0]!,readers[0]!,readers[1]!,yes[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_mov_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def pair : CC.Stmt := by run_tac cache (← `(parts.pair))
private noncomputable def width : CC.Stmt := by run_tac cache (← `(parts.width))
private noncomputable def setWidth : CC.Stmt := by run_tac cache (← `(parts.setWidth))
private noncomputable def rest : CC.Stmt := by run_tac cache (← `(parts.rest))
private noncomputable def path : CC.Stmt := by run_tac cache (← `(parts.path))
private noncomputable def branch : CC.Stmt := by run_tac cache (← `(parts.branch))
private noncomputable def yes : CC.Stmt := by run_tac cache (← `(parts.yes))
private noncomputable def readers : CC.Stmt := by run_tac cache (← `(parts.readers))
noncomputable def pointer : CC.Stmt := by run_tac cache (← `(parts.pointer))
private noncomputable def tag : CC.Stmt := by run_tac cache (← `(parts.tag))
private noncomputable def writer : CC.Stmt := by run_tac cache (← `(parts.writer))
private theorem body_source : loopBody = .Ssequence pair rest := rfl
private theorem pair_source : pair = .Ssequence width setWidth := rfl
private theorem rest_source : rest = .Ssequence path branch := rfl
private theorem yes_source : yes = .Ssequence readers writer := rfl
private theorem readers_source : readers = .Ssequence pointer tag := rfl

private noncomputable def outer (k : CC.Cont) : CC.Cont :=
  .Kloop1 loopBody loopIncrement k
private noncomputable def widthCont (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'620) procedure e le (.Kseq setWidth (.Kseq rest (outer k)))
private noncomputable def widthTemps (le : CC.TempEnv) : CC.TempEnv :=
  (le.set _t'620 (.Vint (8#32))).set ___a64_l_width__3 (.Vint (8#32))
private noncomputable def pathCont (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'624) procedure e (widthTemps le) (.Kseq branch (outer k))
noncomputable def temps (le : CC.TempEnv) : CC.TempEnv := (widthTemps le).set _t'624 (.Vlong 1)
noncomputable def continuation (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'621) procedure e (temps le) (.Kseq tag (.Kseq writer (outer k)))

private theorem unshadowed {world : CC.CGenv} {args : List CC.Val} {before allocated : CC.Mem}
    {e : CC.Env} {le : CC.TempEnv}
    (entered : CC.FunctionEntry2 world procedure args before e le allocated)
    (id : CC.Ident) (outside : id ∉ CC.varNames procedure.fn_vars) : e.get id = none := by
  cases entered with
  | intro vars params separate allocation bound =>
    simpa only [CC.emptyEnv,CC.PTree.gempty] using CC.allocVariables_env_other allocation outside

private theorem width_ready (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (lookup : ∃ b,CC.Genv.findSymbol world.genv_genv _arm64_width_effective = some b ∧
      CC.Genv.findFunctPtr world.genv_genv b = some (.Internal f_arm64_width_effective))
    (hidden : e.get _arm64_width_effective = none) :
    InternalRun world 4 (.State procedure loop k e le m)
      (.Callstate (.Internal f_arm64_width_effective) [.Vint (8#32)] (widthCont e le k) m) := by
  obtain ⟨b,symbol,found⟩ := lookup
  rw [loop_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [body_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [pair_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial ?_ (.refl _)
  unfold widthCont
  apply CC.Step.call (tyargs := [CC.tuchar]) (tyres := CC.tuchar) (cconv := CC.cc_default) (vf := .Vptr b 0)
  · rfl
  · apply CC.doEvalExpr_sound
    simp only [width,CC.doEvalExpr,CC.lvalOfVar,hidden,symbol]
    rfl
  · apply CC.doEvalExprlist_sound
    rfl
  · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
  · rfl

private theorem width_leave (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) :
    InternalRun world 4 (.Returnstate (.Vint (8#32)) (widthCont e le k) m)
      (.State procedure rest (outer k) e (widthTemps le) m) := by
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step (mid := .State procedure .Sskip (.Kseq rest (outer k)) e (widthTemps le) m)
    trivial (CC.doStep_sound _ _ _ _ ?_) ?_
  · simp only [setWidth,CC.doStep,CC.doEvalExpr,CC.setOpttemp,CC.PTree.gss,widthTemps]
    rfl
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

private theorem path_ready (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (lookup : ∃ b,CC.Genv.findSymbol world.genv_genv _kprog_arm64_mov_path = some b ∧
      CC.Genv.findFunctPtr world.genv_genv b = some (.Internal Arm64Numeric.f_kprog_arm64_mov_path))
    (hidden : e.get _kprog_arm64_mov_path = none) :
    InternalRun world 2 (.State procedure rest (outer k) e (widthTemps le) m)
      (.Callstate (.Internal Arm64Numeric.f_kprog_arm64_mov_path) [.Vlong 2,.Vlong 8] (pathCont e le k) m) := by
  obtain ⟨b,symbol,found⟩ := lookup
  rw [rest_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial ?_ (.refl _)
  unfold pathCont
  apply CC.Step.call (tyargs := [CC.tulong,CC.tulong]) (tyres := CC.tulong) (cconv := CC.cc_default) (vf := .Vptr b 0)
  · rfl
  · apply CC.doEvalExpr_sound
    simp only [path,CC.doEvalExpr,CC.lvalOfVar,hidden,symbol]
    rfl
  · apply CC.doEvalExprlist_sound
    simp only [path,CC.doEvalExprlist,CC.doEvalExpr,widthTemps,CC.PTree.gss]
    rfl
  · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
  · rfl

private theorem path_leave (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) :
    InternalRun world 5 (.Returnstate (.Vlong 1) (pathCont e le k) m)
      (.State procedure pointer (.Kseq tag (.Kseq writer (outer k))) e (temps le) m) := by
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step (mid := .State procedure yes (outer k) e (temps le) m)
    trivial (CC.doStep_sound _ _ _ _ ?_) ?_
  · simp only [branch,CC.doStep,CC.doEvalExpr,CC.setOpttemp,temps,CC.PTree.gss]
    rfl
  rw [yes_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [readers_source]
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

private theorem pointer_ready (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (entry : CC.Block)
    (lookup : ∃ b,CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_pointer = some b ∧
      CC.Genv.findFunctPtr world.genv_genv b = some (.Internal Arm64Program.f_kprog_arm64_program_pointer))
    (hidden : e.get _kprog_arm64_program_pointer = none)
    (header : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr)) :
    InternalRun world 1
      (.State procedure pointer (.Kseq tag (.Kseq writer (outer k))) e (temps le) m)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_pointer) [.Vptr entry 0,.Vlong 0]
        (continuation e le k) m) := by
  obtain ⟨b,symbol,found⟩ := lookup
  refine .step trivial ?_ (.refl _)
  unfold continuation
  apply CC.Step.call (tyargs := [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong])
    (tyres := CC.tptr CC.tvoid) (cconv := CC.cc_default) (vf := .Vptr b 0)
  · rfl
  · apply CC.doEvalExpr_sound
    simp only [pointer,CC.doEvalExpr,CC.lvalOfVar,hidden,symbol]
    rfl
  · apply CC.doEvalExprlist_sound
    simp only [pointer,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,header]
    rfl
  · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
  · rfl

private theorem width_absent : _arm64_width_effective ∉ CC.varNames procedure.fn_vars := by decide +kernel
private theorem path_absent : _kprog_arm64_mov_path ∉ CC.varNames procedure.fn_vars := by decide +kernel
private theorem pointer_absent : _kprog_arm64_program_pointer ∉ CC.varNames procedure.fn_vars := by decide +kernel

/-- The actual source MOV width/helper selection executes48 real transitions
and reaches its ORIGINAL R0 pointer reader. Both actual internal helpers run;
the current heap, original caller allocation and full continuation are kept. -/
theorem execute {args : List CC.Val} {before allocated : CC.Mem} {e : CC.Env} {entryTemps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args before e entryTemps allocated)
    (entry : CC.Block) (header : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) :
    InternalRun ge 48 (.State procedure loop k e le m)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_pointer) [.Vptr entry 0,.Vlong 0]
        (continuation e le k) m) := by
  have widthRun := width_ready ge e le m k Arm64CiliumCallerLinkedMOVProgram.width_lookup
    (unshadowed entered _ width_absent)
  have widthHelper := Arm64CiliumCallerWidthPrefix.helper_in ge m (widthCont e le k)
  have pathRun := path_ready ge e le m k Arm64CiliumCallerLinkedMOVProgram.mov_lookup
    (unshadowed entered _ path_absent)
  have pathHelper := Arm64CiliumCallerLinkedMOVProgram.selector m (pathCont e le k)
  exact (((((widthRun.trans widthHelper).trans (width_leave ge e le m k)).trans pathRun).trans pathHelper).trans
    (path_leave ge e le m k)).trans (pointer_ready ge e le m k entry
      Arm64CiliumCallerLinkedMOVProgram.pointer_lookup (unshadowed entered _ pointer_absent) header)

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVPrefix
