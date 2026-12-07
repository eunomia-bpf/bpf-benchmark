import KProgFormal.ClightRefinement.X86RegisterWriteRspRelease

namespace KProgFormal.ClightRefinement.X86RegisterWriteRspReleaseShape

private def cachePart (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source (some (← Lean.Elab.Tactic.getMainTarget))
  Lean.Elab.Term.synthesizeSyntheticMVarsNoPostponing
  Lean.Elab.Tactic.closeMainGoal `actual_x86_release_loop_part
    (← Lean.Meta.withTransparency .all (Lean.Meta.whnf (← Lean.instantiateMVars term)))

private noncomputable def wrapper : CC.Stmt := by
  run_tac cachePart (← `(match X86RegisterWriteRspRelease.increasing with
    | .Ssequence wrapper _ => wrapper | _ => .Sskip))
private noncomputable def wrapperBody : CC.Stmt := by
  run_tac cachePart (← `(match wrapper with | .Sloop body _ => body | _ => .Sskip))
private noncomputable def frame : CC.Stmt := by
  run_tac cachePart (← `(match X86RegisterWriteRspRelease.increasing with
    | .Ssequence _ frame => frame | _ => .Sskip))

/-- The exported release wrapper precedes the original frame-value call. -/
theorem source : X86RegisterWriteRspRelease.increasing =
    .Ssequence (.Sloop wrapperBody .Sbreak) frame := rfl

private noncomputable def setMem : CC.Stmt := by
  run_tac cachePart (← `(match wrapperBody with | .Ssequence first _ => first | _ => .Sskip))
private noncomputable def setOld : CC.Stmt := by
  run_tac cachePart (← `(match wrapperBody with
    | .Ssequence _ (.Ssequence first _) => first | _ => .Sskip))
private noncomputable def setNew : CC.Stmt := by
  run_tac cachePart (← `(match wrapperBody with
    | .Ssequence _ (.Ssequence _ (.Ssequence first _)) => first | _ => .Sskip))
private noncomputable def test : CC.Expr := by
  run_tac cachePart (← `(match wrapperBody with
    | .Ssequence _ (.Ssequence _ (.Ssequence _ (.Sifthenelse test _ _))) => test
    | _ => .Econst_int 0 CC.tint))

/-- The wrapper assigns its stack pointer and bounds before selecting the inner loop. -/
theorem wrapper_source : wrapperBody =
    .Ssequence setMem (.Ssequence setOld (.Ssequence setNew
      (.Sifthenelse test X86_program_profile_bpf.s_x86_sim_inline_arm_ALU_REG_122 .Sskip))) := rfl

/-- Entry to the wrapper body precedes its native stack-header read. -/
theorem enter_wrapper (ge : CC.CGenv) (function : CC.Function) (e : CC.Env)
    (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem) :
    InternalRun ge 2
      (.State function X86RegisterWriteRspRelease.increasing k e le memory)
      (.State function wrapperBody (.Kloop1 wrapperBody .Sbreak (.Kseq frame k)) e le memory) := by
  rw [source]
  apply internalRun_of_steps
  all_goals simp only [steps, InternalPath, InternalState, CC.doStep, CC.Eapp, CC.E0, List.nil_append, true_and]

private structure Parts where
  initial : CC.Stmt
  body : CC.Stmt
  advance : CC.Stmt

private noncomputable def parts : Parts :=
  match X86_program_profile_bpf.s_x86_sim_inline_arm_ALU_REG_122 with
  | .Ssequence initial (.Sloop body advance) => ⟨initial, body, advance⟩
  | _ => ⟨.Sskip, .Sskip, .Sskip⟩

private noncomputable def initial : CC.Stmt := by run_tac cachePart (← `(parts.initial))
private noncomputable def body : CC.Stmt := by run_tac cachePart (← `(parts.body))
private noncomputable def advance : CC.Stmt := by run_tac cachePart (← `(parts.advance))
private noncomputable def guard : CC.Stmt := by
  run_tac cachePart (← `(match body with | .Ssequence guard _ => guard | _ => .Sskip))
private noncomputable def offset : CC.Stmt := by
  run_tac cachePart (← `(match body with | .Ssequence _ (.Ssequence offset _) => offset | _ => .Sskip))
noncomputable def iteration : CC.Stmt := by
  run_tac cachePart (← `(match body with | .Ssequence _ (.Ssequence _ iteration) => iteration | _ => .Sskip))

/-- The selected inner fragment initializes the counted release loop. -/
theorem inner_source : X86_program_profile_bpf.s_x86_sim_inline_arm_ALU_REG_122 =
    .Ssequence initial (.Sloop body advance) := rfl

private theorem body_source : body = .Ssequence guard (.Ssequence offset iteration) := rfl

noncomputable def loopContinuation (k : CC.Cont) : CC.Cont := .Kloop1 body advance k

noncomputable def temps (le : CC.TempEnv) : CC.TempEnv :=
  (le.set X86_program_profile_bpf.___x86_release_i__5 (.Vint (0#32))).set
    X86_program_profile_bpf.___x86_release_off__5 (.Vlong (0#64 - 48#64))

/-- Actual initialization, unsigned0<48 guard and signed offset calculation
reach the first unchanged word/byte release decision in ten source transitions.
No memory operation, provider call or final loop result is assumed. -/
theorem enter (ge : CC.CGenv) (function : CC.Function) (e : CC.Env)
    (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem) :
    InternalRun ge 10
      (.State function X86_program_profile_bpf.s_x86_sim_inline_arm_ALU_REG_122 k e le memory)
      (.State function iteration (loopContinuation k) e (temps le) memory) := by
  rw [inner_source]
  apply internalRun_of_steps
  all_goals simp +decide only [steps, InternalPath, InternalState, initial, body_source,
    guard, offset, temps, loopContinuation, CC.doStep, CC.doEvalExpr, CC.typeof,
    CC.PTree.gss, CC.PTree.gso, CC.Cop.semBinaryOperation, CC.Cop.semCmp,
    CC.Cop.classifyCmp, CC.Cop.semSub, CC.Cop.classifySub, CC.Cop.semBinarith,
    CC.Cop.classifyBinarith, CC.Cop.binarithType, CC.Cop.semCast, CC.Cop.classifyCast,
    CC.Cop.castIntInt, CC.Cop.castIntLong, CC.Cop.boolVal, CC.Cop.classifyBool, CC.typeconv,
    CC.removeAttributes, CC.tattr, CC.tint, CC.tuint, CC.tlong,
    CC.Integers.Int.cmpu, CC.Integers.MI.cmpu, CC.Integers.Int.ltu, CC.Integers.MI.ltu,
    CC.Integers.Int.repr, CC.Integers.Int64.repr, CC.Integers.MI.repr,
    CC.Integers.Int64.sub, CC.Integers.MI.sub, CC.Integers.Int.unsigned,
    CC.Integers.MI.unsigned, CC.Integers.Int.zero_ext, CC.Integers.MI.zero_ext,
    CC.Val.ofBool, CC.Val.Vtrue, CC.Val.Vfalse, CC.Eapp, CC.E0,
    List.nil_append, true_and, ite_true]
  all_goals rfl

end KProgFormal.ClightRefinement.X86RegisterWriteRspReleaseShape
