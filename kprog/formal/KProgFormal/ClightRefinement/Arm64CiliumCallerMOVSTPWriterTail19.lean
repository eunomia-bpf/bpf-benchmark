import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterTag19

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterTail19
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerSPPreindex (delta)

private noncomputable def cold : CC.Stmt := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPWriterAddress19.rest)) none
    let sequence ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless sequence.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "original loss-tail sequence changed"
    let guard ← Lean.Meta.withTransparency .all (Lean.Meta.whnf sequence.getAppArgs[1]!)
    unless guard.isAppOfArity ``CC.Stmt.Sifthenelse 3 do throwError "original loss-tail comparison changed"
    Lean.Elab.Tactic.closeMainGoal `actual_loss_cold guard.getAppArgs[1]!

private noncomputable def readStmt : CC.Stmt := .Sset _t'14176 (.Evar ___a64_sp CC.tlong)
private noncomputable def guardStmt : CC.Stmt := .Sifthenelse
  (.Ebinop .Olt (.Etempvar ___a64_loss_off__2 CC.tlong) (.Etempvar _t'14176 CC.tlong) CC.tint) cold .Sskip

theorem rest_source : Arm64CiliumCallerMOVSTPWriterAddress19.rest = .Ssequence readStmt guardStmt := rfl
noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv := le.set _t'14176 (.Vlong delta)

/-- The actual word24 and tagword stores preserve the reached bound SP. -/
theorem temp_frame (le : CC.TempEnv) (id : CC.Ident) (different : id ≠ _t'14176) :
    (resultEnv le).get id = le.get id := CC.PTree.gso _ _ _ _ (Ne.symm different)

theorem sp_read {m before : CC.Mem} {header : Storage m} {value original : BitVec 64}
    (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (word : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := before) header value)
    (tags : Arm64CiliumCallerMOVSTPWriterTag19.Store (before := word.after) header original)
    (read : CC.Mem.load .Mint64 before (scalars.block 0) 0 = some (.Vlong delta)) :
    CC.Mem.load .Mint64 tags.after (scalars.block 0) 0 = some (.Vlong delta) :=
  (Arm64CiliumCallerMOVSTPWriterTag19.bound_frame tags (scalars.binding 0)
    (by decide +kernel) .Mint64 0).trans
    ((Arm64CiliumCallerMOVSTPWriterWord19.bound_frame word (scalars.binding 0)
      (by decide +kernel) .Mint64 0).trans read)

noncomputable def incomingEnv {m : CC.Mem} (header : Storage m)
    (le : CC.TempEnv) (original : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerMOVSTPWriterTag19.resultEnv header
    (Arm64CiliumCallerMOVSTPWriterTagIndex19.resultEnv le) original

theorem loss_offset {m : CC.Mem} (header : Storage m) (le : CC.TempEnv) (original : BitVec 64)
    (offset : le.get ___a64_loss_off__2 = some (.Vlong (delta + (24#64)))) :
    (incomingEnv header le original).get ___a64_loss_off__2 = some (.Vlong (delta + (24#64))) := by
  simpa +decide only [incomingEnv,Arm64CiliumCallerMOVSTPWriterTag19.resultEnv,
    Arm64CiliumCallerMOVSTPWriterTag19.loadEnv,Arm64CiliumCallerMOVSTPWriterTag19.pointerEnv,
    Arm64CiliumCallerMOVSTPWriterTagIndex19.resultEnv,CC.PTree.gso] using offset

private theorem read_step_bound (e : CC.Env) (block : CC.Block)
    (binding : e.get ___a64_sp = some (block,CC.tlong))
    (le : CC.TempEnv) (before : CC.Mem)
    (read : CC.Mem.load .Mint64 before block 0 = some (.Vlong delta)) (k : CC.Cont) :
    CC.doStep ge (.State procedure readStmt k e le before) =
      some (CC.E0,.State procedure .Sskip k e (resultEnv le) before) := by
  simp only [readStmt,CC.doStep,CC.doEvalExpr,CC.lvalOfVar,binding,ite_true]
  change (match CC.Mem.load .Mint64 before block 0 with
    | some v => some (CC.E0,CC.State.State procedure .Sskip k e (le.set _t'14176 v) before)
    | none => none) = _
  rw [read]
  rfl

private theorem read_step {m : CC.Mem} (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (le : CC.TempEnv) (before : CC.Mem)
    (read : CC.Mem.load .Mint64 before (scalars.block 0) 0 = some (.Vlong delta)) (k : CC.Cont) :
    CC.doStep ge (.State procedure readStmt k (allocation m).1 le before) =
      some (CC.E0,.State procedure .Sskip k (allocation m).1 (resultEnv le) before) :=
  read_step_bound (allocation m).1 (scalars.block 0) (scalars.binding 0) le before read k

private theorem guard_step {m : CC.Mem} (le : CC.TempEnv) (before : CC.Mem)
    (offset : le.get ___a64_loss_off__2 = some (.Vlong (delta + (24#64)))) (k : CC.Cont) :
    CC.doStep ge (.State procedure guardStmt k (allocation m).1 (resultEnv le) before) =
      some (CC.E0,.State procedure .Sskip k (allocation m).1 (resultEnv le) before) := by
  have off : (resultEnv le).get ___a64_loss_off__2 = some (.Vlong (delta + (24#64))) := by
    simpa +decide only [resultEnv,CC.PTree.gso] using offset
  have sp : (resultEnv le).get _t'14176 = some (.Vlong delta) := CC.PTree.gss _ _ _
  simp only [guardStmt,CC.doStep,CC.doEvalExpr,off,sp] <;> rfl

/-- Read the actual SP, reject loss_off=SP+24 < SP, and exit the three
original loops. The direct STP writer returns Sskip at its actual continuation. -/
theorem execute {m : CC.Mem} (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (le : CC.TempEnv) (before : CC.Mem)
    (read : CC.Mem.load .Mint64 before (scalars.block 0) 0 = some (.Vlong delta))
    (offset : le.get ___a64_loss_off__2 = some (.Vlong (delta + (24#64)))) (k : CC.Cont) :
    InternalRun ge 11
      (.State procedure .Sskip (Arm64CiliumCallerMOVSTPWriterAddress19.continuation
        (Arm64CiliumCallerMOVSTPWriterPrefix19.continuation k)) (allocation m).1 le before)
      (.State procedure .Sskip k (allocation m).1 (resultEnv le) before) := by
  unfold Arm64CiliumCallerMOVSTPWriterAddress19.continuation Arm64CiliumCallerMOVSTPWriterPrefix19.continuation
  rw [rest_source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (read_step scalars le before read _)) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (guard_step le before offset _)) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

/-- Complete the original scalar tag loop and first-slot writer tail on the
same derived tagStore, using only reached reads and selected write rights. -/
theorem advance {m before : CC.Mem} (header : Storage m)
    (scalars : Arm64CiliumCallerEntryScalars.Locals m) (le : CC.TempEnv) (original : BitVec 64)
    (tagWritable : CC.Mem.validAccess before .Mint64 (header.block 2) 0 .Writable = true)
    (index : le.get ___a64_stw_tag_index__4 = some (.Vlong (24#64)))
    (tag : le.get ___a64_stw_tag__4 = some (.Vint (0#32)))
    (offset : le.get ___a64_loss_off__2 = some (.Vlong (delta + (24#64))))
    (read : CC.Mem.load .Mint64 before (header.block 2) 0 = some (.Vlong original))
    (spRead : CC.Mem.load .Mint64 before (scalars.block 0) 0 = some (.Vlong delta)) (k : CC.Cont) :
    ∃ tagsWritten : Arm64CiliumCallerMOVSTPWriterTag19.Store (before := before) header original,
      CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerMOVSTPWriterTagIndex19.stage
          (Arm64CiliumCallerMOVSTPWriterAddress19.continuation
            (Arm64CiliumCallerMOVSTPWriterPrefix19.continuation k)) (allocation m).1 le before)
        CC.E0 (.State procedure .Sskip k (allocation m).1
          (resultEnv (incomingEnv header le original)) tagsWritten.after) := by
  obtain ⟨tagsWritten,writerRun⟩ := Arm64CiliumCallerMOVSTPWriterTag19.from_index header le original
    tagWritable index tag read (Arm64CiliumCallerMOVSTPWriterAddress19.continuation
      (Arm64CiliumCallerMOVSTPWriterPrefix19.continuation k))
  have current := (Arm64CiliumCallerMOVSTPWriterTag19.bound_frame tagsWritten (scalars.binding 0)
    (by decide +kernel) .Mint64 0).trans spRead
  have tailRun := execute scalars (incomingEnv header le original) tagsWritten.after current
    (loss_offset header le original offset) k
  refine ⟨tagsWritten,?_⟩
  simpa only [incomingEnv,CC.Eapp,CC.E0,List.nil_append] using star_trans writerRun tailRun.sound

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterTail19
