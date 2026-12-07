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

noncomputable def wrapperTemps (le : CC.TempEnv) (stack : CC.Block) (old next : BitVec 64) (base : CC.Integers.Ptrofs := 0) : CC.TempEnv :=
  (((le.set X86_program_profile_bpf.___x86_release_mem__5 (.Vptr stack base)).set
    X86_program_profile_bpf.___x86_release_old__5 (.Vlong old)).set
    X86_program_profile_bpf.___x86_release_new__5 (.Vlong next))

noncomputable def wrapperContinuation (k : CC.Cont) : CC.Cont :=
  .Kloop1 wrapperBody .Sbreak (.Kseq frame k)

/-- The actual wrapper reads the header and selects the inner release loop. -/
theorem select_inner (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (function : CC.Function) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont)
    (memory : CC.Mem) (bindingBlock stack : CC.Block) (old next : BitVec 64) (base : CC.Integers.Ptrofs := 0)
    (binding : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr bindingBlock 0))
    (header : CC.Mem.load CC.Mptr memory bindingBlock 8 = some (.Vptr stack base))
    (fromRead : le.get X86_program_profile_bpf.___x86_release_from__5 = some (.Vlong old))
    (toRead : le.get X86_program_profile_bpf.___x86_release_to__5 = some (.Vlong next))
    (increasing : CC.Integers.Int64.cmp .Cgt next old = true) :
    InternalRun ge 12
      (.State function X86RegisterWriteRspRelease.increasing k e le memory)
      (.State function X86_program_profile_bpf.s_x86_sim_inline_arm_ALU_REG_122
        (wrapperContinuation k) e (wrapperTemps le stack old next base) memory) := by
  have comparison : CC.Cop.semBinaryOperation ge.genv_cenv .Ogt (.Vlong next) CC.tlong
      (.Vlong old) CC.tlong memory = some (.Vint (1#32)) := by
    change some (CC.Val.ofBool (CC.Integers.Int64.cmp .Cgt next old)) = _
    rw [increasing]
    rfl
  have trueValue : CC.Cop.boolVal (.Vint (1#32)) CC.tint memory = some true := rfl
  dsimp only [CC.tint, CC.tlong] at comparison trueValue
  rw [source]
  apply internalRun_of_steps
  all_goals simp +decide [steps, InternalPath, InternalState, CC.doStep,
    wrapper_source, setMem, setOld, setNew, test, wrapperTemps, wrapperContinuation,
    CC.doEvalExpr, CC.doEvalLvalue, CC.doDerefLoc, CC.typeof, CC.accessMode, CC.Mem.loadv, CC.tptr, CC.tint, CC.tlong, CC.Integers.Ptrofs.unsigned, CC.Integers.MI.unsigned,
    binding, header, fromRead, toRead,
    CC.PTree.gss, CC.PTree.gso, comparison, trueValue, CC.Cop.semCast, CC.Cop.classifyCast,
    CC.Eapp, CC.E0, List.nil_append, true_and, ite_true]
  all_goals rw [X86RegisterReadValue.stack_address ge layout bindingBlock]
  all_goals simp +decide [header, CC.doStep, CC.doEvalExpr, CC.typeof, wrapperTemps, wrapperContinuation,
    CC.PTree.gss, CC.PTree.gso, fromRead, toRead, comparison, trueValue, CC.Eapp, CC.E0]
  all_goals rfl

/-- Header read, wrapper assignments and inner initialization compose in twenty-two steps. -/
theorem from_header (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (function : CC.Function) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont)
    (memory : CC.Mem) (bindingBlock stack : CC.Block) (old next : BitVec 64) (base : CC.Integers.Ptrofs := 0)
    (binding : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr bindingBlock 0))
    (header : CC.Mem.load CC.Mptr memory bindingBlock 8 = some (.Vptr stack base))
    (fromRead : le.get X86_program_profile_bpf.___x86_release_from__5 = some (.Vlong old))
    (toRead : le.get X86_program_profile_bpf.___x86_release_to__5 = some (.Vlong next))
    (increasing : CC.Integers.Int64.cmp .Cgt next old = true) :
    InternalRun ge 22
      (.State function X86RegisterWriteRspRelease.increasing k e le memory)
      (.State function iteration (loopContinuation (wrapperContinuation k)) e
        (temps (wrapperTemps le stack old next base)) memory) := by
  exact (select_inner ge layout function e le k memory bindingBlock stack old next base
    binding header fromRead toRead increasing).trans
    (enter ge function e (wrapperTemps le stack old next base) (wrapperContinuation k) memory)

/-- The original table frontier and constructed stack-header observation reach
    the same inner release decision with the wrapper's actual temporaries. -/
theorem from_table_with_header (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (function : CC.Function) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont)
    (memory : CC.Mem) (bindingBlock cellsBlock stack : CC.Block) (cellsOffset : CC.Integers.Ptrofs)
    (old next : BitVec 64) (base : CC.Integers.Ptrofs := 0)
    (binding : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr bindingBlock 0))
    (destination : le.get X86_program_profile_bpf._dst = some (.Vint (4#32)))
    (oldSp : le.get X86_program_profile_bpf.___x86_write_old_sp__5 = some (.Vlong old))
    (cells : CC.Mem.load CC.Mptr memory bindingBlock 0 = some (.Vptr cellsBlock cellsOffset))
    (header : CC.Mem.load CC.Mptr memory bindingBlock 8 = some (.Vptr stack base))
    (newSp : CC.Mem.load CC.Mptr memory cellsBlock
      (CC.Integers.Ptrofs.unsigned (cellsOffset + 64)) = some (.Vlong next))
    (increasing : CC.Integers.Int64.cmp .Cgt next old = true) :
    InternalRun ge 40
      (.State function .Sskip (X86ShiftWriteback.tableCont k) e le memory)
      (.State function iteration
        (loopContinuation (wrapperContinuation (X86RegisterWriteRspRelease.releaseContinuation k))) e
        (temps (wrapperTemps (X86RegisterWriteRspRelease.temps le cellsBlock cellsOffset old next)
          stack old next base)) memory) := by
  let ready := X86RegisterWriteRspRelease.temps le cellsBlock cellsOffset old next
  have bound : ready.get X86_program_profile_bpf.___x86_bind = some (.Vptr bindingBlock 0) := by
    simp +decide [ready, X86RegisterWriteRspRelease.temps, CC.PTree.gss, CC.PTree.gso, binding]
  have fromRead : ready.get X86_program_profile_bpf.___x86_release_from__5 = some (.Vlong old) := by
    simp +decide [ready, X86RegisterWriteRspRelease.temps, CC.PTree.gss, CC.PTree.gso]
  have toRead : ready.get X86_program_profile_bpf.___x86_release_to__5 = some (.Vlong next) := by
    simp only [ready, X86RegisterWriteRspRelease.temps, CC.PTree.gss]
  exact (X86RegisterWriteRspRelease.increasing_enter ge layout function e le k memory
    bindingBlock cellsBlock cellsOffset old next binding destination oldSp cells newSp increasing).trans
    (from_header ge layout function e ready (X86RegisterWriteRspRelease.releaseContinuation k)
      memory bindingBlock stack old next base bound header fromRead toRead increasing)

end KProgFormal.ClightRefinement.X86RegisterWriteRspReleaseShape
