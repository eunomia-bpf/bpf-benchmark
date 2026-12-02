import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextALU
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfScalarStore

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextWrite
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)
open Arm64CiliumCallerConfigHalfPre

noncomputable def scalar : CC.Stmt := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerConfigNextALU.tests)) none
    let mut pending := #[original]
    let mut selected : Option Lean.Expr := none
    while !pending.isEmpty do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf pending.back!)
      pending := pending.pop
      let args := node.getAppArgs
      if node.isAppOfArity ``CC.Stmt.Scall 3 then
        let fn ← Lean.Meta.withTransparency .all (Lean.Meta.whnf args[1]!)
        if fn.isAppOfArity ``CC.Expr.Evar 2 && fn.getAppArgs[0]!.isConstOf ``Arm64CiliumCallerUnit._kprog_arm64_program_write then
          if selected.isSome then throwError "duplicate actual label34 scalar writer"
          selected := some node
      else if node.isAppOfArity ``CC.Stmt.Ssequence 2 || node.isAppOfArity ``CC.Stmt.Sloop 2 then
        pending := pending.push args[0]! |>.push args[1]!
      else if node.isAppOfArity ``CC.Stmt.Sifthenelse 3 then
        pending := pending.push args[1]! |>.push args[2]!
      else if node.isAppOfArity ``CC.Stmt.Slabel 2 then pending := pending.push args[1]!
    let some actual := selected | throwError "actual label34 scalar writer absent"
    Lean.Elab.Tactic.closeMainGoal `actual_next_scalar_write actual

private noncomputable def writerType : CC.Ty := .Tfunction
  [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tulong,CC.tuchar] CC.tvoid CC.cc_default
private noncomputable def entryExpr : CC.Expr := .Eaddrof
  (.Evar ___a64_entry (.Tstruct _kprog_arm64_entry CC.noattr)) (CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr))

theorem source : scalar = .Scall none (.Evar _kprog_arm64_program_write writerType)
    [entryExpr,.Econst_int (11#32) CC.tuint,.Etempvar ___a64_alu_result__1 CC.tulong,
      .Etempvar ___a64_alu_width__1 CC.tuchar] := rfl

/-- The original post-ALU tests select the real scalar writer for tag0, ADD and
width eight. The computed word and width survive those tests on the same heap. -/
theorem prepare (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (width : le.get ___a64_alu_width__1 = some (.Vint 8))
    (operation : le.get ___a64_alu_op__1 = some (.Vint 0))
    (tag : le.get ___a64_alu_src_tag__1 = some (.Vint 0)) :
    ∃ count reached, InternalRun world count
      (.State procedure Arm64CiliumCallerConfigNextALU.tests k e le memory)
      (.State procedure scalar k e reached memory) ∧
      reached.get ___a64_alu_width__1 = le.get ___a64_alu_width__1 ∧
      reached.get ___a64_alu_result__1 = le.get ___a64_alu_result__1 := by
  refine ⟨?count,?reached,?run,?width,?result⟩
  case count =>
    run_tac do
      let goal ← Lean.Elab.Tactic.getMainGoal
      goal.assign (← Lean.Meta.mkFreshExprMVar (← goal.getType) (kind := .natural))
      Lean.Elab.Tactic.replaceMainGoal []
  case reached =>
    run_tac do
      let goal ← Lean.Elab.Tactic.getMainGoal
      goal.assign (← Lean.Meta.mkFreshExprMVar (← goal.getType) (kind := .natural))
      Lean.Elab.Tactic.replaceMainGoal []
  case run => half_walk [] [] [width,operation,tag]
  case width => simp (disch := decide +kernel) only [CC.PTree.gso]
  case result => simp (disch := decide +kernel) only [CC.PTree.gso]

/-- The selected call passes X11, the computed full word and width eight to
the unchanged support writer, then returns through the original continuation. -/
theorem execute (world : CC.CGenv) (layout : Arm64CiliumCallerConfigHalfScalarStore.Layout world)
    (e : CC.Env) (le : CC.TempEnv) (before middle after : CC.Mem) (k : CC.Cont)
    (entry sp words wordCell tags tagCell callee : CC.Block) (oldSP : CC.Val) (value : BitVec 64)
    (width : le.get ___a64_alu_width__1 = some (.Vint 8))
    (operation : le.get ___a64_alu_op__1 = some (.Vint 0))
    (tag : le.get ___a64_alu_src_tag__1 = some (.Vint 0))
    (result : le.get ___a64_alu_result__1 = some (.Vlong value))
    (binding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (free : e.get _kprog_arm64_program_write = none)
    (symbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_write = some callee)
    (found : CC.Genv.findFunctPtr world.genv_genv callee = some (.Internal Arm64Program.f_kprog_arm64_program_write))
    (spPointer : CC.Mem.load .Mint64 before entry 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 before sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 before entry 0 = some (.Vptr words 0))
    (wordSlot : CC.Mem.load .Mint64 before words 88 = some (.Vptr wordCell 0))
    (tagRoot : CC.Mem.load .Mint64 middle entry 8 = some (.Vptr tags 0))
    (tagSlot : CC.Mem.load .Mint64 middle tags 88 = some (.Vptr tagCell 0))
    (wordStore : CC.Mem.store .Mint64 before wordCell 0 (.Vlong value) = some middle)
    (tagStore : CC.Mem.store .Mint8unsigned middle tagCell 0 (.Vint 0) = some after) :
    ∃ count reached, InternalRun world count
      (.State procedure Arm64CiliumCallerConfigNextALU.tests k e le before)
      (.State procedure .Sskip k e reached after) := by
  obtain ⟨np,ready,prepared,readyWidth,readyValue⟩ := prepare world e le before k width operation tag
  let saved := CC.Cont.Kcall none procedure e ready k
  have call : InternalRun world 1 (.State procedure scalar k e ready before)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write)
        [.Vptr entry 0,.Vlong 11,.Vlong value,.Vint 8] saved before) := by
    apply InternalRun.step
    · trivial
    · rw [source]
      apply CC.Step.call (tyargs := [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tulong,CC.tuchar])
        (tyres := CC.tvoid) (cconv := CC.cc_default) (vf := .Vptr callee 0)
      · rfl
      · apply CC.doEvalExpr_sound
        simp only [CC.doEvalExpr,CC.lvalOfVar,free,symbol]
        rfl
      · apply CC.doEvalExprlist_sound
        simp only [CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,entryExpr,CC.lvalOfVar,binding,
          readyWidth.trans width,readyValue.trans result]
        rfl
      · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,
          CC.Integers.MI.eq,CC.Integers.MI.zero] using found
      · rfl
    · exact .refl _
  obtain ⟨nh,helper⟩ := Arm64CiliumCallerConfigHalfScalarStore.execute_word world layout saved rfl
    before middle after entry sp words wordCell tags tagCell oldSP (11 : Fin 31) value
    spPointer spRead wordRoot wordSlot tagRoot tagSlot wordStore tagStore
  have resume : InternalRun world 1 (.Returnstate .Vundef saved after)
      (.State procedure .Sskip k e ready after) := .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  exact ⟨_,ready,prepared.trans (call.trans (helper.trans resume))⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextWrite
