import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVPrefix
import KProgFormal.ClightRefinement.Arm64RegisterReads
import KProgFormal.ClightRefinement.Arm64ProducerEntryView

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVReaders
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

/-- Verify the imported reader layout contract in THIS actual three-unit
caller environment. No old-world execution or dense array model is substituted. -/
theorem layout : Arm64RegisterReads.GprLayout ge := by
  refine ⟨?_,?_,?_,?_,?_⟩
  all_goals run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

private noncomputable def cellComposite : CC.Composite := by
  run_tac do
    let term ← Lean.Elab.Term.elabTerm (← `(Arm64RegisterReads.program_layout.cell)) none
    let type ← Lean.Meta.inferType term
    let rhs := type.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "original reader cell composite absent"
    Lean.Elab.Tactic.closeMainGoal `original_checked_reader_cell rhs.getAppArgs[1]!
private theorem pointer_layout :
    CC.unionFieldOffset ge.genv_cenv Arm64Program._ptr cellComposite.co_members = .OK (0,.Full) := by
  decide +kernel

/-- These are the six CURRENT source loads for R0's two borrowed tables and
cells. The source pointer retains its original block and full offset. -/
structure Reads (m : CC.Mem) (entry table cell tags tagCell ctx : CC.Block)
    (ofs : CC.Integers.Ptrofs) : Prop where
  cells : CC.Mem.load .Mint64 m entry 0 = some (.Vptr table 0)
  slot : CC.Mem.load .Mint64 m table 0 = some (.Vptr cell 0)
  tagTable : CC.Mem.load .Mint64 m entry 8 = some (.Vptr tags 0)
  tagSlot : CC.Mem.load .Mint64 m tags 0 = some (.Vptr tagCell 0)
  value : CC.Mem.load .Mint64 m cell 0 = some (.Vptr ctx ofs)
  kind : CC.Mem.load .Mint8unsigned m tagCell 0 = some (.Vint 1)

/-- Derive the mature borrowed observation from actual loads. Their success
supplies frontier checks; no separately admitted live-block or final reader
relation is required. -/
theorem observation (m : CC.Mem) (entry table cell tags tagCell ctx : CC.Block)
    (ofs : CC.Integers.Ptrofs) (reads : Reads m entry table cell tags tagCell ctx ofs) :
    Arm64EntryMemory.gpr m.nextblock m (.Vptr entry 0) 0 = some (.Vptr ctx ofs,.Vint 1) := by
  have cells : Arm64EntryMemory.field m.nextblock CC.Mptr m (.Vptr entry 0) Arm64Program._cells =
      some (.Vptr table 0) := Arm64ProducerEntryView.header_field_readback m entry 0 _ reads.cells
  have tagged : Arm64EntryMemory.field m.nextblock CC.Mptr m (.Vptr entry 0) Arm64Program._tag_cells =
      some (.Vptr tags 0) := Arm64ProducerEntryView.header_field_readback m entry 1 _ reads.tagTable
  have cellRead : Arm64EntryMemory.load m.nextblock CC.Mptr m (.Vptr table 0) = some (.Vptr cell 0) :=
    Arm64ProducerEntryView.checked_load _ m table 0 _ reads.slot
  have tagRead : Arm64EntryMemory.load m.nextblock CC.Mptr m (.Vptr tags 0) = some (.Vptr tagCell 0) :=
    Arm64ProducerEntryView.checked_load _ m tags 0 _ reads.tagSlot
  have valueRead : Arm64EntryMemory.load m.nextblock .Mint64 m (.Vptr cell 0) = some (.Vptr ctx ofs) :=
    Arm64ProducerEntryView.checked_load _ m cell 0 _ reads.value
  have kindRead : Arm64EntryMemory.load m.nextblock .Mint8unsigned m (.Vptr tagCell 0) = some (.Vint 1) :=
    Arm64ProducerEntryView.checked_load _ m tagCell 0 _ reads.kind
  unfold Arm64EntryMemory.gpr
  rw [cells]
  change (do
    let c ← Arm64EntryMemory.load m.nextblock CC.Mptr m (.Vptr table 0)
    let t ← Arm64EntryMemory.field m.nextblock CC.Mptr m (.Vptr entry 0) Arm64Program._tag_cells
    let tc ← Arm64EntryMemory.load m.nextblock CC.Mptr m (CC.Val.offsetPtr t 0)
    let value ← Arm64EntryMemory.load m.nextblock .Mint64 m c
    let kind ← Arm64EntryMemory.load m.nextblock .Mint8unsigned m tc
    pure (value,kind)) = _
  rw [cellRead,tagged]
  change (do
    let tc ← Arm64EntryMemory.load m.nextblock CC.Mptr m (.Vptr tags 0)
    let value ← Arm64EntryMemory.load m.nextblock .Mint64 m (.Vptr cell 0)
    let kind ← Arm64EntryMemory.load m.nextblock .Mint8unsigned m tc
    pure (value,kind)) = _
  rw [tagRead,valueRead]
  change (do
    let kind ← Arm64EntryMemory.load m.nextblock .Mint8unsigned m (.Vptr tagCell 0)
    pure (CC.Val.Vptr ctx ofs,kind)) = _
  rw [kindRead]
  rfl

/-- Execute BOTH original R0 reader functions from the SAME current loads.
No helper return is supplied. Actual entry/free and every pointer/tag bit are
retained by the mature generic Clight execution proof in the checked layout. -/
theorem helpers (m : CC.Mem) (entry table cell tags tagCell ctx : CC.Block)
    (ofs : CC.Integers.Ptrofs) (reads : Reads m entry table cell tags tagCell ctx ofs)
    (addresses : Arm64Registers.PointerOrigins) (raw : BitVec 64)
    (represented : Arm64Registers.ValueRep addresses (.Vptr ctx ofs) raw) (k : CC.Cont) :
    InternalRun ge 28 (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_pointer)
      [.Vptr entry 0,.Vlong 0] k m) (.Returnstate (.Vptr ctx ofs) (CC.callCont k) m) ∧
    InternalRun ge 28 (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_tag)
      [.Vptr entry 0,.Vlong 0] k m) (.Returnstate (.Vint 1) (CC.callCont k) m) := by
  have actual := Arm64RegisterReads.gpr_calls_bound ge layout pointer_layout addresses m.nextblock entry 0 0 m k
    (.Vptr ctx ofs) raw 1 (observation m entry table cell tags tagCell ctx ofs reads) represented
  exact ⟨actual.2.2,actual.2.1⟩

private structure Calls where
  tag : CC.Stmt
  writer : CC.Stmt
private noncomputable def calls : Calls := by
  run_tac do
    let source ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVPrefix.continuation CC.emptyEnv
      (CC.PTree.empty : CC.TempEnv) CC.Cont.Kstop)) none
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf source)
    unless node.isAppOfArity ``CC.Cont.Kcall 5 do throwError "original MOV pointer continuation changed"
    let first ← Lean.Meta.withTransparency .all (Lean.Meta.whnf node.getAppArgs[4]!)
    unless first.isAppOfArity ``CC.Cont.Kseq 2 do throwError "original MOV tag call absent"
    let second ← Lean.Meta.withTransparency .all (Lean.Meta.whnf first.getAppArgs[1]!)
    unless second.isAppOfArity ``CC.Cont.Kseq 2 do throwError "original MOV writer call absent"
    Lean.Elab.Tactic.closeMainGoal `original_mov_remaining_calls
      (← Lean.Meta.mkAppM ``Calls.mk #[first.getAppArgs[0]!,second.getAppArgs[0]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_mov_remaining_call (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def tagCall : CC.Stmt := by run_tac cache (← `(calls.tag))
private noncomputable def writerCall : CC.Stmt := by run_tac cache (← `(calls.writer))
private noncomputable def outer (k : CC.Cont) : CC.Cont :=
  match Arm64CiliumCallerMOVPrefix.loop with
  | .Sloop body increment => .Kloop1 body increment k
  | _ => k
private noncomputable def pointerTemps (le : CC.TempEnv) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) : CC.TempEnv :=
  (Arm64CiliumCallerMOVPrefix.temps le).set _t'621 (.Vptr ctx ofs)
noncomputable def temps (le : CC.TempEnv) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) : CC.TempEnv :=
  (pointerTemps le ctx ofs).set _t'622 (.Vint 1)
private noncomputable def tagCont (e : CC.Env) (le : CC.TempEnv) (ctx : CC.Block)
    (ofs : CC.Integers.Ptrofs) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'622) procedure e (pointerTemps le ctx ofs) (.Kseq writerCall (outer k))
noncomputable def continuation (e : CC.Env) (le : CC.TempEnv) (ctx : CC.Block)
    (ofs : CC.Integers.Ptrofs) (k : CC.Cont) : CC.Cont :=
  .Kcall none procedure e (temps le ctx ofs) (outer k)
private theorem pointer_cont (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) :
    Arm64CiliumCallerMOVPrefix.continuation e le k =
      .Kcall (some _t'621) procedure e (Arm64CiliumCallerMOVPrefix.temps le)
        (.Kseq tagCall (.Kseq writerCall (outer k))) := rfl

private theorem pointer_return (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (k : CC.Cont) :
    InternalRun world 2
      (.Returnstate (.Vptr ctx ofs) (Arm64CiliumCallerMOVPrefix.continuation e le k) m)
      (.State procedure tagCall (.Kseq writerCall (outer k)) e (pointerTemps le ctx ofs) m) := by
  rw [pointer_cont]
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))

private theorem tag_ready (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (entry ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (k : CC.Cont)
    (lookup : ∃ b,CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_tag = some b ∧
      CC.Genv.findFunctPtr world.genv_genv b = some (.Internal Arm64Program.f_kprog_arm64_program_tag))
    (hidden : e.get _kprog_arm64_program_tag = none)
    (header : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr)) :
    InternalRun world 1
      (.State procedure tagCall (.Kseq writerCall (outer k)) e (pointerTemps le ctx ofs) m)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_tag) [.Vptr entry 0,.Vlong 0]
        (tagCont e le ctx ofs k) m) := by
  obtain ⟨b,symbol,found⟩ := lookup
  refine .step trivial ?_ (.refl _)
  unfold tagCont
  apply CC.Step.call (tyargs := [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong])
    (tyres := CC.tuint) (cconv := CC.cc_default) (vf := .Vptr b 0)
  · rfl
  · apply CC.doEvalExpr_sound
    simp only [CC.doEvalExpr,CC.lvalOfVar,hidden,symbol]
    rfl
  · apply CC.doEvalExprlist_sound
    simp only [CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,header]
    rfl
  · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
  · rfl

private theorem tag_return (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (k : CC.Cont) :
    InternalRun world 2 (.Returnstate (.Vint 1) (tagCont e le ctx ofs k) m)
      (.State procedure writerCall (outer k) e (temps le ctx ofs) m) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))

private theorem writer_ready (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (entry ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (k : CC.Cont)
    (lookup : ∃ b,CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_write_pointer = some b ∧
      CC.Genv.findFunctPtr world.genv_genv b = some (.Internal Arm64Program.f_kprog_arm64_program_write_pointer))
    (hidden : e.get _kprog_arm64_program_write_pointer = none)
    (header : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr)) :
    InternalRun world 1 (.State procedure writerCall (outer k) e (temps le ctx ofs) m)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write_pointer)
        [.Vptr entry 0,.Vlong 19,.Vptr ctx ofs,.Vint 1] (continuation e le ctx ofs k) m) := by
  obtain ⟨b,symbol,found⟩ := lookup
  refine .step trivial ?_ (.refl _)
  unfold continuation
  apply CC.Step.call (tyargs := [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tptr CC.tvoid,CC.tuchar])
    (tyres := CC.tvoid) (cconv := CC.cc_default) (vf := .Vptr b 0)
  · rfl
  · apply CC.doEvalExpr_sound
    simp only [CC.doEvalExpr,CC.lvalOfVar,hidden,symbol]
    rfl
  · have pointerSaved : (temps le ctx ofs).get _t'621 = some (.Vptr ctx ofs) := by
      unfold temps pointerTemps
      rw [CC.PTree.gso _ _ _ _ (by decide),CC.PTree.gss]
    have tagSaved : (temps le ctx ofs).get _t'622 = some (.Vint 1) := by
      unfold temps
      exact CC.PTree.gss _ _ _
    apply CC.doEvalExprlist_sound
    simp only [CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,header,pointerSaved,tagSaved]
    rfl
  · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
  · rfl

private theorem tag_absent : _kprog_arm64_program_tag ∉ CC.varNames procedure.fn_vars := by decide +kernel
private theorem writer_absent : _kprog_arm64_program_write_pointer ∉ CC.varNames procedure.fn_vars := by decide +kernel
private theorem unshadowed {args : List CC.Val} {before allocated : CC.Mem} {e : CC.Env} {le : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args before e le allocated)
    (id : CC.Ident) (outside : id ∉ CC.varNames procedure.fn_vars) : e.get id = none := by
  cases entered with
  | intro vars params separate allocation bound =>
    simpa only [CC.emptyEnv,CC.PTree.gempty] using CC.allocVariables_env_other allocation outside

/-- The SAME original MOV invocation executes its real width/selector and
both current R0 readers, then calls the original pointer writer for R19 with
the DERIVED pointer and tag. No completed reader or final-register oracle. -/
theorem invoke {args : List CC.Val} {before allocated : CC.Mem} {e : CC.Env} {entryTemps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args before e entryTemps allocated)
    (m : CC.Mem) (entry table cell tags tagCell ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (reads : Reads m entry table cell tags tagCell ctx ofs)
    (addresses : Arm64Registers.PointerOrigins) (raw : BitVec 64)
    (represented : Arm64Registers.ValueRep addresses (.Vptr ctx ofs) raw)
    (header : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 110 (.State procedure Arm64CiliumCallerMOVPrefix.loop k e le m)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write_pointer)
        [.Vptr entry 0,.Vlong 19,.Vptr ctx ofs,.Vint 1] (continuation e le ctx ofs k) m) := by
  have prefixRun := Arm64CiliumCallerMOVPrefix.execute entered entry header le m k
  have pointerRun := (helpers m entry table cell tags tagCell ctx ofs reads addresses raw represented
    (Arm64CiliumCallerMOVPrefix.continuation e le k)).1
  have tagRun := (helpers m entry table cell tags tagCell ctx ofs reads addresses raw represented
    (tagCont e le ctx ofs k)).2
  exact (((((prefixRun.trans pointerRun).trans (pointer_return ge e le m ctx ofs k)).trans
    (tag_ready ge e le m entry ctx ofs k Arm64CiliumCallerLinkedMOVProgram.tag_lookup
      (unshadowed entered _ tag_absent) header)).trans tagRun).trans (tag_return ge e le m ctx ofs k)).trans
    (writer_ready ge e le m entry ctx ofs k Arm64CiliumCallerLinkedMOVProgram.writer_lookup
      (unshadowed entered _ writer_absent) header)

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVReaders
