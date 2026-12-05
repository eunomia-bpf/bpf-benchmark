import KProgFormal.ClightRefinement.Arm64MemcpyReadAbiContext

set_option Elab.async false
set_option linter.unusedSimpArgs false

noncomputable section

namespace KProgFormal.ClightRefinement.Arm64MemcpyReadDispatch

open Arm64ProgramEntryAllocation (world)
open Arm64MemcpyReadCall (reader)

private structure Parts where
  loop : CC.Stmt
  body : CC.Stmt
  tag : CC.Stmt
  tail : CC.Stmt
  route : CC.Stmt
  valueCopy : CC.Stmt
  choose : CC.Stmt
  branch : CC.Stmt
  baseTest : CC.Stmt
  checks : CC.Stmt
  tagTest : CC.Stmt
  boolCast : CC.Stmt
  selected : CC.Stmt
  base : CC.Stmt
  read : CC.Stmt

private def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let actual ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless actual.isAppOfArity ctor arity do throwError "exported memory-reader route changed"
      pure actual.getAppArgs
    let route ← Lean.Elab.Term.elabTerm (← `(Arm64MemcpyReadSelect.afterSelect)) none
    let loop ← peel route ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let tail ← peel body[1]! ``CC.Stmt.Ssequence 2
    let dispatch ← peel tail[0]! ``CC.Stmt.Ssequence 2
    let choose ← peel dispatch[0]! ``CC.Stmt.Sifthenelse 3
    let baseTest ← peel choose[1]! ``CC.Stmt.Sifthenelse 3
    let checks ← peel baseTest[2]! ``CC.Stmt.Ssequence 2
    let branch ← peel dispatch[1]! ``CC.Stmt.Sifthenelse 3
    let selected ← peel branch[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `exported_memory_reader_dispatch
      (← Lean.Meta.mkAppM ``Parts.mk #[route,loop[0]!,body[0]!,body[1]!,tail[0]!,tail[1]!,
        dispatch[0]!,dispatch[1]!,choose[1]!,baseTest[2]!,checks[0]!,checks[1]!,
        branch[1]!,selected[0]!,selected[1]!])

private def cachePart (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `exported_memory_reader_dispatch_part
    (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private def loop : CC.Stmt := by run_tac cachePart (← `(parts.loop))
private def body : CC.Stmt := by run_tac cachePart (← `(parts.body))
private def tag : CC.Stmt := by run_tac cachePart (← `(parts.tag))
private def tail : CC.Stmt := by run_tac cachePart (← `(parts.tail))
private def route : CC.Stmt := by run_tac cachePart (← `(parts.route))
private def valueCopy : CC.Stmt := by run_tac cachePart (← `(parts.valueCopy))
private def choose : CC.Stmt := by run_tac cachePart (← `(parts.choose))
private def branch : CC.Stmt := by run_tac cachePart (← `(parts.branch))
private def baseTest : CC.Stmt := by run_tac cachePart (← `(parts.baseTest))
private def checks : CC.Stmt := by run_tac cachePart (← `(parts.checks))
private def tagTest : CC.Stmt := by run_tac cachePart (← `(parts.tagTest))
private def boolCast : CC.Stmt := by run_tac cachePart (← `(parts.boolCast))
private def selected : CC.Stmt := by run_tac cachePart (← `(parts.selected))
def base : CC.Stmt := by run_tac cachePart (← `(parts.base))
def read : CC.Stmt := by run_tac cachePart (← `(parts.read))

theorem source : Arm64MemcpyReadSelect.afterSelect = loop := rfl
private theorem loop_source : loop = .Sloop body .Sbreak := rfl
private theorem body_source : body = .Ssequence tag tail := rfl
private theorem tail_source : tail = .Ssequence route valueCopy := rfl
private theorem route_source : route = .Ssequence choose branch := rfl
private theorem checks_source : checks = .Ssequence tagTest boolCast := rfl
private theorem selected_source : selected = .Ssequence base read := rfl

def continuation (k : CC.Cont) : CC.Cont :=
  .Kseq read (.Kseq valueCopy (.Kloop1 body .Sbreak k))

def temps (le : CC.TempEnv) : CC.TempEnv :=
  ((le.set Arm64Program.___a64_mrd_tag (.Vint 4)).set Arm64Program._t'66 (.Vint 1)).set
    Arm64Program._t'66 (.Vint 1)

/-- The exported tag copy and base/tag guards enter the real R1 pointer route. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (hbase : le.get Arm64Program._base = some (.Vlong 1))
    (htag : le.get Arm64Program.___a64_memory_tag = some (.Vint ((4#8).setWidth 32))) :
    InternalRun world 15 (.State reader Arm64MemcpyReadSelect.afterSelect k e le m)
      (.State reader base (continuation k) e (temps le) m) := by
  rw [source,loop_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [body_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (by
    simp only [tag,CC.doStep,CC.doEvalExpr,htag]
    rfl)) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [tail_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [route_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step (mid := .State reader baseTest _ e _ m) trivial (CC.doStep_sound _ _ _ _ (by
    simp +decide only [choose,CC.doStep,CC.doEvalExpr,CC.PTree.gso,hbase]
    rfl)) ?_
  refine .step (mid := .State reader checks _ e _ m) trivial (CC.doStep_sound _ _ _ _ (by
    simp +decide only [baseTest,CC.doStep,CC.doEvalExpr,CC.PTree.gso,hbase]
    rfl)) ?_
  rw [checks_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (by
    simp only [tagTest,CC.doStep,CC.doEvalExpr,CC.PTree.gss]
    rfl)) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (by
    simp only [boolCast,CC.doStep,CC.doEvalExpr,CC.PTree.gss]
    rfl)) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step (mid := .State reader selected _ e _ m) trivial (CC.doStep_sound _ _ _ _ (by
    simp only [branch,CC.doStep,CC.doEvalExpr,CC.PTree.gss]
    rfl)) ?_
  rw [selected_source]
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

/-- The two exported destination names retain all other reader inputs. -/
theorem kept (le : CC.TempEnv) (key : CC.Ident)
    (tagOther : Arm64Program.___a64_mrd_tag ≠ key) (conditionOther : Arm64Program._t'66 ≠ key) :
    (temps le).get key = le.get key := by
  simp only [temps,CC.PTree.gso _ _ _ _ conditionOther,CC.PTree.gso _ _ _ _ tagOther]

end KProgFormal.ClightRefinement.Arm64MemcpyReadDispatch
