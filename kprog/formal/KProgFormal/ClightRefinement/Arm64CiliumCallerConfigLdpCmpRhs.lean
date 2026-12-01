import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpCalls

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpRhs
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpCmpCalls (rhsLoop modified_lookup)
open Arm64CiliumCallerConfigLdpAddCalls (call_into entryType entryArg seq_run)

private structure Parts where
  body : CC.Stmt
  call : CC.Stmt
  setFo : CC.Stmt
  switch : CC.Stmt
  setRhs : CC.Stmt
  args : List CC.Expr
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label28 right operand changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(rhsLoop)) none
    let loop ← peel original ``CC.Stmt.Sloop 2
    let seq ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let first ← peel seq[0]! ``CC.Stmt.Ssequence 2
    let second ← peel seq[1]! ``CC.Stmt.Ssequence 2
    let call ← peel first[0]! ``CC.Stmt.Scall 3
    Lean.Elab.Tactic.closeMainGoal `actual_cmp_rhs_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[loop[0]!,first[0]!,first[1]!,second[0]!,second[1]!,call[2]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_cmp_rhs_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def body : CC.Stmt := by run_tac cache (← `(parts.body))
noncomputable def call : CC.Stmt := by run_tac cache (← `(parts.call))
noncomputable def setFo : CC.Stmt := by run_tac cache (← `(parts.setFo))
noncomputable def switch : CC.Stmt := by run_tac cache (← `(parts.switch))
noncomputable def setRhs : CC.Stmt := by run_tac cache (← `(parts.setRhs))
noncomputable def args : List CC.Expr := by run_tac cache (← `(parts.args))

theorem source : rhsLoop = .Sloop body .Sbreak ∧
    body = .Ssequence (.Ssequence call setFo) (.Ssequence switch setRhs) ∧
    setFo = .Sset ___kprog_a64_fo_rhs (.Etempvar _t'1300 CC.tulong) ∧
    setRhs = .Sset ___a64_l_rhs (.Etempvar ___kprog_a64_fo_rhs CC.tulong) := ⟨rfl,rfl,rfl,rfl⟩

theorem call_source : call = .Scall (some _t'1300)
    (.Evar _kprog_arm64_program_modified
      (.Tfunction [CC.tptr entryType,CC.tulong,CC.tuchar,CC.tuchar,CC.tuchar] CC.tulong CC.cc_default)) args := rfl

theorem args_eval (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (entry : CC.Block)
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (width : le.get ___a64_l_width__8 = some (.Vint 8)) :
    CC.doEvalExprlist ge e le m args [CC.tptr entryType,CC.tulong,CC.tuchar,CC.tuchar,CC.tuchar] =
      some (Arm64Modified.NoneCall.arguments entry 0 8) := by
  simp only [args,entryType,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,entryBinding,width]
  rfl

/-- The default of the constant switch over the operand kind (23) leaves it at once. -/
theorem switch_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) :
    InternalRun ge 4 (.State procedure switch k e le m) (.State procedure .Sskip k e le m) := by
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))))

open Arm64CiliumCallerConfigLdpAddOperands (loopExit)

/-- The original `program_modified(entry, 8, 0, 0, width)` call returns the numeric word of
register 8 (tag 3) through the complete function run, with the heap unchanged. -/
theorem call_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (entry cb vb tb kb : CC.Block) (co vo to ko : CC.Integers.Ptrofs) (value : BitVec 64)
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (width : le.get ___a64_l_width__8 = some (.Vint 8))
    (free : e.get _kprog_arm64_program_modified = none)
    (cells : CC.Mem.loadv CC.Mptr m (.Vptr entry 0) = some (.Vptr cb co))
    (cellSlot : CC.Mem.loadv CC.Mptr m (.Vptr cb (CC.Integers.Ptrofs.add co
      (CC.Integers.Ptrofs.repr (8 * (((8 : Fin 31).val : Nat) : CC.Z))))) = some (.Vptr vb vo))
    (tags : CC.Mem.loadv CC.Mptr m (.Vptr entry (CC.Integers.Ptrofs.add 0
      (CC.Integers.Ptrofs.repr 8))) = some (.Vptr tb to))
    (tagSlot : CC.Mem.loadv CC.Mptr m (.Vptr tb (CC.Integers.Ptrofs.add to
      (CC.Integers.Ptrofs.repr (8 * (((8 : Fin 31).val : Nat) : CC.Z))))) = some (.Vptr kb ko))
    (cell : CC.Mem.loadv .Mint64 m (.Vptr vb vo) = some (.Vlong value))
    (kind : CC.Mem.loadv .Mint8unsigned m (.Vptr kb ko) = some (.Vint 3)) :
    ∃ n, InternalRun ge n (.State procedure call k e le m)
      (.State procedure .Sskip k e (le.set _t'1300 (.Vlong value)) m) := by
  obtain ⟨count,body⟩ := Arm64Modified.EndCall.execute_end ge Arm64CiliumCallerMOVReaders.layout 8 entry cb vb tb kb
    0 co vo to ko m (.Kcall (some _t'1300) procedure e le k) value cells cellSlot tags tagSlot cell kind
  rw [call_source]
  exact ⟨_,call_into e le m k args _ count (.Vlong value) free modified_lookup rfl
    (by simpa using args_eval e le m entry entryBinding width) (by exact body)⟩

theorem setFo_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (v : CC.Val)
    (read : le.get _t'1300 = some v) (isLong : ∃ x, v = .Vlong x) :
    InternalRun ge 1 (.State procedure setFo k e le m)
      (.State procedure .Sskip k e (le.set ___kprog_a64_fo_rhs v) m) := by
  rw [source.2.2.1]
  obtain ⟨x,rfl⟩ := isLong
  exact .step trivial (CC.doStep_sound _ _ _ _ (by simp only [CC.doStep,CC.doEvalExpr,read])) (.refl _)

theorem setRhs_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (x : BitVec 64)
    (read : le.get ___kprog_a64_fo_rhs = some (.Vlong x)) :
    InternalRun ge 1 (.State procedure setRhs k e le m)
      (.State procedure .Sskip k e (le.set ___a64_l_rhs (.Vlong x)) m) := by
  rw [source.2.2.2]
  exact .step trivial (CC.doStep_sound _ _ _ _ (by simp only [CC.doStep,CC.doEvalExpr,read])) (.refl _)

/-- The whole right-operand loop of label 28: the original `program_modified` call reads register 8
(tag 3), the constant switch leaves, and the numeric word becomes the right operand. -/
theorem rhs_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (entry cb vb tb kb : CC.Block) (co vo to ko : CC.Integers.Ptrofs) (value : BitVec 64)
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (width : le.get ___a64_l_width__8 = some (.Vint 8))
    (free : e.get _kprog_arm64_program_modified = none)
    (cells : CC.Mem.loadv CC.Mptr m (.Vptr entry 0) = some (.Vptr cb co))
    (cellSlot : CC.Mem.loadv CC.Mptr m (.Vptr cb (CC.Integers.Ptrofs.add co
      (CC.Integers.Ptrofs.repr (8 * (((8 : Fin 31).val : Nat) : CC.Z))))) = some (.Vptr vb vo))
    (tags : CC.Mem.loadv CC.Mptr m (.Vptr entry (CC.Integers.Ptrofs.add 0
      (CC.Integers.Ptrofs.repr 8))) = some (.Vptr tb to))
    (tagSlot : CC.Mem.loadv CC.Mptr m (.Vptr tb (CC.Integers.Ptrofs.add to
      (CC.Integers.Ptrofs.repr (8 * (((8 : Fin 31).val : Nat) : CC.Z))))) = some (.Vptr kb ko))
    (cell : CC.Mem.loadv .Mint64 m (.Vptr vb vo) = some (.Vlong value))
    (kind : CC.Mem.loadv .Mint8unsigned m (.Vptr kb ko) = some (.Vint 3)) :
    ∃ n, InternalRun ge n (.State procedure rhsLoop k e le m)
      (.State procedure .Sskip k e
        (((le.set _t'1300 (.Vlong value)).set ___kprog_a64_fo_rhs (.Vlong value)).set ___a64_l_rhs (.Vlong value)) m) := by
  let K1 : CC.Cont := .Kloop1 body .Sbreak k
  let R : CC.Stmt := .Ssequence switch setRhs
  let le1 := le.set _t'1300 (.Vlong value)
  let le2 := le1.set ___kprog_a64_fo_rhs (.Vlong value)
  let le3 := le2.set ___a64_l_rhs (.Vlong value)
  obtain ⟨nc,callRun⟩ := call_run e le m (.Kseq setFo (.Kseq R K1)) entry cb vb tb kb co vo to ko value
    entryBinding width free cells cellSlot tags tagSlot cell kind
  have first : InternalRun ge 1 (.State procedure rhsLoop k e le m) (.State procedure body K1 e le m) := by
    rw [source.1]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have a : ∃ n, InternalRun ge n (.State procedure (.Ssequence call setFo) (.Kseq R K1) e le m)
      (.State procedure .Sskip (.Kseq R K1) e le2 m) :=
    ⟨_,(seq_run callRun).trans (setFo_run e le1 m (.Kseq R K1) (.Vlong value) (CC.PTree.gss _ _ _) ⟨value,rfl⟩)⟩
  have b : ∃ n, InternalRun ge n (.State procedure R K1 e le2 m) (.State procedure .Sskip K1 e le3 m) :=
    ⟨_,(seq_run (switch_run e le2 m (.Kseq setRhs K1))).trans
      (setRhs_run e le2 m K1 value (CC.PTree.gss _ _ _))⟩
  obtain ⟨na,a⟩ := a
  obtain ⟨nb,b⟩ := b
  have c : ∃ n, InternalRun ge n (.State procedure body K1 e le m) (.State procedure R K1 e le2 m) := by
    rw [source.2.1]
    exact ⟨_,seq_run a⟩
  obtain ⟨nc',c⟩ := c
  exact ⟨_,first.trans (c.trans (b.trans (loopExit body k e le3 m)))⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpRhs
