import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddCalls
import KProgFormal.ClightRefinement.Arm64AddImmediate

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddOperands
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private theorem selector6_executes (world : CC.CGenv) (m : CC.Mem) (k : CC.Cont) :
    steps world 20 (.Callstate (.Internal Arm64Numeric.f_kprog_arm64_alu_source) [.Vlong (6#64)] k m) =
      some (CC.E0, .Returnstate (.Vint (1#32)) (CC.callCont k) m) ∧
    InternalPath world 20 (.Callstate (.Internal Arm64Numeric.f_kprog_arm64_alu_source) [.Vlong (6#64)] k m) := by
  have empty : (CC.PTree.empty : CC.Env).elements = [] := rfl
  simp +decide [steps, InternalPath, InternalState, CC.doStep, CC.doFunctionEntry2,
    Arm64Numeric.f_kprog_arm64_alu_source, CC.doAllocVariables, CC.bindParameterTemps,
    CC.createUndefTemps, CC.PTree.gso, CC.doEvalExpr, CC.doEvalLvalue, CC.selectSwitch, CC.selectSwitchCase, CC.selectSwitchDefault, CC.seqOfLabeledStatement, CC.Cop.semSwitchArg, CC.Cop.classifySwitch, CC.Integers.Int64.unsigned, CC.typeof, CC.typeconv,
    CC.removeAttributes, CC.tattr,
    CC.Cop.semBinaryOperation, CC.Cop.semCmp, CC.Cop.classifyCmp, CC.Cop.semBinarith,
    CC.Cop.classifyBinarith, CC.Cop.binarithType, CC.Cop.semCast, CC.Cop.classifyCast,
    CC.Cop.castIntInt, CC.Cop.castIntLong, CC.Cop.boolVal, CC.Cop.classifyBool,
    CC.Val.ofBool, CC.Val.Vtrue, CC.Val.Vfalse,
    CC.Integers.Int64.cmpu, CC.Integers.Int64.eq, CC.Integers.MI.cmpu,
    CC.Integers.Int.eq, CC.Integers.Int.zero, CC.Integers.Int.one,
    CC.Integers.MI.zero, CC.Integers.MI.one, CC.Integers.MI.eq,
    CC.Integers.Int.repr, CC.Integers.Int64.repr, CC.Integers.MI.repr,
    CC.Integers.Int.unsigned, CC.Integers.MI.unsigned,
    CC.Integers.Int.zero_ext, CC.Integers.MI.zero_ext, CC.tuchar, CC.tptr, CC.tint, CC.tuint, CC.tlong, CC.tulong,
    CC.blocksOfEnv, CC.Mem.freeList, CC.emptyEnv, CC.E0, CC.Eapp, empty]



open Arm64CiliumCallerConfigLdpAddCalls (rhsLoop setLhs setOp setTag seq_run call_into)

private def closeLookup : Lean.Elab.Tactic.TacticM Unit := do
  let goal ← Lean.Elab.Tactic.getMainGoal
  let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
  unless target.isAppOfArity ``Eq 3 do throwError "expected original linked lookup equality"
  goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
  Lean.Elab.Tactic.replaceMainGoal []

private theorem source_resolved :
    (CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._kprog_arm64_alu_source).bind
      (CC.Genv.findFunctPtr ge.genv_genv) = some (.Internal Arm64Numeric.f_kprog_arm64_alu_source) := by
  run_tac closeLookup

theorem source_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._kprog_arm64_alu_source = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal Arm64Numeric.f_kprog_arm64_alu_source) :=
  Option.bind_eq_some_iff.mp source_resolved

theorem selector6 (world : CC.CGenv) (m : CC.Mem) (k : CC.Cont) :
    InternalRun world 20
      (.Callstate (.Internal Arm64Numeric.f_kprog_arm64_alu_source) [.Vlong (6#64)] k m)
      (.Returnstate (.Vint (1#32)) (CC.callCont k) m) := by
  have run := selector6_executes world m k
  exact internalRun_of_steps run.2 run.1

private structure Parts where
  body : CC.Stmt
  call : CC.Stmt
  choose : CC.Stmt
  immediate : CC.Stmt
  other : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label24 RHS selection changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(rhsLoop)) none
    let loop ← peel original ``CC.Stmt.Sloop 2
    let seq ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let choose ← peel seq[1]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_add_rhs_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[loop[0]!,seq[0]!,seq[1]!,choose[1]!,choose[2]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_add_rhs_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def rhsBody : CC.Stmt := by run_tac cache (← `(parts.body))
noncomputable def sourceCall : CC.Stmt := by run_tac cache (← `(parts.call))
noncomputable def choose : CC.Stmt := by run_tac cache (← `(parts.choose))
noncomputable def immediate : CC.Stmt := by run_tac cache (← `(parts.immediate))
noncomputable def other : CC.Stmt := by run_tac cache (← `(parts.other))

theorem source : rhsLoop = .Sloop rhsBody .Sbreak ∧ rhsBody = .Ssequence sourceCall choose ∧
    sourceCall = .Scall (some _t'1278)
      (.Evar _kprog_arm64_alu_source (.Tfunction [CC.tulong] CC.tuchar CC.cc_default))
      [.Econst_int (CC.Integers.Int.repr 6) CC.tuint] ∧
    choose = .Sifthenelse (.Etempvar _t'1278 CC.tuchar) immediate other ∧
    immediate = .Sset ___a64_alu_rhs (.Ecast (.Econst_long (CC.Integers.Int64.repr 14) CC.tulong) CC.tulong) :=
  ⟨rfl,rfl,rfl,rfl,rfl⟩

/-- A statement that ends in `Sskip` leaves a loop. -/
theorem loopExit (body : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 2 (.State procedure .Sskip (.Kloop1 body .Sbreak k) e le memory)
      (.State procedure .Sskip k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))

/-- The RHS selection of the immediate form: the selector returns true for the ALU
immediate opcode and the immediate 14 becomes the right operand. -/
theorem rhs_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (free : e.get _kprog_arm64_alu_source = none) :
    InternalRun ge (1 + (1 + (1 + 20 + 1) + 1 + 1 + 1 + 2)) (.State procedure rhsLoop k e le m)
      (.State procedure .Sskip k e ((le.set _t'1278 (.Vint 1)).set ___a64_alu_rhs (.Vlong 14)) m) := by
  have call : InternalRun ge (1 + 20 + 1)
      (.State procedure sourceCall (.Kseq choose (.Kloop1 rhsBody .Sbreak k)) e le m)
      (.State procedure .Sskip (.Kseq choose (.Kloop1 rhsBody .Sbreak k)) e (le.set _t'1278 (.Vint 1)) m) := by
    rw [source.2.2.1]
    exact call_into e le m _ _ _ 20 (.Vint 1) free source_lookup rfl rfl (selector6 ge m _)
  have first : InternalRun ge 1 (.State procedure rhsLoop k e le m)
      (.State procedure rhsBody (.Kloop1 rhsBody .Sbreak k) e le m) := by
    rw [source.1]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have select : InternalRun ge 1 (.State procedure choose (.Kloop1 rhsBody .Sbreak k) e (le.set _t'1278 (.Vint 1)) m)
      (.State procedure immediate (.Kloop1 rhsBody .Sbreak k) e (le.set _t'1278 (.Vint 1)) m) := by
    rw [source.2.2.2.1]
    exact .step trivial (CC.doStep_sound _ _ _ _ (by simp only [CC.doStep,CC.doEvalExpr,CC.PTree.gss]; rfl)) (.refl _)
  have assign : InternalRun ge 1 (.State procedure immediate (.Kloop1 rhsBody .Sbreak k) e (le.set _t'1278 (.Vint 1)) m)
      (.State procedure .Sskip (.Kloop1 rhsBody .Sbreak k) e ((le.set _t'1278 (.Vint 1)).set ___a64_alu_rhs (.Vlong 14)) m) := by
    rw [source.2.2.2.2]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have body : InternalRun ge (1 + (1 + 20 + 1) + 1)
      (.State procedure rhsBody (.Kloop1 rhsBody .Sbreak k) e le m)
      (.State procedure choose (.Kloop1 rhsBody .Sbreak k) e (le.set _t'1278 (.Vint 1)) m) := by
    rw [source.2.1]
    exact seq_run call
  exact first.trans ((body.trans (select.trans assign)).trans (loopExit _ k e _ m))

theorem setLhs_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (v : CC.Val)
    (read : le.get _t'1272 = some v) :
    InternalRun ge 1 (.State procedure setLhs k e le m) (.State procedure .Sskip k e (le.set ___a64_alu_lhs v) m) := by
  rw [Arm64CiliumCallerConfigLdpAddCalls.setLhs_source]
  exact .step trivial (CC.doStep_sound _ _ _ _ (by simp only [CC.doStep,CC.doEvalExpr,read])) (.refl _)

theorem setTag_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (read : le.get _t'1279 = some (.Vint 2)) :
    InternalRun ge 1 (.State procedure setTag k e le m) (.State procedure .Sskip k e (le.set ___a64_alu_src_tag (.Vint 2)) m) := by
  rw [Arm64CiliumCallerConfigLdpAddCalls.setTag_source]
  exact .step trivial (CC.doStep_sound _ _ _ _ (by simp only [CC.doStep,CC.doEvalExpr,read]; rfl)) (.refl _)

theorem setOp_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) :
    InternalRun ge 1 (.State procedure setOp k e le m) (.State procedure .Sskip k e (le.set ___a64_alu_op (.Vint 0)) m) := by
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

open Arm64CiliumCallerConfigLdpAddCalls (aluLoop tests body read_run tag_run)

/-- From the ALU loop of label 24 to its result switch: the width copy, the original
register-9 read, the immediate selection, the opcode, and the original register-9 tag read. -/
theorem operands_run {frontier : CC.Block} (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (entry : CC.Block)
    (value : CC.Val) (addresses : Arm64Registers.PointerOrigins) (raw : BitVec 64)
    (width : le.get ___a64_l_width__7 = some (.Vint 8))
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (freeRead : e.get _kprog_arm64_program_read = none)
    (freeSource : e.get _kprog_arm64_alu_source = none)
    (freeTag : e.get _kprog_arm64_program_tag = none)
    (observed : Arm64EntryMemory.gpr frontier m (.Vptr entry 0) 9 = some (value,.Vint 2))
    (represented : Arm64Registers.ValueRep addresses value raw) :
    ∃ n, InternalRun ge n (.State procedure Arm64CiliumCallerConfigLdpWidth24.tail k e le m)
      (.State procedure (.Ssequence aluLoop tests) (.Kloop1 body .Sbreak k) e
        ((((((((le.set ___a64_alu_width (.Vint 8)).set _t'1272 value).set ___a64_alu_lhs value).set _t'1278 (.Vint 1)).set
          ___a64_alu_rhs (.Vlong 14)).set ___a64_alu_op (.Vint 0)).set _t'1279 (.Vint 2)).set ___a64_alu_src_tag (.Vint 2)) m) := by
  have bodyEq := (Arm64CiliumCallerConfigLdpAddCalls.source).2
  have enter : InternalRun ge 1 (.State procedure Arm64CiliumCallerConfigLdpWidth24.tail k e le m)
      (.State procedure body (.Kloop1 body .Sbreak k) e le m) := by
    rw [(Arm64CiliumCallerConfigLdpAddCalls.source).1]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  open Arm64CiliumCallerConfigLdpAddCalls (readCall rhsLoop setLhs setOp tagCall setTag setWidth_run) in
  let R6 : CC.Stmt := .Ssequence aluLoop tests
  let R5 : CC.Stmt := .Ssequence (.Ssequence Arm64CiliumCallerConfigLdpAddCalls.tagCall setTag) R6
  let R4 : CC.Stmt := .Ssequence setOp R5
  let R3 : CC.Stmt := .Ssequence rhsLoop R4
  let R2 : CC.Stmt := .Ssequence (.Ssequence Arm64CiliumCallerConfigLdpAddCalls.readCall setLhs) R3
  let K0 : CC.Cont := .Kloop1 body .Sbreak k
  let le1 := le.set ___a64_alu_width (.Vint 8)
  let le2 := (le1.set _t'1272 value).set ___a64_alu_lhs value
  let le3 := (le2.set _t'1278 (.Vint 1)).set ___a64_alu_rhs (.Vlong 14)
  let le4 := le3.set ___a64_alu_op (.Vint 0)
  let le5 := (le4.set _t'1279 (.Vint 2)).set ___a64_alu_src_tag (.Vint 2)
  have a : ∃ n, InternalRun ge n (.State procedure body K0 e le m) (.State procedure R2 K0 e le1 m) := by
    rw [bodyEq]
    exact ⟨_,seq_run (Arm64CiliumCallerConfigLdpAddCalls.setWidth_run e le m (.Kseq R2 K0) width)⟩
  have b : ∃ n, InternalRun ge n (.State procedure R2 K0 e le1 m) (.State procedure R3 K0 e le2 m) :=
    ⟨_,seq_run ((seq_run (read_run (frontier := frontier) e le1 m (.Kseq setLhs (.Kseq R3 K0)) entry entryBinding freeRead
      addresses value raw 2 observed represented (by decide) (by decide))).trans
      (setLhs_run e (le1.set _t'1272 value) m (.Kseq R3 K0) value (CC.PTree.gss _ _ _)))⟩
  have c : ∃ n, InternalRun ge n (.State procedure R3 K0 e le2 m) (.State procedure R4 K0 e le3 m) :=
    ⟨_,seq_run (rhs_run e le2 m (.Kseq R4 K0) freeSource)⟩
  have d : ∃ n, InternalRun ge n (.State procedure R4 K0 e le3 m) (.State procedure R5 K0 e le4 m) :=
    ⟨_,seq_run (setOp_run e le3 m (.Kseq R5 K0))⟩
  have f : ∃ n, InternalRun ge n (.State procedure R5 K0 e le4 m) (.State procedure R6 K0 e le5 m) :=
    ⟨_,seq_run ((seq_run (tag_run (frontier := frontier) e le4 m (.Kseq setTag (.Kseq R6 K0)) entry entryBinding freeTag
      addresses value raw observed represented)).trans
      (setTag_run e (le4.set _t'1279 (.Vint 2)) m (.Kseq R6 K0) (CC.PTree.gss _ _ _)))⟩
  obtain ⟨na,a⟩ := a
  obtain ⟨nb,b⟩ := b
  obtain ⟨nc,c⟩ := c
  obtain ⟨nd,d⟩ := d
  obtain ⟨nf,f⟩ := f
  exact ⟨_,enter.trans (a.trans (b.trans (c.trans (d.trans f))))⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddOperands
