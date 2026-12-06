import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterPrefix
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterTagLoop

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterTail
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerSPPreindex (delta)

private noncomputable def cold : CC.Stmt := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVMemoryWriterAddress.rest)) none
    let sequence ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless sequence.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "original loss-tail sequence changed"
    let guard ← Lean.Meta.withTransparency .all (Lean.Meta.whnf sequence.getAppArgs[1]!)
    unless guard.isAppOfArity ``CC.Stmt.Sifthenelse 3 do throwError "original loss-tail comparison changed"
    Lean.Elab.Tactic.closeMainGoal `actual_loss_cold guard.getAppArgs[1]!

private noncomputable def readStmt : CC.Stmt := .Sset _t'14460 (.Evar ___a64_sp CC.tlong)
private noncomputable def guardStmt : CC.Stmt := .Sifthenelse
  (.Ebinop .Olt (.Etempvar ___a64_loss_off CC.tlong) (.Etempvar _t'14460 CC.tlong) CC.tint) cold .Sskip

theorem rest_source : Arm64CiliumCallerMOVMemoryWriterAddress.rest = .Ssequence readStmt guardStmt := rfl
theorem break_source : s_trusted_arm64_arm64_sim_xdp_162 = .Sbreak := rfl
noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv := le.set _t'14460 (.Vlong delta)

theorem sp_read {m supplied : CC.Mem} {locals : Arm64CiliumCallerDefaults.Locals m}
    {base original : BitVec 64}
    (cache : Arm64CiliumCallerReturnMemory.Store (supplied := supplied) locals base)
    (header : Storage m) (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (word : Arm64CiliumCallerMemoryWriterWord.Store (before := cache.after) header base)
    (payload : Arm64CiliumCallerMemoryWriterPayload.Store (before := word.after) header)
    (tags : Arm64CiliumCallerMemoryWriterTag.Store (before := payload.after) header original)
    (read : CC.Mem.load .Mint64 supplied (scalars.block 0) 0 = some (.Vlong delta)) :
    CC.Mem.load .Mint64 tags.after (scalars.block 0) 0 = some (.Vlong delta) := by
  have cached := Arm64CiliumCallerMOVReturnCache.bound_frame cache (scalars.binding 0)
    (by decide +kernel) (by decide +kernel) .Mint64 0
  have wordFrame := Arm64CiliumCallerMOVMemoryWriterWord.bound_frame word (scalars.binding 0)
    (by decide +kernel) .Mint64 0
  have payloadFrame := Arm64CiliumCallerMOVMemoryWriterPayload.bound_frame payload (scalars.binding 0)
    (by decide +kernel) .Mint64 0
  have tagFrame := Arm64CiliumCallerMOVMemoryWriterTag.bound_frame tags (scalars.binding 0)
    (by decide +kernel) .Mint64 0
  exact tagFrame.trans (payloadFrame.trans (wordFrame.trans (cached.trans read)))

noncomputable def incomingEnv {m : CC.Mem} (header : Storage m)
    (le : CC.TempEnv) (original : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerMOVMemoryWriterTag.resultEnv header
    (Arm64CiliumCallerMOVMemoryWriterTagLoop.inputEnv le) original

/-- Preserve the actual Address-result loss offset through tag-loop temporaries. -/
theorem loss_offset {m : CC.Mem} (header : Storage m) (le : CC.TempEnv) (original : BitVec 64)
    (offset : le.get ___a64_loss_off = some (.Vlong delta)) :
    (incomingEnv header le original).get ___a64_loss_off = some (.Vlong delta) := by
  simpa +decide only [incomingEnv,Arm64CiliumCallerMOVMemoryWriterTag.resultEnv,
    Arm64CiliumCallerMOVMemoryWriterTag.loadEnv,Arm64CiliumCallerMOVMemoryWriterTag.pointerEnv,
    Arm64CiliumCallerMOVMemoryWriterTagLoop.inputEnv,Arm64CiliumCallerMOVMemoryWriterTagLoop.indexEnv,
    CC.PTree.gso] using offset

/-- Derive the offset from the actual address setup and mask/unmaterialization
TempEnv frames, rather than assuming an old caller incoming environment. -/
theorem address_offset {m : CC.Mem} (header : Storage m) (le : CC.TempEnv)
    (base original : BitVec 64) :
    (incomingEnv header
      (Arm64CiliumCallerMOVMemoryWriterUnmaterialize.resultEnv
        (Arm64CiliumCallerMOVMemoryWriterMask.resultEnv
          (Arm64CiliumCallerMOVMemoryWriterAddress.resultEnv le delta base) base) base)
      original).get ___a64_loss_off = some (.Vlong delta) := by
  apply loss_offset
  rw [Arm64CiliumCallerMOVMemoryWriterUnmaterialize.temp_frame _ base ___a64_loss_off
    (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel)]
  rw [Arm64CiliumCallerMOVMemoryWriterMask.temp_frame _ base ___a64_loss_off
    (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel)]
  exact (Arm64CiliumCallerMOVMemoryWriterAddress.values le delta base).1

private theorem read_step_bound (e : CC.Env) (block : CC.Block)
    (binding : e.get ___a64_sp = some (block,CC.tlong))
    (le : CC.TempEnv) (before : CC.Mem)
    (read : CC.Mem.load .Mint64 before block 0 = some (.Vlong delta)) (k : CC.Cont) :
    CC.doStep ge (.State procedure readStmt k e le before) =
      some (CC.E0,.State procedure .Sskip k e (resultEnv le) before) := by
  simp only [readStmt,CC.doStep,CC.doEvalExpr,CC.lvalOfVar,binding,ite_true]
  change (match CC.Mem.load .Mint64 before block 0 with
    | some v => some (CC.E0,CC.State.State procedure .Sskip k e (le.set _t'14460 v) before)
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
    (offset : le.get ___a64_loss_off = some (.Vlong delta)) (k : CC.Cont) :
    CC.doStep ge (.State procedure guardStmt k (allocation m).1 (resultEnv le) before) =
      some (CC.E0,.State procedure .Sskip k (allocation m).1 (resultEnv le) before) := by
  have off : (resultEnv le).get ___a64_loss_off = some (.Vlong delta) := by
    simpa +decide only [resultEnv,CC.PTree.gso] using offset
  have sp : (resultEnv le).get _t'14460 = some (.Vlong delta) := CC.PTree.gss _ _ _
  simp only [guardStmt,CC.doStep,CC.doEvalExpr,off,sp] <;> rfl

/-- Consume the actual SP read and loss_off=SP comparison, skip its original
cold branch and exit the three original writer loops to the original rest. -/
theorem execute {m : CC.Mem} (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (le : CC.TempEnv) (before : CC.Mem)
    (read : CC.Mem.load .Mint64 before (scalars.block 0) 0 = some (.Vlong delta))
    (offset : le.get ___a64_loss_off = some (.Vlong delta)) (k : CC.Cont) :
    InternalRun ge 12
      (.State procedure .Sskip (Arm64CiliumCallerMOVMemoryWriterAddress.continuation
        (Arm64CiliumCallerMOVMemoryWriterPrefix.continuation k)) (allocation m).1 le before)
      (.State procedure Arm64CiliumCallerMOVMemoryWriterPrefix.rest k (allocation m).1 (resultEnv le) before) := by
  unfold Arm64CiliumCallerMOVMemoryWriterAddress.continuation Arm64CiliumCallerMOVMemoryWriterPrefix.continuation
  rw [rest_source,break_source]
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
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

/-- Complete the original payload/tag stores and final writer loops using
only actual reached reads and selected write permissions on the same heap. -/
theorem advance {m before : CC.Mem} (header : Storage m)
    (scalars : Arm64CiliumCallerEntryScalars.Locals m) (le : CC.TempEnv) (original : BitVec 64)
    (payloadWritable : CC.Mem.validAccess before .Mint64 (header.block 1) 0 .Writable = true)
    (tagWritable : CC.Mem.validAccess before .Mint64 (header.block 2) 0 .Writable = true)
    (index : le.get ___a64_stw_tag_index = some (.Vlong (0#64)))
    (payloadValue : le.get ___a64_stw_payload = some (.Vlong (0#64)))
    (tag : le.get ___a64_stw_tag = some (.Vint (10#32)))
    (offset : le.get ___a64_loss_off = some (.Vlong delta))
    (read : CC.Mem.load .Mint64 before (header.block 2) 0 = some (.Vlong original))
    (spRead : CC.Mem.load .Mint64 before (scalars.block 0) 0 = some (.Vlong delta)) (k : CC.Cont) :
    ∃ payload : Arm64CiliumCallerMemoryWriterPayload.Store (before := before) header,
      ∃ tagsWritten : Arm64CiliumCallerMemoryWriterTag.Store (before := payload.after) header original,
        CC.Star (CC.Step2 ge)
          (.State procedure Arm64CiliumCallerMOVMemoryWriterUnmaterialize.after
            (Arm64CiliumCallerMOVMemoryWriterUnmaterialize.continuation
              (Arm64CiliumCallerMOVMemoryWriterAddress.continuation
                (Arm64CiliumCallerMOVMemoryWriterPrefix.continuation k))) (allocation m).1 le before)
          CC.E0 (.State procedure Arm64CiliumCallerMOVMemoryWriterPrefix.rest k (allocation m).1
            (resultEnv (incomingEnv header le original)) tagsWritten.after) := by
  obtain ⟨payload,tagsWritten,writerRun⟩ := Arm64CiliumCallerMOVMemoryWriterTagLoop.from_payload
    header le original payloadWritable tagWritable index payloadValue tag read
    (Arm64CiliumCallerMOVMemoryWriterAddress.continuation
      (Arm64CiliumCallerMOVMemoryWriterPrefix.continuation k))
  have current : CC.Mem.load .Mint64 tagsWritten.after (scalars.block 0) 0 = some (.Vlong delta) :=
    (Arm64CiliumCallerMOVMemoryWriterTag.bound_frame tagsWritten (scalars.binding 0)
      (by decide +kernel) .Mint64 0).trans
      ((Arm64CiliumCallerMOVMemoryWriterPayload.bound_frame payload (scalars.binding 0)
        (by decide +kernel) .Mint64 0).trans spRead)
  have tailRun := execute scalars (incomingEnv header le original) tagsWritten.after current
    (loss_offset header le original offset) k
  refine ⟨payload,tagsWritten,?_⟩
  simpa only [incomingEnv,CC.Eapp,CC.E0,List.nil_append] using star_trans writerRun tailRun.sound

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterTail
