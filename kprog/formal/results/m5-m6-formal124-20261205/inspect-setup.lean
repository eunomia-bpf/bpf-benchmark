import KProgFormal.ClightRefinement.Arm64MemsetStackWrite
import KProgFormal.ClightRefinement.Arm64MemsetStart
import KProgFormal.ClightRefinement.Arm64MemsetStackInputs

set_option Elab.async false
set_option linter.unusedSimpArgs false

noncomputable section

namespace KProgFormal.ClightRefinement.Arm64MemsetStackSetup

open Arm64ProgramEntryAllocation (world)
open Arm64MemsetSource (handler)

private structure Parts where
  offsetLoop : CC.Stmt
  offsetBody : CC.Stmt
  address : CC.Stmt
  body : CC.Stmt
  afterChoice : CC.Stmt
  mathRest : CC.Stmt
  mathHas : CC.Stmt
  mathTail : CC.Stmt
  prepost : CC.Stmt
  hasIndex : CC.Stmt
  writeLoop : CC.Stmt
  writeBody : CC.Stmt
  tagLoop : CC.Stmt
  tagBody : CC.Stmt
  tagRoute : CC.Stmt
  tagCopy : CC.Stmt
  firstChoice : CC.Stmt
  copyImm : CC.Stmt
  copyIndex : CC.Stmt
  firstIf : CC.Stmt
  firstNo : CC.Stmt
  firstHas : CC.Stmt
  indexPair : CC.Stmt
  indexIf : CC.Stmt
  indexNo : CC.Stmt
  indexIsrc : CC.Stmt
  afterIndex : CC.Stmt
  immSet : CC.Stmt
  afterImm : CC.Stmt
  indexSet : CC.Stmt
  afterIndexZero : CC.Stmt
  readGuard : CC.Stmt
  afterGuard : CC.Stmt
  basePart : CC.Stmt
  baseIf : CC.Stmt
  baseNo : CC.Stmt
  baseCopy : CC.Stmt
  resultPart : CC.Stmt
  resultCopy : CC.Stmt
  resultEnd : CC.Stmt
  optionalAdd : CC.Stmt
  finalCopy : CC.Stmt
  addOffset : CC.Stmt
  copyOffset : CC.Stmt
  writeRest : CC.Stmt
  tagSet : CC.Stmt
  tagEnd : CC.Stmt
  addValue : CC.Expr

private def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let actual ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless actual.isAppOfArity ctor 2 do
        throwError "original memset offset setup changed"
      pure actual.getAppArgs
    Lean.logInfo "peel loop"
    let loop ← peel (← Lean.Elab.Term.elabTerm (← `(Arm64MemsetLoop.write)) none) ``CC.Stmt.Sloop
    Lean.logInfo "peel body"
    let body ← peel loop[0]! ``CC.Stmt.Ssequence
    Lean.logInfo "peel offset"
    let offset ← peel body[0]! ``CC.Stmt.Sloop
    Lean.logInfo "peel offsetParts"
    let offsetParts ← peel offset[0]! ``CC.Stmt.Ssequence
    Lean.logInfo "peel math0"
    let math0 ← peel (← Lean.Elab.Term.elabTerm (← `(Arm64Program.s_kprog_arm64_program_memset_8)) none) ``CC.Stmt.Ssequence
    Lean.logInfo "peel math1"
    let math1 ← peel math0[1]! ``CC.Stmt.Ssequence
    Lean.logInfo "peel math2"
    let math2 ← peel math1[1]! ``CC.Stmt.Ssequence
    Lean.logInfo "peel math3"
    let math3 ← peel math2[1]! ``CC.Stmt.Ssequence
    Lean.logInfo "peel address"
    let address ← peel body[1]! ``CC.Stmt.Ssequence
    Lean.logInfo "peel write"
    let write ← peel address[1]! ``CC.Stmt.Sloop
    Lean.logInfo "peel writeBody"
    let writeBody ← peel write[0]! ``CC.Stmt.Ssequence
    Lean.logInfo "peel writeRest"
    let writeRest ← peel writeBody[1]! ``CC.Stmt.Ssequence
    Lean.logInfo "peel tag"
    let tag ← peel writeRest[0]! ``CC.Stmt.Sloop
    Lean.logInfo "peel tagBody"
    let tagBody ← peel tag[0]! ``CC.Stmt.Ssequence
    Lean.logInfo "peel tagEnd"
    let tagEnd ← peel tagBody[1]! ``CC.Stmt.Ssequence
    let add ← Lean.Meta.withTransparency .all (Lean.Meta.whnf address[0]!)
    Lean.logInfo "peel first"
    let first ← peel offsetParts[0]! ``CC.Stmt.Ssequence
    let firstIf ← Lean.Meta.withTransparency .all (Lean.Meta.whnf first[0]!)
    Lean.logInfo "peel afterChoice"
    let afterChoice ← peel offsetParts[1]! ``CC.Stmt.Ssequence
    Lean.logInfo "peel indexPair"
    let indexPair ← peel afterChoice[0]! ``CC.Stmt.Ssequence
    let indexIf ← Lean.Meta.withTransparency .all (Lean.Meta.whnf indexPair[0]!)
    Lean.logInfo "peel afterIndex"
    let afterIndex ← peel afterChoice[1]! ``CC.Stmt.Ssequence
    Lean.logInfo "peel afterImm"
    let afterImm ← peel afterIndex[1]! ``CC.Stmt.Ssequence
    Lean.logInfo "peel afterZero"
    let afterZero ← peel afterImm[1]! ``CC.Stmt.Ssequence
    Lean.logInfo "peel tail"
    let tail ← peel math3[1]! ``CC.Stmt.Ssequence
    Lean.logInfo "peel base"
    let base ← peel tail[0]! ``CC.Stmt.Ssequence
    let baseIf ← Lean.Meta.withTransparency .all (Lean.Meta.whnf base[0]!)
    Lean.logInfo "peel result"
    let result ← peel tail[1]! ``CC.Stmt.Ssequence
    Lean.logInfo "peel final"
    let final ← peel result[1]! ``CC.Stmt.Ssequence
    Lean.Elab.Tactic.closeMainGoal `actual_memset_stack_setup
      (← Lean.Meta.mkAppM ``Parts.mk #[body[0]!,offset[0]!,body[1]!,loop[0]!,offsetParts[1]!,math1[1]!,math2[1]!,math3[1]!,
        math2[0]!,math3[0]!,address[1]!,write[0]!,writeRest[0]!,tag[0]!,writeRest[1]!,tagEnd[1]!,offsetParts[0]!,math0[0]!,math1[0]!,first[0]!,firstIf.getAppArgs[2]!,first[1]!,
        afterChoice[0]!,indexPair[0]!,indexIf.getAppArgs[2]!,indexPair[1]!,afterChoice[1]!,afterIndex[0]!,
        afterIndex[1]!,afterImm[0]!,afterImm[1]!,afterZero[0]!,afterZero[1]!,tail[0]!,base[0]!,
        baseIf.getAppArgs[2]!,base[1]!,tail[1]!,result[0]!,result[1]!,final[0]!,final[1]!,address[0]!,writeBody[0]!,writeBody[1]!,tagBody[0]!,tagBody[1]!,add.getAppArgs[1]!])


end KProgFormal.ClightRefinement.Arm64MemsetStackSetup
