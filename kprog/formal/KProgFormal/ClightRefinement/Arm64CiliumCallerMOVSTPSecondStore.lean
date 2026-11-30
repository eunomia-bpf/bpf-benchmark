import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPFirstStore

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPSecondStore
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerSPPreindex (delta)

noncomputable def readerEnv {m : CC.Mem} (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) (value : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerMOVSTPWriteTag19.resultEnv tagCells (0#8)
    (Arm64CiliumCallerMOVSTPScalar19.resultEnv
      (Arm64CiliumCallerMOVSTPTag19.resultEnv tagCells (0#8)
        (Arm64CiliumCallerMOVSTPWord19.resultEnv wordCells value le)) value)

/-- The four original reader/materialization stages retain the offset
derived by the actual preceding numeric computation. -/
theorem reader_offset {m : CC.Mem} (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) (value : BitVec 64) :
    (readerEnv wordCells tagCells le value).get ___a64_mwg_off__1 =
      le.get ___a64_mwg_off__1 := by
  unfold readerEnv
  rw [Arm64CiliumCallerMOVSTPWriteTag19.temp_frame tagCells (0#8) _ ___a64_mwg_off__1
      (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
    Arm64CiliumCallerMOVSTPScalar19.temp_frame _ value ___a64_mwg_off__1
      (by decide +kernel) (by decide +kernel) (by decide +kernel),
    Arm64CiliumCallerMOVSTPTag19.temp_frame tagCells (0#8) _ ___a64_mwg_off__1
      (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
    Arm64CiliumCallerMOVSTPWord19.temp_frame wordCells value _ ___a64_mwg_off__1
      (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)]

/-- Actual materialization writes the arbitrary read value, and the actual
subsequent tag reread produces the scalar tag used by the writer. -/
theorem reader_values {m : CC.Mem} (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) (value : BitVec 64) :
    (readerEnv wordCells tagCells le value).get ___a64_mwg_value__1 =
      some (.Vlong value) ∧
    (readerEnv wordCells tagCells le value).get ___a64_mwg_tag__1 =
      some (.Vint (0#32)) :=
  Arm64CiliumCallerMOVSTPWriteTag19.values tagCells (0#8) _ value
    (Arm64CiliumCallerMOVSTPScalar19.values _ value).1

/-- The actual offset24 computation retains the reached width8 input. -/
theorem numeric_width (le : CC.TempEnv) :
    (Arm64CiliumCallerMOVSTPSecondOffsetNumeric.finalEnv le).get ___a64_l_width__1 =
      le.get ___a64_l_width__1 := by
  unfold Arm64CiliumCallerMOVSTPSecondOffsetNumeric.finalEnv Arm64CiliumCallerMOVSTPSecondOffsetNumeric.resultEnv
    Arm64CiliumCallerMOVSTPSecondOffset.resultEnv
  rw [CC.PTree.gso ___a64_mwg_off__1 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso ___a64_mwg_off__1 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso ___a64_mbo_result__9 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso ___kprog_a64_mbo_result__9 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso ___kprog_a64_mbo_base__9 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso _t'540 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso ___kprog_a64_mbo_has_index__9 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso _t'539 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso ___kprog_a64_mbo_prepost__9 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso _t'538 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso _t'537 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso ___kprog_a64_mbo_index__9 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso ___kprog_a64_mbo_imm__9 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso ___a64_mbo_index__9 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso ___a64_mbo_imm__9 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso ___a64_mbo_isrc__9 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso _t'528 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso ___a64_mbo_has_index__9 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso _t'527 ___a64_l_width__1 _ _ (by decide +kernel)]

theorem reader_width {m : CC.Mem} (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) (value : BitVec 64) :
    (readerEnv wordCells tagCells le value).get ___a64_l_width__1 = le.get ___a64_l_width__1 := by
  unfold readerEnv
  rw [Arm64CiliumCallerMOVSTPWriteTag19.temp_frame tagCells (0#8) _ ___a64_l_width__1 (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
    Arm64CiliumCallerMOVSTPScalar19.temp_frame _ value ___a64_l_width__1 (by decide +kernel) (by decide +kernel) (by decide +kernel),
    Arm64CiliumCallerMOVSTPTag19.temp_frame tagCells (0#8) _ ___a64_l_width__1 (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
    Arm64CiliumCallerMOVSTPWord19.temp_frame wordCells value _ ___a64_l_width__1 (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)]

noncomputable def resultEnv {m : CC.Mem} (header : Storage m)
    (wordCells : Cells false m) (tagCells : Cells true m) (le : CC.TempEnv)
    (value original : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerMOVSTPPostindex.resultEnv
    (Arm64CiliumCallerMOVSTPWriterSuffix19.resultEnv header
      (readerEnv wordCells tagCells (Arm64CiliumCallerMOVSTPSecondOffsetNumeric.finalEnv le) value) value original)

/-- The original first-loop exits, second offset computation, GPR19 reads,
materialization, tag reread, complete second writer and postindex loop.
Every reached read and selected right refers to the same current heap. -/
theorem execute {m before : CC.Mem} (header : Storage m)
    (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) (value original : BitVec 64)
    (slots : le.get ___a64_pm_slots = some (.Vint (2#32)))
    (hi : le.get ___a64_pm_hi = some (.Vint (8#32)))
    (width : le.get ___a64_l_width__1 = some (.Vint (8#32)))
    (wordSlot : CC.Mem.load .Mint64 before words.block 152 = some (.Vptr (wordCells.block 19) 0))
    (wordRead : CC.Mem.load .Mint64 before (wordCells.block 19) 0 = some (.Vlong value))
    (tagSlot : CC.Mem.load .Mint64 before tags.block 152 = some (.Vptr (tagCells.block 19) 0))
    (tagRead : CC.Mem.load .Mint8unsigned before (tagCells.block 19) 0 = some (.Vint (0#32)))
    (abi : CC.Mem.load .Mint8unsigned before (header.block 6) 0 = some (.Vint (1#32)))
    (sp : CC.Mem.load .Mint64 before (scalars.block 0) 0 = some (.Vlong delta))
    (wordWritable : CC.Mem.validAccess before .Mint64 (header.block 0) 24 .Writable = true)
    (tagWritable : CC.Mem.validAccess before .Mint64 (header.block 2) 0 .Writable = true)
    (currentTag : CC.Mem.load .Mint64 before (header.block 2) 0 = some (.Vlong original))
    (k : CC.Cont) :
    ∃ word : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := before) header value,
      ∃ tagStore : Arm64CiliumCallerMOVSTPWriterTag19.Store (before := word.after) header original,
        CC.Star (CC.Step2 ge)
          (.State procedure .Sskip (Arm64CiliumCallerMOVSTPMemOffset.continuation k) (allocation m).1 le before)
          CC.E0 (.State procedure .Sskip k (allocation m).1
            (resultEnv header wordCells tagCells le value original) tagStore.after) := by
  let numericLe := Arm64CiliumCallerMOVSTPSecondOffsetNumeric.finalEnv le
  let materialLe := Arm64CiliumCallerMOVSTPScalar19.resultEnv
    (Arm64CiliumCallerMOVSTPTag19.resultEnv tagCells (0#8)
      (Arm64CiliumCallerMOVSTPWord19.resultEnv wordCells value numericLe)) value
  let writerLe := readerEnv wordCells tagCells numericLe value
  have numeric := Arm64CiliumCallerMOVSTPSecondOffsetNumeric.from_first
    (allocation m).1 le before slots hi k
  have reads := Arm64CiliumCallerMOVSTPScalar19.from_readers words tags wordCells tagCells value
    wordSlot wordRead tagSlot tagRead numericLe (Arm64CiliumCallerMOVSTPSecondOffset.continuation k)
  have reread := Arm64CiliumCallerMOVSTPWriteTag19.advance (tag := 0#8) tags tagCells
    tagSlot tagRead materialLe (Arm64CiliumCallerMOVSTPSecondOffset.continuation k)
  have offset : writerLe.get ___a64_mwg_off__1 = some (.Vlong (24#64)) :=
    (reader_offset wordCells tagCells numericLe value).trans
      (Arm64CiliumCallerMOVSTPSecondOffsetNumeric.values le).2.2.2.2
  have writerWidth : writerLe.get ___a64_l_width__1 = some (.Vint (8#32)) :=
    (reader_width wordCells tagCells numericLe value).trans ((numeric_width le).trans width)
  have writerValues := reader_values wordCells tagCells numericLe value
  obtain ⟨word,tagStore,written⟩ := Arm64CiliumCallerMOVSTPWriterSuffix19.execute header scalars
    writerLe value original abi sp wordWritable tagWritable currentTag offset writerWidth
    writerValues.1 writerValues.2 (Arm64CiliumCallerMOVSTPSecondOffset.continuation k)
  have postindex := Arm64CiliumCallerMOVSTPPostindex.from_store (allocation m).1
    (Arm64CiliumCallerMOVSTPWriterSuffix19.resultEnv header writerLe value original) tagStore.after k
  refine ⟨word,tagStore,?_⟩
  simpa only [resultEnv,writerLe,numericLe,CC.Eapp,CC.E0,List.nil_append] using
    star_trans numeric.sound (star_trans reads.sound
      (star_trans reread.sound (star_trans written postindex.sound)))

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPSecondStore
