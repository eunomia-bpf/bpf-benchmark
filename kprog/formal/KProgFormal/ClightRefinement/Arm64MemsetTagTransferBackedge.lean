import KProgFormal.ClightRefinement.Arm64MemsetTagTransfer

set_option Elab.async false
set_option maxHeartbeats 2000000
set_option linter.unusedSimpArgs false

noncomputable section

namespace KProgFormal.ClightRefinement.Arm64MemsetTagTransferBackedge

open Arm64ProgramEntryAllocation (world)
open Arm64MemsetSource (handler)

private structure Parts where
  body : CC.Stmt
  work : CC.Stmt
  address : CC.Stmt
  selected : CC.Stmt
  tail : CC.Stmt

private def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let actual ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless actual.isAppOfArity ctor arity do throwError "memset transfer backedge source changed"
      pure actual.getAppArgs
    let loop ← peel (← Lean.Elab.Term.elabTerm (← `(Arm64MemsetTagTransfer.loop)) none) ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let work ← peel body[1]! ``CC.Stmt.Ssequence 2
    let rest ← peel work[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_transfer_backedge
      (← Lean.Meta.mkAppM ``Parts.mk #[loop[0]!,body[1]!,work[0]!,rest[0]!,rest[1]!])

private def cachePart (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_transfer_backedge_part
    (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))

def body : CC.Stmt := by run_tac cachePart (← `(parts.body))
def work : CC.Stmt := by run_tac cachePart (← `(parts.work))
def address : CC.Stmt := by run_tac cachePart (← `(parts.address))
def selected : CC.Stmt := by run_tac cachePart (← `(parts.selected))
def tail : CC.Stmt := by run_tac cachePart (← `(parts.tail))

theorem loop_source : Arm64MemsetTagTransfer.loop = .Sloop body .Sskip := rfl
theorem work_source : work = .Ssequence address (.Ssequence selected tail) := rfl

private def setStep : CC.Stmt := by
  run_tac do
    let t ← Lean.Elab.Term.elabTerm (← `(tail)) none
    let t ← Lean.Meta.withTransparency .all (Lean.Meta.whnf t)
    Lean.Elab.Tactic.closeMainGoal `actual_tail_set t.getAppArgs[0]!
private def rest : CC.Stmt := by
  run_tac do
    let t ← Lean.Elab.Term.elabTerm (← `(tail)) none
    let t ← Lean.Meta.withTransparency .all (Lean.Meta.whnf t)
    Lean.Elab.Tactic.closeMainGoal `actual_tail_rest t.getAppArgs[1]!
private def guard : CC.Stmt := by
  run_tac do
    let t ← Lean.Elab.Term.elabTerm (← `(rest)) none
    let t ← Lean.Meta.withTransparency .all (Lean.Meta.whnf t)
    Lean.Elab.Tactic.closeMainGoal `actual_tail_guard t.getAppArgs[0]!
private def advance : CC.Stmt := by
  run_tac do
    let t ← Lean.Elab.Term.elabTerm (← `(rest)) none
    let t ← Lean.Meta.withTransparency .all (Lean.Meta.whnf t)
    Lean.Elab.Tactic.closeMainGoal `actual_tail_advance t.getAppArgs[1]!
private theorem tail_source : tail = .Ssequence setStep rest := rfl
private theorem rest_source : rest = .Ssequence guard advance := rfl

def continuation (k : CC.Cont) : CC.Cont := .Kloop1 body .Sskip k
def tailTemps (le : CC.TempEnv) : CC.TempEnv :=
  le.set Arm64Program.___a64_mt_step (.Vlong 8)

private theorem set_step (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (location : BitVec 64) (hat : le.get Arm64Program.___a64_mt_at = some (.Vlong location))
    (aligned : location = 64 ∨ location = 72) :
    CC.doStep world (.State handler setStep k e le m) =
      some (CC.E0,.State handler .Sskip k e (tailTemps le) m) := by
  rcases aligned with rfl | rfl
  all_goals
    simp only [CC.doStep,setStep,Arm64Program.s_kprog_arm64_program_memset_119,tailTemps,CC.doEvalExpr,hat,CC.Cop.semBinaryOperation,
      CC.Cop.boolVal,CC.Cop.classifyBool,CC.Cop.classifySub,CC.Cop.classifyAdd,CC.Cop.semSub,CC.Cop.semAdd,CC.Cop.semAnd,CC.Cop.semCmp,CC.Cop.classifyCmp,
      CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,
      CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntLong,CC.typeof,CC.typeconv,
      CC.removeAttributes,CC.tattr,CC.Archi.ptr64,CC.tint,CC.tuint,CC.tulong,
      CC.Integers.Int.repr,CC.Integers.Int64.repr,CC.Integers.MI.repr,
      CC.Integers.Int.unsigned,CC.Integers.MI.unsigned,CC.Integers.Int64.add,
      CC.Integers.Int64.sub,CC.Integers.Int64.and,CC.Integers.MI.add,
      CC.Integers.MI.sub,CC.Integers.MI.and,CC.Integers.Int64.cmpu,CC.Integers.MI.cmpu,
      CC.Integers.MI.ltu]
    rfl

private theorem guard_step (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (i : BitVec 64) (hi : le.get Arm64Program.___a64_mt_i = some (.Vlong i))
    (hlen : le.get Arm64Program.___a64_mt_len = some (.Vlong 16))
    (which : i = 0 ∨ i = 8) :
    CC.doStep world (.State handler guard k e (tailTemps le) m) =
      some (CC.E0,.State handler (if i = 8 then .Sbreak else .Sskip) k e (tailTemps le) m) := by
  rcases which with rfl | rfl
  all_goals
    simp +decide only [CC.doStep,guard,tailTemps,CC.PTree.gso,CC.PTree.gss,hi,hlen,CC.doEvalExpr,CC.Cop.semBinaryOperation,
      CC.Cop.boolVal,CC.Cop.classifyBool,CC.Cop.classifySub,CC.Cop.classifyAdd,CC.Cop.semSub,CC.Cop.semAdd,CC.Cop.semAnd,CC.Cop.semCmp,CC.Cop.classifyCmp,
      CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,
      CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntLong,CC.typeof,CC.typeconv,
      CC.removeAttributes,CC.tattr,CC.Archi.ptr64,CC.tint,CC.tuint,CC.tulong,
      CC.Integers.Int.repr,CC.Integers.Int64.repr,CC.Integers.MI.repr,
      CC.Integers.Int.unsigned,CC.Integers.MI.unsigned,CC.Integers.Int64.add,
      CC.Integers.Int64.sub,CC.Integers.Int64.and,CC.Integers.MI.add,
      CC.Integers.MI.sub,CC.Integers.MI.and,CC.Integers.Int64.cmpu,CC.Integers.MI.cmpu,
      CC.Integers.MI.ltu]
    rfl

private theorem advance_step (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (hi : le.get Arm64Program.___a64_mt_i = some (.Vlong 0)) :
    CC.doStep world (.State handler advance k e (tailTemps le) m) =
      some (CC.E0,.State handler .Sskip k e
        ((tailTemps le).set Arm64Program.___a64_mt_i (.Vlong 8)) m) := by
  simp +decide only [CC.doStep,advance,tailTemps,CC.PTree.gso,CC.PTree.gss,hi,CC.doEvalExpr,CC.Cop.semBinaryOperation,
      CC.Cop.boolVal,CC.Cop.classifyBool,CC.Cop.classifySub,CC.Cop.classifyAdd,CC.Cop.semSub,CC.Cop.semAdd,CC.Cop.semAnd,CC.Cop.semCmp,CC.Cop.classifyCmp,
      CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,
      CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntLong,CC.typeof,CC.typeconv,
      CC.removeAttributes,CC.tattr,CC.Archi.ptr64,CC.tint,CC.tuint,CC.tulong,
      CC.Integers.Int.repr,CC.Integers.Int64.repr,CC.Integers.MI.repr,
      CC.Integers.Int.unsigned,CC.Integers.MI.unsigned,CC.Integers.Int64.add,
      CC.Integers.Int64.sub,CC.Integers.Int64.and,CC.Integers.MI.add,
      CC.Integers.MI.sub,CC.Integers.MI.and,CC.Integers.Int64.cmpu,CC.Integers.MI.cmpu,
      CC.Integers.MI.ltu]
  rfl

/-- The first aligned transfer advances to the next eight-byte boundary. -/
theorem first (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (hi : le.get Arm64Program.___a64_mt_i = some (.Vlong 0))
    (hlen : le.get Arm64Program.___a64_mt_len = some (.Vlong 16))
    (hat : le.get Arm64Program.___a64_mt_at = some (.Vlong 64)) :
    InternalRun world 9 (.State handler tail (continuation k) e le m)
      (.State handler Arm64MemsetTagTransfer.loop k e
        ((tailTemps le).set Arm64Program.___a64_mt_i (.Vlong 8)) m) := by
  rw [tail_source,loop_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (set_step e le m _ 64 hat (.inl rfl))) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [rest_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  have test := guard_step e le m (.Kseq advance (continuation k)) 0 hi hlen (.inl rfl)
  try simp only [show (0#64) ≠ 8 by decide,ite_false] at test
  refine .step trivial (CC.doStep_sound _ _ _ _ test) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (advance_step e le m _ hi)) ?_
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))

/-- The final aligned transfer exits before incrementing its counter. -/
theorem last (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (hi : le.get Arm64Program.___a64_mt_i = some (.Vlong 8))
    (hlen : le.get Arm64Program.___a64_mt_len = some (.Vlong 16))
    (hat : le.get Arm64Program.___a64_mt_at = some (.Vlong 72)) :
    InternalRun world 7 (.State handler tail (continuation k) e le m)
      (.State handler .Sskip k e (tailTemps le) m) := by
  rw [tail_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (set_step e le m _ 72 hat (.inr rfl))) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [rest_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  have test := guard_step e le m (.Kseq advance (continuation k)) 8 hi hlen (.inr rfl)
  try simp only [ite_true] at test
  refine .step trivial (CC.doStep_sound _ _ _ _ test) ?_
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))

end KProgFormal.ClightRefinement.Arm64MemsetTagTransferBackedge
