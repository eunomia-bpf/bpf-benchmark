import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterTag

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterTagLoop
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderTailValues (Storage)

noncomputable def statement : CC.Stmt := Arm64CiliumCallerMOVMemoryWriterUnmaterialize.tags
noncomputable def index : CC.Stmt := .Sset ___ti
  (.Ebinop .Oshr (.Ecast (.Etempvar ___a64_stw_tag_index CC.tulong) CC.tulong)
    (.Econst_int (CC.Integers.Int.repr 3) CC.tint) CC.tulong)
noncomputable def shift : CC.Stmt := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVMemoryWriterTag.shifted)) none
    let shifted ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless shifted.isAppOfArity ``CC.Stmt.Ssequence 2 do
      throwError "actual caller tag shift changed"
    Lean.Elab.Tactic.closeMainGoal `actual_tag_shift shifted.getAppArgs[0]!
noncomputable def body : CC.Stmt :=
  .Ssequence index (.Ssequence shift Arm64CiliumCallerMOVMemoryWriterTag.statement)

theorem source : statement = .Sloop body .Sbreak := rfl
theorem shift_source : shift = .Sset ___ts
    (.Ecast (.Ebinop .Omul
      (.Ebinop .Oand (.Etempvar ___ti CC.tulong)
        (.Econst_int (CC.Integers.Int.repr 7) CC.tuint) CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 8) CC.tuint) CC.tulong) CC.tuint) := rfl

noncomputable def indexEnv (le : CC.TempEnv) : CC.TempEnv := le.set ___ti (.Vlong (0#64))
noncomputable def inputEnv (le : CC.TempEnv) : CC.TempEnv := (indexEnv le).set ___ts (.Vint (0#32))

theorem values (le : CC.TempEnv) :
    (inputEnv le).get ___ti = some (.Vlong (0#64)) ∧
    (inputEnv le).get ___ts = some (.Vint (0#32)) := by
  simp +decide only [inputEnv,indexEnv,CC.PTree.gss,CC.PTree.gso]

theorem tag_frame (le : CC.TempEnv) :
    (inputEnv le).get ___a64_stw_tag = le.get ___a64_stw_tag := by
  simp +decide only [inputEnv,indexEnv,CC.PTree.gso]

private theorem index_step {m : CC.Mem} (le : CC.TempEnv) (before : CC.Mem)
    (read : le.get ___a64_stw_tag_index = some (.Vlong (0#64))) (k : CC.Cont) :
    CC.doStep ge (.State procedure index k (allocation m).1 le before) =
      some (CC.E0,.State procedure .Sskip k (allocation m).1 (indexEnv le) before) := by
  simp only [index,CC.doStep,CC.doEvalExpr,read] <;> rfl

private theorem shift_step {m : CC.Mem} (le : CC.TempEnv) (before : CC.Mem) (k : CC.Cont) :
    CC.doStep ge (.State procedure shift k (allocation m).1 (indexEnv le) before) =
      some (CC.E0,.State procedure .Sskip k (allocation m).1 (inputEnv le) before) := by
  have read : (indexEnv le).get ___ti = some (.Vlong (0#64)) := CC.PTree.gss _ _ _
  simp only [shift_source,CC.doStep,CC.doEvalExpr,read] <;> rfl

/-- The original tag-loop header derives ti0 and ts0 from the actual writer
index, without introducing new temporary-value premises. -/
theorem prepare {m : CC.Mem} (le : CC.TempEnv) (before : CC.Mem)
    (read : le.get ___a64_stw_tag_index = some (.Vlong (0#64))) (k : CC.Cont) :
    InternalRun ge 7 (.State procedure statement k (allocation m).1 le before)
      (.State procedure Arm64CiliumCallerMOVMemoryWriterTag.statement
        (.Kloop1 body .Sbreak k) (allocation m).1 (inputEnv le) before) := by
  rw [source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  change InternalRun ge 6 (.State procedure body (.Kloop1 body .Sbreak k) (allocation m).1 le before) _
  rw [body]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (index_step le before read _)) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ (shift_step le before _)) ?_
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

/-- The exact original loop header, both real volatile builtins and loop exit.
The numeric tag word remains an explicit current memory resource. -/
theorem advance {m before : CC.Mem} (header : Storage m) (le : CC.TempEnv)
    (original : BitVec 64)
    (writable : CC.Mem.validAccess before .Mint64 (header.block 2) 0 .Writable = true)
    (index : le.get ___a64_stw_tag_index = some (.Vlong (0#64)))
    (tag : le.get ___a64_stw_tag = some (.Vint (10#32)))
    (read : CC.Mem.load .Mint64 before (header.block 2) 0 = some (.Vlong original)) (k : CC.Cont) :
    ∃ result : Arm64CiliumCallerMemoryWriterTag.Store (before := before) header original,
      CC.Star (CC.Step2 ge) (.State procedure statement k (allocation m).1 le before)
        CC.E0 (.State procedure .Sskip k (allocation m).1
          (Arm64CiliumCallerMOVMemoryWriterTag.resultEnv header (inputEnv le) original) result.after) := by
  have tagValue := (tag_frame le).trans tag
  obtain ⟨result,written⟩ := Arm64CiliumCallerMOVMemoryWriterTag.advance header (inputEnv le) original
    writable (values le).1 (values le).2 tagValue read (.Kloop1 body .Sbreak k)
  have exited : CC.Star (CC.Step2 ge)
      (.State procedure .Sskip (.Kloop1 body .Sbreak k) (allocation m).1
        (Arm64CiliumCallerMOVMemoryWriterTag.resultEnv header (inputEnv le) original) result.after)
      CC.E0 (.State procedure .Sskip k (allocation m).1
        (Arm64CiliumCallerMOVMemoryWriterTag.resultEnv header (inputEnv le) original) result.after) := by
    refine .step _ _ _ _ _ _ (CC.Step.skip_or_continue_loop1 _ _ _ _ _ _ _ _ (Or.inl rfl)) ?_ rfl
    exact .step _ _ _ _ _ _ (CC.Step.break_loop2 _ _ _ _ _ _ _) (.refl _) rfl
  refine ⟨result,?_⟩
  simpa only [CC.Eapp,CC.E0,List.nil_append] using
    star_trans (prepare le before index k).sound (star_trans written exited)
/-- The actual final tag store preserves the concrete data word and payload. -/
theorem data_values {m before : CC.Mem} {header : Storage m} {base original : BitVec 64}
    (word : Arm64CiliumCallerMemoryWriterWord.Store (before := before) header base)
    (payload : Arm64CiliumCallerMemoryWriterPayload.Store (before := word.after) header)
    (tag : Arm64CiliumCallerMemoryWriterTag.Store (before := payload.after) header original) :
    CC.Mem.load .Mint64 tag.after (header.block 0) 0 = some (.Vlong base) ∧
    CC.Mem.load .Mint64 tag.after (header.block 1) 0 = some (.Vlong (0#64)) := by
  constructor
  · exact (Arm64CiliumCallerMOVMemoryWriterTag.bound_frame tag (header.binding 0)
      (by decide +kernel) .Mint64 0).trans (Arm64CiliumCallerMOVMemoryWriterPayload.word_value word payload)
  · exact (Arm64CiliumCallerMOVMemoryWriterTag.bound_frame tag (header.binding 1)
      (by decide +kernel) .Mint64 0).trans payload.read


/-- Compose the actual payload builtin/loop and complete original tag loop.
Only the two selected reached write rights and actual tag-word read are needed. -/
theorem from_payload {m before : CC.Mem} (header : Storage m) (le : CC.TempEnv)
    (original : BitVec 64)
    (payloadWritable : CC.Mem.validAccess before .Mint64 (header.block 1) 0 .Writable = true)
    (tagWritable : CC.Mem.validAccess before .Mint64 (header.block 2) 0 .Writable = true)
    (index : le.get ___a64_stw_tag_index = some (.Vlong (0#64)))
    (payloadValue : le.get ___a64_stw_payload = some (.Vlong (0#64)))
    (tag : le.get ___a64_stw_tag = some (.Vint (10#32)))
    (read : CC.Mem.load .Mint64 before (header.block 2) 0 = some (.Vlong original)) (k : CC.Cont) :
    ∃ payload : Arm64CiliumCallerMemoryWriterPayload.Store (before := before) header,
      ∃ tagsWritten : Arm64CiliumCallerMemoryWriterTag.Store (before := payload.after) header original,
        CC.Star (CC.Step2 ge)
          (.State procedure Arm64CiliumCallerMOVMemoryWriterUnmaterialize.after
            (Arm64CiliumCallerMOVMemoryWriterUnmaterialize.continuation k) (allocation m).1 le before)
          CC.E0 (.State procedure .Sskip k (allocation m).1
            (Arm64CiliumCallerMOVMemoryWriterTag.resultEnv header (inputEnv le) original) tagsWritten.after) := by
  obtain ⟨payload,prefixRun⟩ := Arm64CiliumCallerMOVMemoryWriterPayload.advance header payloadWritable
    le index payloadValue k
  have permitted : CC.Mem.validAccess payload.after .Mint64 (header.block 2) 0 .Writable = true := by
    rw [CC.Mem.validAccess_congr (m1 := payload.after) (m2 := before)
      (fun _ => by simp only [CC.Mem.perm,payload.access])]
    exact tagWritable
  have current : CC.Mem.load .Mint64 payload.after (header.block 2) 0 = some (.Vlong original) :=
    (Arm64CiliumCallerMOVMemoryWriterPayload.bound_frame payload (header.binding 2)
      (by decide +kernel) .Mint64 0).trans read
  obtain ⟨tagsWritten,written⟩ := advance header le original permitted index tag current k
  refine ⟨payload,tagsWritten,?_⟩
  simpa only [CC.Eapp,CC.E0,List.nil_append] using star_trans prefixRun written

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterTagLoop
