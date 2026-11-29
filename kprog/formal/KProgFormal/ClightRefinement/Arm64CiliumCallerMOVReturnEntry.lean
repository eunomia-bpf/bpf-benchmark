import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVR30Word
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVR30Tag
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVReturnCache

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVReturnEntry
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerDefaults (Locals)

/-- Only original source DATA is identified; no older-world execution is transported. -/
theorem stage_links :
    Arm64CiliumCallerMOVR30Tag.stage = Arm64CiliumCallerMOVR30Word.afterWord ∧
    Arm64CiliumCallerMOVReturnProvider.stage = Arm64CiliumCallerMOVR30Tag.after := ⟨rfl,rfl⟩

noncomputable def groupCont (k : CC.Cont) : CC.Cont :=
  .Kloop1 (.Ssequence Arm64CiliumCallerMOVR30Word.reader Arm64CiliumCallerMOVR30Word.afterWord)
    .Sbreak (.Kseq Arm64CiliumCallerMOVR30Word.rest k)

noncomputable def reachedEnv {m : CC.Mem} (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) : CC.TempEnv :=
  Arm64CiliumCallerMOVR30Tag.resultEnv tagCells (Arm64CiliumCallerMOVR30Word.resultEnv wordCells le)

theorem values {m : CC.Mem} (wordCells : Cells false m) (tagCells : Cells true m) (le : CC.TempEnv) :
    (reachedEnv wordCells tagCells le).get ___a64_read_value__1 = some (.Vlong (0#64)) ∧
    (reachedEnv wordCells tagCells le).get ___a64_read_tag__1 = some (.Vint (10#32)) := by
  apply Arm64CiliumCallerMOVR30Tag.values
  unfold Arm64CiliumCallerMOVR30Word.resultEnv
  exact CC.PTree.gss _ _ _

/-- SAMEheap original word25/tag23/materialization19/call1 reaches the actual current callback. -/
theorem prepared {m memory : CC.Mem} (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m) (locals : Locals m)
    (wordSlot : CC.Mem.load .Mint64 memory words.block 240 = some (.Vptr (wordCells.block ⟨30,by decide⟩) 0))
    (wordRead : CC.Mem.load .Mint64 memory (wordCells.block ⟨30,by decide⟩) 0 = some (.Vlong (0#64)))
    (tagSlot : CC.Mem.load .Mint64 memory tags.block 240 = some (.Vptr (tagCells.block ⟨30,by decide⟩) 0))
    (tagRead : CC.Mem.load .Mint8unsigned memory (tagCells.block ⟨30,by decide⟩) 0 = some (.Vint (10#32)))
    (validZero : CC.Mem.load .Mint8unsigned memory (locals.block 5) 0 = some (.Vint (0#32)))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 68 (.State procedure Arm64CiliumCallerMOVR30Word.stage k (allocation m).1 le memory)
      (.Callstate Arm64OriginCache.inputFunction [.Vint (3#32)]
        (.Kcall (some _t'157) procedure (allocation m).1
          (Arm64CiliumCallerMOVReturnProvider.resultEnv (reachedEnv wordCells tagCells le))
          (Arm64CiliumCallerMOVReturnProvider.continuation (groupCont k))) memory) := by
  have wordRun := Arm64CiliumCallerMOVR30Word.advance words wordCells wordSlot wordRead le k
  have tagRun := Arm64CiliumCallerMOVR30Tag.advance tags tagCells tagSlot tagRead
    (Arm64CiliumCallerMOVR30Word.resultEnv wordCells le) (groupCont k)
  rw [stage_links.1] at tagRun
  have providerRun := Arm64CiliumCallerMOVReturnProvider.prepared locals validZero
    (reachedEnv wordCells tagCells le) (values wordCells tagCells le).1 (values wordCells tagCells le).2 (groupCont k)
  rw [stage_links.2] at providerRun
  exact wordRun.trans (tagRun.trans providerRun)

noncomputable def resultEnv {m : CC.Mem} (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) (base : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerMOVReturnCache.resultEnv
    (Arm64CiliumCallerMOVReturnCache.cacheEnv
      (Arm64CiliumCallerMOVReturnProvider.resultEnv (reachedEnv wordCells tagCells le)) base) base

/-- Actual external trace/outcome and selected supplied-heap rights feed the same cache and suffix. -/
theorem outcomes {m memory supplied : CC.Mem} (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m) (locals : Locals m)
    (wordSlot : CC.Mem.load .Mint64 memory words.block 240 = some (.Vptr (wordCells.block ⟨30,by decide⟩) 0))
    (wordRead : CC.Mem.load .Mint64 memory (wordCells.block ⟨30,by decide⟩) 0 = some (.Vlong (0#64)))
    (tagSlot : CC.Mem.load .Mint64 memory tags.block 240 = some (.Vptr (tagCells.block ⟨30,by decide⟩) 0))
    (tagRead : CC.Mem.load .Mint8unsigned memory (tagCells.block ⟨30,by decide⟩) 0 = some (.Vint (10#32)))
    (validZero : CC.Mem.load .Mint8unsigned memory (locals.block 5) 0 = some (.Vint (0#32)))
    (base : BitVec 64) (trace : CC.Trace)
    (provider : CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv
      [.Vint (3#32)] memory trace (.Vlong base) supplied)
    (baseWritable : CC.Mem.validAccess supplied .Mint64 (locals.block 3) 0 .Writable = true)
    (validWritable : CC.Mem.validAccess supplied .Mint8unsigned (locals.block 5) 0 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ cache : Arm64CiliumCallerReturnMemory.Store (supplied := supplied) locals base,
      CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerMOVR30Word.stage k (allocation m).1 le memory)
        trace (.State procedure .Sskip (groupCont k) (allocation m).1
          (resultEnv wordCells tagCells le base) cache.after) ∧
      (resultEnv wordCells tagCells le base).get ___a64_store_value = some (.Vlong base) := by
  obtain ⟨cache,suffix,value⟩ := Arm64CiliumCallerMOVReturnCache.provider_returns locals base trace provider
    baseWritable validWritable (reachedEnv wordCells tagCells le) (groupCont k)
  refine ⟨cache,?_,value⟩
  simpa only [resultEnv,CC.E0,CC.Eapp,List.nil_append] using
    star_trans (prepared words tags wordCells tagCells locals wordSlot wordRead tagSlot tagRead validZero le k).sound suffix

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVReturnEntry
