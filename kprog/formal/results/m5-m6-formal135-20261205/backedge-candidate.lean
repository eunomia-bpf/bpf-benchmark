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

def continuation (k : CC.Cont) : CC.Cont := .Kloop1 body .Sskip k

def tailTemps (le : CC.TempEnv) : CC.TempEnv :=
  le.set Arm64Program.___a64_mt_step (.Vlong 8)

/-- The first aligned transfer advances eight bytes through the exported tail. -/
theorem first (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (hi : le.get Arm64Program.___a64_mt_i = some (.Vlong 0))
    (hlen : le.get Arm64Program.___a64_mt_len = some (.Vlong 16))
    (hat : le.get Arm64Program.___a64_mt_at = some (.Vlong 64)) :
    InternalRun world 9 (.State handler tail (continuation k) e le m)
      (.State handler Arm64MemsetTagTransfer.loop k e
        ((tailTemps le).set Arm64Program.___a64_mt_i (.Vlong 8)) m) := by
  rw [loop_source]
  apply internalRun_of_steps
  all_goals
    simp +decide only [steps,InternalPath,InternalState,CC.doStep,tail,continuation,tailTemps,
      Arm64Program.s_kprog_arm64_program_memset_119,Arm64Program.s_kprog_arm64_program_memset_120,
      CC.doEvalExpr,hi,hlen,hat,CC.PTree.gso,CC.PTree.gss,CC.Cop.semBinaryOperation,
      CC.Cop.boolVal,CC.Cop.classifyBool,CC.Cop.classifySub,CC.Cop.classifyAdd,CC.Cop.semSub,CC.Cop.semAdd,CC.Cop.semAnd,CC.Cop.semCmp,CC.Cop.classifyCmp,
      CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,
      CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntLong,CC.typeof,CC.typeconv,
      CC.removeAttributes,CC.tattr,CC.Archi.ptr64,CC.tint,CC.tuint,CC.tulong,
      CC.Integers.Int.repr,CC.Integers.Int64.repr,CC.Integers.MI.repr,
      CC.Integers.Int.unsigned,CC.Integers.MI.unsigned,CC.Integers.Int64.add,
      CC.Integers.Int64.sub,CC.Integers.Int64.and,CC.Integers.MI.add,
      CC.Integers.MI.sub,CC.Integers.MI.and,CC.Integers.Int64.cmpu,CC.Integers.MI.cmpu,
      CC.Integers.MI.ltu,CC.E0,CC.Eapp,ite_true,ite_false,List.nil_append]

/-- The last aligned transfer exits at the guard before incrementing the counter. -/
theorem last (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (hi : le.get Arm64Program.___a64_mt_i = some (.Vlong 8))
    (hlen : le.get Arm64Program.___a64_mt_len = some (.Vlong 16))
    (hat : le.get Arm64Program.___a64_mt_at = some (.Vlong 72)) :
    InternalRun world 7 (.State handler tail (continuation k) e le m)
      (.State handler .Sskip k e (tailTemps le) m) := by
  apply internalRun_of_steps
  all_goals
    simp +decide only [steps,InternalPath,InternalState,CC.doStep,tail,continuation,tailTemps,
      Arm64Program.s_kprog_arm64_program_memset_119,Arm64Program.s_kprog_arm64_program_memset_120,
      CC.doEvalExpr,hi,hlen,hat,CC.PTree.gso,CC.PTree.gss,CC.Cop.semBinaryOperation,
      CC.Cop.boolVal,CC.Cop.classifyBool,CC.Cop.classifySub,CC.Cop.classifyAdd,CC.Cop.semSub,CC.Cop.semAdd,CC.Cop.semAnd,CC.Cop.semCmp,CC.Cop.classifyCmp,
      CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,
      CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntLong,CC.typeof,CC.typeconv,
      CC.removeAttributes,CC.tattr,CC.Archi.ptr64,CC.tint,CC.tuint,CC.tulong,
      CC.Integers.Int.repr,CC.Integers.Int64.repr,CC.Integers.MI.repr,
      CC.Integers.Int.unsigned,CC.Integers.MI.unsigned,CC.Integers.Int64.add,
      CC.Integers.Int64.sub,CC.Integers.Int64.and,CC.Integers.MI.add,
      CC.Integers.MI.sub,CC.Integers.MI.and,CC.Integers.Int64.cmpu,CC.Integers.MI.cmpu,
      CC.Integers.MI.ltu,CC.E0,CC.Eapp,ite_true,ite_false,List.nil_append]

end KProgFormal.ClightRefinement.Arm64MemsetTagTransferBackedge
