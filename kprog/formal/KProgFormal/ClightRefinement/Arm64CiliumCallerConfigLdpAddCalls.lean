import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpWidth24
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpResult
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVReaders

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddCalls
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private def closeLookup : Lean.Elab.Tactic.TacticM Unit := do
  let goal ← Lean.Elab.Tactic.getMainGoal
  let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
  unless target.isAppOfArity ``Eq 3 do throwError "expected original linked lookup equality"
  goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
  Lean.Elab.Tactic.replaceMainGoal []

private theorem read_resolved :
    (CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._kprog_arm64_program_read).bind
      (CC.Genv.findFunctPtr ge.genv_genv) = some (.Internal Arm64Program.f_kprog_arm64_program_read) := by
  run_tac closeLookup

theorem read_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._kprog_arm64_program_read = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal Arm64Program.f_kprog_arm64_program_read) :=
  Option.bind_eq_some_iff.mp read_resolved

noncomputable def entryType : CC.Ty := .Tstruct _kprog_arm64_entry CC.noattr

/-- A call of one of the three register readers (`read`, `tag`, `pointer`) with
evaluated arguments runs the reader body and stores its result in the call temporary. -/
theorem call_into {fname tmp : CC.Ident} {f : CC.Function} {tyres : CC.Ty}
    (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (args : List CC.Expr) (vals : List CC.Val) (n : Nat) (v : CC.Val)
    (free : e.get fname = none)
    (lookup : ∃ b, CC.Genv.findSymbol ge.genv_genv fname = some b ∧
      CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal f))
    (signature : CC.typeOfFundef (.Internal f) = .Tfunction [CC.tptr entryType,CC.tulong] tyres CC.cc_default)
    (argsEval : CC.doEvalExprlist ge e le memory args [CC.tptr entryType,CC.tulong] = some vals)
    (body : InternalRun ge n
      (.Callstate (.Internal f) vals (.Kcall (some tmp) procedure e le k) memory)
      (.Returnstate v (.Kcall (some tmp) procedure e le k) memory)) :
    InternalRun ge (1 + n + 1)
      (.State procedure (.Scall (some tmp) (.Evar fname (.Tfunction [CC.tptr entryType,CC.tulong] tyres CC.cc_default)) args) k e le memory)
      (.State procedure .Sskip k e (le.set tmp v) memory) := by
  obtain ⟨b,symbol,function⟩ := lookup
  have fn : CC.doEvalExpr ge e le memory
      (.Evar fname (.Tfunction [CC.tptr entryType,CC.tulong] tyres CC.cc_default)) = some (.Vptr b 0) := by
    simp only [CC.doEvalExpr,CC.lvalOfVar,free,symbol]
    rfl
  have callable : CC.Genv.findFunct ge.genv_genv (.Vptr b 0) = some (.Internal f) := by
    simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,
      CC.Integers.MI.eq,CC.Integers.MI.zero] using function
  have step : CC.Step2 ge
      (.State procedure (.Scall (some tmp) (.Evar fname (.Tfunction [CC.tptr entryType,CC.tulong] tyres CC.cc_default)) args) k e le memory) CC.E0
      (.Callstate (.Internal f) vals (.Kcall (some tmp) procedure e le k) memory) := by
    apply CC.Step.call
    · rfl
    · exact CC.doEvalExpr_sound _ _ _ _ _ _ fn
    · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ argsEval
    · exact callable
    · exact signature
  have back : InternalRun ge 1 (.Returnstate v (.Kcall (some tmp) procedure e le k) memory)
      (.State procedure .Sskip k e (le.set tmp v) memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have first : InternalRun ge 1
      (.State procedure (.Scall (some tmp) (.Evar fname (.Tfunction [CC.tptr entryType,CC.tulong] tyres CC.cc_default)) args) k e le memory)
      (.Callstate (.Internal f) vals (.Kcall (some tmp) procedure e le k) memory) :=
    .step trivial step (.refl _)
  exact first.trans (body.trans back)

private structure Parts where
  loop : CC.Stmt
  body : CC.Stmt
  setWidth : CC.Stmt
  readCall : CC.Stmt
  setLhs : CC.Stmt
  rhsLoop : CC.Stmt
  setOp : CC.Stmt
  tagCall : CC.Stmt
  setTag : CC.Stmt
  aluLoop : CC.Stmt
  tests : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label24 ALU body changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigLdpWidth24.tail)) none
    let loop ← peel original ``CC.Stmt.Sloop 2
    let s1 ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let s2 ← peel s1[1]! ``CC.Stmt.Ssequence 2
    let rc ← peel s2[0]! ``CC.Stmt.Ssequence 2
    let s3 ← peel s2[1]! ``CC.Stmt.Ssequence 2
    let s4 ← peel s3[1]! ``CC.Stmt.Ssequence 2
    let s5 ← peel s4[1]! ``CC.Stmt.Ssequence 2
    let tc ← peel s5[0]! ``CC.Stmt.Ssequence 2
    let s6 ← peel s5[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_add_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[original,loop[0]!,s1[0]!,rc[0]!,rc[1]!,s3[0]!,s4[0]!,tc[0]!,tc[1]!,s6[0]!,s6[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_add_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def loop : CC.Stmt := by run_tac cache (← `(parts.loop))
noncomputable def body : CC.Stmt := by run_tac cache (← `(parts.body))
noncomputable def setWidth : CC.Stmt := by run_tac cache (← `(parts.setWidth))
noncomputable def readCall : CC.Stmt := by run_tac cache (← `(parts.readCall))
noncomputable def setLhs : CC.Stmt := by run_tac cache (← `(parts.setLhs))
noncomputable def rhsLoop : CC.Stmt := by run_tac cache (← `(parts.rhsLoop))
noncomputable def setOp : CC.Stmt := by run_tac cache (← `(parts.setOp))
noncomputable def tagCall : CC.Stmt := by run_tac cache (← `(parts.tagCall))
noncomputable def setTag : CC.Stmt := by run_tac cache (← `(parts.setTag))
noncomputable def aluLoop : CC.Stmt := by run_tac cache (← `(parts.aluLoop))
noncomputable def tests : CC.Stmt := by run_tac cache (← `(parts.tests))

theorem source : Arm64CiliumCallerConfigLdpWidth24.tail = .Sloop body .Sbreak ∧
    body = .Ssequence setWidth (.Ssequence (.Ssequence readCall setLhs) (.Ssequence rhsLoop
      (.Ssequence setOp (.Ssequence (.Ssequence tagCall setTag) (.Ssequence aluLoop tests))))) := ⟨rfl,rfl⟩

private theorem enterSeq (a b : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure (.Ssequence a b) k e le memory)
      (.State procedure a (.Kseq b k) e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem skipSeq (a : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure .Sskip (.Kseq a k) e le memory)
      (.State procedure a k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

theorem seq_run {a b : CC.Stmt} {k : CC.Cont} {e : CC.Env} {le le' : CC.TempEnv} {m m' : CC.Mem} {n : Nat}
    (run : InternalRun ge n (.State procedure a (.Kseq b k) e le m) (.State procedure .Sskip (.Kseq b k) e le' m')) :
    InternalRun ge (1 + n + 1) (.State procedure (.Ssequence a b) k e le m) (.State procedure b k e le' m') :=
  (enterSeq a b k e le m).trans (run.trans (skipSeq b k e le' m'))

theorem setWidth_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (width : le.get ___a64_l_width__7 = some (.Vint 8)) :
    InternalRun ge 1 (.State procedure setWidth k e le m)
      (.State procedure .Sskip k e (le.set ___a64_alu_width (.Vint 8)) m) := by
  have : setWidth = .Sset ___a64_alu_width (.Ecast (.Etempvar ___a64_l_width__7 CC.tuchar) CC.tuchar) := rfl
  rw [this]
  exact .step trivial (CC.doStep_sound _ _ _ _ (by simp only [CC.doStep,CC.doEvalExpr,width]; rfl)) (.refl _)

noncomputable def entryArg : CC.Expr := .Eaddrof (.Evar ___a64_entry entryType) (CC.tptr entryType)

theorem readCall_source : readCall = .Scall (some _t'1272)
    (.Evar _kprog_arm64_program_read (.Tfunction [CC.tptr entryType,CC.tulong] CC.tulong CC.cc_default))
    [entryArg,.Econst_int (CC.Integers.Int.repr 9) CC.tuint] := rfl
theorem setLhs_source : setLhs = .Sset ___a64_alu_lhs (.Etempvar _t'1272 CC.tulong) := rfl
theorem tagCall_source : tagCall = .Scall (some _t'1279)
    (.Evar _kprog_arm64_program_tag (.Tfunction [CC.tptr entryType,CC.tulong] CC.tuint CC.cc_default))
    [entryArg,.Econst_int (CC.Integers.Int.repr 9) CC.tuint] := rfl
theorem setTag_source : setTag = .Sset ___a64_alu_src_tag (.Ecast (.Etempvar _t'1279 CC.tuint) CC.tuchar) := rfl

theorem args9 (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (entry : CC.Block)
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr)) :
    CC.doEvalExprlist ge e le m [entryArg,.Econst_int (CC.Integers.Int.repr 9) CC.tuint]
      [CC.tptr entryType,CC.tulong] = some [.Vptr entry 0,.Vlong 9] := by
  simp only [entryArg,entryType,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,entryBinding]
  rfl

/-- The original `program_read(entry, 9)` call returns the value of register 9 observed in the entry. -/
theorem read_run {frontier : CC.Block} (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (entry : CC.Block)
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (free : e.get _kprog_arm64_program_read = none)
    (addresses : Arm64Registers.PointerOrigins) (value : CC.Val) (raw : BitVec 64) (tag : BitVec 8)
    (observed : Arm64EntryMemory.gpr frontier m (.Vptr entry 0) 9 = some (value,.Vint (tag.setWidth 32)))
    (represented : Arm64Registers.ValueRep addresses value raw) (notStack : tag ≠ 4) (notReturn : tag ≠ 10) :
    InternalRun ge (1 + 73 + 1) (.State procedure readCall k e le m)
      (.State procedure .Sskip k e (le.set _t'1272 value) m) := by
  have body := Arm64RegisterReads.gpr_read_nonrelative_bound ge Arm64CiliumCallerMOVReaders.layout addresses frontier entry 0 9 m
    (.Kcall (some _t'1272) procedure e le k) value raw tag observed represented notStack notReturn
  rw [readCall_source]
  exact call_into e le m k _ _ 73 value free read_lookup rfl (args9 e le m entry entryBinding) body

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

/-- The original `program_tag(entry, 9)` call returns the tag 2 of register 9. -/
theorem tag_run {frontier : CC.Block} (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (entry : CC.Block)
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (free : e.get _kprog_arm64_program_tag = none)
    (addresses : Arm64Registers.PointerOrigins) (value : CC.Val) (raw : BitVec 64)
    (observed : Arm64EntryMemory.gpr frontier m (.Vptr entry 0) 9 = some (value,.Vint 2))
    (represented : Arm64Registers.ValueRep addresses value raw) :
    InternalRun ge (1 + 28 + 1) (.State procedure tagCall k e le m)
      (.State procedure .Sskip k e (le.set _t'1279 (.Vint 2)) m) := by
  have observed' : Arm64EntryMemory.gpr frontier m (.Vptr entry 0) (9 : Fin 31).val =
      some (value,.Vint ((2#8).setWidth 32)) := observed
  have body := (Arm64RegisterReads.gpr_calls_bound ge Arm64CiliumCallerMOVReaders.layout
    pointer_layout addresses frontier entry 0 9 m
    (.Kcall (some _t'1279) procedure e le k) value raw 2 observed' represented).2.1
  rw [tagCall_source]
  exact call_into e le m k _ _ 28 (.Vint 2) free Arm64CiliumCallerLinkedMOVProgram.tag_lookup rfl
    (args9 e le m entry entryBinding) body

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddCalls
