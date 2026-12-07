import KProgFormal.ClightRefinement.X86RegisterWriteRspReleaseAdvance

namespace KProgFormal.ClightRefinement.X86CallFrameEntry

noncomputable def handler : CC.Function := X86_program_profile_bpf.f_x86_sim_inline_call_frame_values

private def cachePart (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source (some (← Lean.Elab.Tactic.getMainTarget))
  Lean.Elab.Term.synthesizeSyntheticMVarsNoPostponing
  Lean.Elab.Tactic.closeMainGoal `actual_x86_call_frame_entry_part
    (← Lean.Meta.withTransparency .all (Lean.Meta.whnf (← Lean.instantiateMVars term)))

private noncomputable def loopBody : CC.Stmt := by
  run_tac cachePart (← `(match handler.fn_body with | .Sloop body _ => body | _ => .Sskip))
private noncomputable def reads : CC.Stmt := by
  run_tac cachePart (← `(match loopBody with | .Ssequence reads _ => reads | _ => .Sskip))
noncomputable def afterSp : CC.Stmt := by
  run_tac cachePart (← `(match loopBody with | .Ssequence _ rest => rest | _ => .Sskip))

noncomputable def continuation (k : CC.Cont) : CC.Cont := .Kloop1 loopBody .Sbreak k

noncomputable def initialTemps (binding : CC.Val) : CC.TempEnv :=
  (CC.createUndefTemps handler.fn_temps).set X86_program_profile_bpf.___x86_bind binding

noncomputable def temps (le : CC.TempEnv) (cells : CC.Block) (base : CC.Integers.Ptrofs) (sp : BitVec 64) : CC.TempEnv :=
  ((le.set X86_program_profile_bpf._t'12 (.Vptr cells base)).set
    X86_program_profile_bpf._t'13 (.Vlong sp)).set X86_program_profile_bpf.___x86_sv_sp (.Vlong sp)

private theorem declarations : CC.listNorepet (CC.varNames handler.fn_vars) ∧
    CC.listNorepet (CC.varNames handler.fn_params) ∧
    CC.listDisjoint (CC.varNames handler.fn_params) (CC.varNames handler.fn_temps) := by decide +kernel

/-- The exported frame helper retains all six guarded metadata-clearing arms. -/
theorem source : handler.fn_body = .Sloop (.Ssequence reads afterSp) .Sbreak := rfl

/-- The original frame helper binds its sole argument and allocates no locals. -/
theorem entry (ge : CC.CGenv) (memory : CC.Mem) (binding : CC.Val) :
    CC.FunctionEntry2 ge handler [binding] memory CC.emptyEnv (initialTemps binding) memory :=
  .intro declarations.1 declarations.2.1 declarations.2.2 (.nil _ _) rfl

/-- Genuine table/raw-RSP reads and the original casts derive the SP used by
all six metadata guards. The entire initial heap is retained. -/
theorem prefix_run (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem)
    (binding cells : CC.Block) (base : CC.Integers.Ptrofs) (sp : BitVec 64)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (header : CC.Mem.load CC.Mptr memory binding 0 = some (.Vptr cells base))
    (stackPointer : CC.Mem.load CC.Mptr memory cells
      (CC.Integers.Ptrofs.unsigned (CC.Integers.Ptrofs.add base (64#64))) = some (.Vlong sp)) :
    InternalRun ge 10 (.State handler handler.fn_body k e le memory)
      (.State handler afterSp (continuation k) e (temps le cells base sp) memory) := by
  have cellsField : CC.lvalOfField ge
      (.Tstruct X86_program_profile_bpf._x86_sim_inline_bindings CC.noattr)
      X86_program_profile_bpf._cells (.Vptr binding (0#64)) = some (binding, (0#64), .Full) :=
    X86RegisterReadValue.table_address ge layout binding (0 : CC.Integers.Ptrofs)
  have valueField := X86RegisterReadValue.value_address ge layout cells (CC.Integers.Ptrofs.add base (64#64))
  have ptrField := X86RegisterReadValue.pointer_address ge layout cells (CC.Integers.Ptrofs.add base (64#64))
  have zero : CC.Integers.Ptrofs.unsigned (0#64) = 0 := rfl
  have stride : (16#64) * BitVec.ofInt 64 (CC.Integers.MI.signed (CC.Integers.Int.repr 4)) = (64#64) := rfl
  dsimp only [CC.Integers.Ptrofs.add, CC.Integers.MI.add] at valueField ptrField stackPointer
  rw [source]
  apply internalRun_of_steps
  all_goals simp +decide [steps, InternalPath, InternalState, reads, continuation, temps,
    CC.doStep, CC.doEvalExpr, CC.doEvalLvalue, CC.doDerefLoc, CC.typeof,
    CC.PTree.gss, CC.PTree.gso, bindingRead, cellsField, valueField, ptrField, stride,
    CC.accessMode, CC.Mem.loadv, header, stackPointer, zero,
    CC.Cop.semCast, CC.Cop.classifyCast, CC.Cop.semAdd, CC.Cop.classifyAdd,
    CC.Cop.semBinaryOperation, CC.Cop.semAddPtrInt, CC.Cop.ptrofsOfInt,
    CC.Cop.castIntInt, CC.Cop.castIntLong, CC.typeconv, CC.removeAttributes, CC.tattr,
    CC.tint, CC.tuint, CC.tlong, CC.tptr, CC.tvoid, CC.Archi.ptr64_eq,
    CC.sizeof, layout.cell, X86RegisterLayout.layout.2.2.2.1,
    CC.Integers.Ptrofs.add, CC.Integers.Ptrofs.mul, CC.Integers.Ptrofs.repr, CC.Integers.Ptrofs.of_ints,
    CC.Integers.MI.add, CC.Integers.MI.mul, CC.Integers.MI.repr]
  all_goals rw (transparency := .all) [stride, valueField]
  all_goals dsimp only
  all_goals rw (transparency := .all) [ptrField]
  all_goals dsimp only
  all_goals rw (transparency := .all) [stackPointer]
  all_goals simp +decide [steps, InternalPath, InternalState, temps, continuation,
    CC.doStep, CC.doEvalExpr, CC.typeof, CC.PTree.gss, CC.PTree.gso,
    CC.Cop.semCast, CC.Cop.classifyCast, CC.Archi.ptr64_eq, CC.tptr, CC.tvoid, CC.tlong, CC.E0, CC.Eapp]
  all_goals rfl

/-- Real function entry and SP preparation compose to the original six-guard
body in11 transitions; no metadata-clearing result is assumed. -/
theorem call (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (k : CC.Cont) (memory : CC.Mem) (binding cells : CC.Block) (base : CC.Integers.Ptrofs) (sp : BitVec 64)
    (header : CC.Mem.load CC.Mptr memory binding 0 = some (.Vptr cells base))
    (stackPointer : CC.Mem.load CC.Mptr memory cells
      (CC.Integers.Ptrofs.unsigned (CC.Integers.Ptrofs.add base (64#64))) = some (.Vlong sp)) :
    InternalRun ge 11 (.Callstate (.Internal handler) [.Vptr binding 0] k memory)
      (.State handler afterSp (continuation k) CC.emptyEnv
        (temps (initialTemps (.Vptr binding 0)) cells base sp) memory) := by
  have entered : InternalRun ge 1 (.Callstate (.Internal handler) [.Vptr binding 0] k memory)
      (.State handler handler.fn_body k CC.emptyEnv (initialTemps (.Vptr binding 0)) memory) :=
    .step trivial (.internal_function _ _ _ _ _ _ _ (entry ge memory (.Vptr binding 0))) (.refl _)
  have bindingRead : (initialTemps (.Vptr binding 0)).get X86_program_profile_bpf.___x86_bind =
      some (.Vptr binding 0) := CC.PTree.gss _ _ _
  exact entered.trans (prefix_run ge layout CC.emptyEnv (initialTemps (.Vptr binding 0)) k memory
    binding cells base sp bindingRead header stackPointer)

/-- The original frame call site performs its genuine global lookup and
argument evaluation before entering that same helper and preparing raw SP. -/
theorem from_site (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (caller : CC.Function) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem)
    (binding cells helper : CC.Block) (base : CC.Integers.Ptrofs) (sp : BitVec 64)
    (symbol : CC.Genv.findSymbol ge.genv_genv X86_program_profile_bpf._x86_sim_inline_call_frame_values = some helper)
    (global : CC.Genv.findFunctPtr ge.genv_genv helper = some (.Internal handler))
    (notLocal : e.get X86_program_profile_bpf._x86_sim_inline_call_frame_values = none)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (header : CC.Mem.load CC.Mptr memory binding 0 = some (.Vptr cells base))
    (stackPointer : CC.Mem.load CC.Mptr memory cells
      (CC.Integers.Ptrofs.unsigned (CC.Integers.Ptrofs.add base (64#64))) = some (.Vlong sp)) :
    InternalRun ge 12
      (.State caller X86RegisterWriteRspReleaseAdvance.frameCall k e le memory)
      (.State handler afterSp (continuation (.Kcall none caller e le k)) CC.emptyEnv
        (temps (initialTemps (.Vptr binding 0)) cells base sp) memory) := by
  have signature : CC.typeOfFundef (.Internal handler) =
      .Tfunction [CC.tptr (.Tstruct X86_program_profile_bpf._x86_sim_inline_bindings CC.noattr)]
        CC.tvoid CC.cc_default := rfl
  dsimp only [CC.tptr, CC.tvoid] at signature
  have pointerZero : CC.Integers.Ptrofs.eq CC.Integers.Ptrofs.zero CC.Integers.Ptrofs.zero = true := rfl
  have invoked : InternalRun ge 1
      (.State caller X86RegisterWriteRspReleaseAdvance.frameCall k e le memory)
      (.Callstate (.Internal handler) [.Vptr binding 0] (.Kcall none caller e le k) memory) := by
    rw [X86RegisterWriteRspReleaseAdvance.frame_source]
    apply internalRun_of_steps
    all_goals simp only [steps, InternalPath, InternalState,
      CC.doStep, CC.doEvalExpr, CC.doEvalExprlist, CC.lvalOfVar, CC.typeof, CC.doDerefLoc,
      CC.accessMode, CC.Genv.findFunct, CC.Cop.classifyFun,
      symbol, global, notLocal, bindingRead, signature, pointerZero, ite_true, true_and, List.nil_append, eq_self,
      CC.Cop.semCast, CC.Cop.classifyCast, CC.tptr, CC.tvoid, CC.Archi.ptr64_eq, CC.E0, CC.Eapp]
  exact invoked.trans (call ge layout (.Kcall none caller e le k) memory binding cells base sp header stackPointer)

/-- The final real slot backedge/exit, original caller transition and helper
entry/read prefix compose in23 transitions, with the exact saved caller state. -/
theorem from_last (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (caller : CC.Function) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem)
    (binding cells helper : CC.Block) (base : CC.Integers.Ptrofs) (sp : BitVec 64)
    (symbol : CC.Genv.findSymbol ge.genv_genv X86_program_profile_bpf._x86_sim_inline_call_frame_values = some helper)
    (global : CC.Genv.findFunctPtr ge.genv_genv helper = some (.Internal handler))
    (notLocal : e.get X86_program_profile_bpf._x86_sim_inline_call_frame_values = none)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (observedIndex : le.get X86_program_profile_bpf.___x86_release_i__5 =
      some (.Vint (X86RegisterWriteRspReleaseSelect.index (5 : Fin 6))))
    (header : CC.Mem.load CC.Mptr memory binding 0 = some (.Vptr cells base))
    (stackPointer : CC.Mem.load CC.Mptr memory cells
      (CC.Integers.Ptrofs.unsigned (CC.Integers.Ptrofs.add base (64#64))) = some (.Vlong sp)) :
    InternalRun ge 23
      (.State caller .Sskip (X86RegisterWriteRspReleaseLoop.loopContinuation
        (X86RegisterWriteRspReleaseLoop.wrapperContinuation k)) e le memory)
      (.State handler afterSp
        (continuation (.Kcall none caller e
          (le.set X86_program_profile_bpf.___x86_release_i__5 (.Vint (48#32))) k)) CC.emptyEnv
        (temps (initialTemps (.Vptr binding 0)) cells base sp) memory) := by
  let ready := le.set X86_program_profile_bpf.___x86_release_i__5 (.Vint (48#32))
  have bindingReady : ready.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0) := by
    simp +decide [ready, CC.PTree.gso, bindingRead]
  exact (X86RegisterWriteRspReleaseAdvance.after_last ge caller e le k memory observedIndex).trans
    (from_site ge layout caller e ready k memory binding cells helper base sp
      symbol global notLocal bindingReady header stackPointer)

end KProgFormal.ClightRefinement.X86CallFrameEntry
