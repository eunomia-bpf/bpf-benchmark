import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPFirstStoreTemps

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPFirstStore
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerSPPreindex (delta)

/-- The four original reader/materialization stages retain the offset
derived by the actual preceding numeric computation. -/
theorem reader_offset {m : CC.Mem} (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) (value : BitVec 64) :
    (Arm64CiliumCallerMOVSTPFirstStoreTemps.readerEnv wordCells tagCells le value).get ___a64_mwg_off =
      le.get ___a64_mwg_off := by
  unfold Arm64CiliumCallerMOVSTPFirstStoreTemps.readerEnv
  rw [Arm64CiliumCallerMOVSTPWriteTag20.temp_frame tagCells (0#8) _ ___a64_mwg_off
      (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
    Arm64CiliumCallerMOVSTPScalar20.temp_frame _ value ___a64_mwg_off
      (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
    Arm64CiliumCallerMOVSTPTag20.temp_frame tagCells (0#8) _ ___a64_mwg_off
      (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
    Arm64CiliumCallerMOVSTPWord20.temp_frame wordCells value _ ___a64_mwg_off
      (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)]

/-- Actual materialization writes the arbitrary read value, and the actual
subsequent tag reread produces the scalar tag used by the writer. -/
theorem reader_values {m : CC.Mem} (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) (value : BitVec 64) :
    (Arm64CiliumCallerMOVSTPFirstStoreTemps.readerEnv wordCells tagCells le value).get ___a64_mwg_value =
      some (.Vlong value) ∧
    (Arm64CiliumCallerMOVSTPFirstStoreTemps.readerEnv wordCells tagCells le value).get ___a64_mwg_tag =
      some (.Vint (0#32)) :=
  Arm64CiliumCallerMOVSTPWriteTag20.values tagCells (0#8) _ value
    (Arm64CiliumCallerMOVSTPScalar20.values _ value).1

/-- Compose the original numeric prefix, both reads, materialization, source
tag reread and complete writer. The exact two derived stores supply the heap
at the original first-loop continuation; no execution is assumed. -/
theorem execute {m before : CC.Mem} (header : Storage m)
    (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) (value original : BitVec 64)
    (storeMode : le.get ___a64_pm_load = some (.Vint (0#32)))
    (width : le.get ___a64_l_width__1 = some (.Vint (8#32)))
    (wordSlot : CC.Mem.load .Mint64 before words.block 160 = some (.Vptr (wordCells.block 20) 0))
    (wordRead : CC.Mem.load .Mint64 before (wordCells.block 20) 0 = some (.Vlong value))
    (tagSlot : CC.Mem.load .Mint64 before tags.block 160 = some (.Vptr (tagCells.block 20) 0))
    (tagRead : CC.Mem.load .Mint8unsigned before (tagCells.block 20) 0 = some (.Vint (0#32)))
    (abi : CC.Mem.load .Mint8unsigned before (header.block 6) 0 = some (.Vint (1#32)))
    (sp : CC.Mem.load .Mint64 before (scalars.block 0) 0 = some (.Vlong delta))
    (wordWritable : CC.Mem.validAccess before .Mint64 (header.block 0) 16 .Writable = true)
    (tagWritable : CC.Mem.validAccess before .Mint64 (header.block 2) 0 .Writable = true)
    (currentTag : CC.Mem.load .Mint64 before (header.block 2) 0 = some (.Vlong original))
    (k : CC.Cont) :
    ∃ word : Arm64CiliumCallerMOVSTPWriterWord20.Store (before := before) header value,
      ∃ tagStore : Arm64CiliumCallerMOVSTPWriterTag20.Store (before := word.after) header original,
        CC.Star (CC.Step2 ge)
          (.State procedure Arm64CiliumCallerMOVSTPAlignment.after k (allocation m).1 le before)
          CC.E0 (.State procedure .Sskip (Arm64CiliumCallerMOVSTPMemOffset.continuation k)
            (allocation m).1
            (Arm64CiliumCallerMOVSTPFirstStoreTemps.resultEnv header wordCells tagCells le value original)
            tagStore.after) := by
  let numericLe := Arm64CiliumCallerMOVSTPMemOffsetNumeric.finalEnv le
  let materialLe := Arm64CiliumCallerMOVSTPScalar20.resultEnv
    (Arm64CiliumCallerMOVSTPTag20.resultEnv tagCells (0#8)
      (Arm64CiliumCallerMOVSTPWord20.resultEnv wordCells value numericLe)) value
  let writerLe := Arm64CiliumCallerMOVSTPFirstStoreTemps.readerEnv wordCells tagCells numericLe value
  have numeric := Arm64CiliumCallerMOVSTPMemOffsetNumeric.from_alignment
    (allocation m).1 le before k storeMode
  have reads := Arm64CiliumCallerMOVSTPScalar20.from_readers words tags wordCells tagCells value
    wordSlot wordRead tagSlot tagRead numericLe (Arm64CiliumCallerMOVSTPMemOffset.continuation k)
  have reread := Arm64CiliumCallerMOVSTPWriteTag20.advance (tag := 0#8) tags tagCells
    tagSlot tagRead materialLe (Arm64CiliumCallerMOVSTPMemOffset.continuation k)
  have offset : writerLe.get ___a64_mwg_off = some (.Vlong (16#64)) :=
    (reader_offset wordCells tagCells numericLe value).trans
      (Arm64CiliumCallerMOVSTPMemOffsetNumeric.values le).2.2.2.2
  have writerWidth : writerLe.get ___a64_l_width__1 = some (.Vint (8#32)) :=
    (Arm64CiliumCallerMOVSTPFirstStoreTemps.reader_frame wordCells tagCells numericLe value 2).trans
      ((Arm64CiliumCallerMOVSTPFirstStoreTemps.numeric_frame le 2).trans width)
  have writerValues := reader_values wordCells tagCells numericLe value
  obtain ⟨word,tagStore,written⟩ := Arm64CiliumCallerMOVSTPWriterSuffix20.execute header scalars
    writerLe value original abi sp wordWritable tagWritable currentTag offset writerWidth
    writerValues.1 writerValues.2 (Arm64CiliumCallerMOVSTPMemOffset.continuation k)
  refine ⟨word,tagStore,?_⟩
  simpa only [Arm64CiliumCallerMOVSTPFirstStoreTemps.resultEnv,writerLe,numericLe,
    CC.Eapp,CC.E0,List.nil_append] using
      star_trans numeric.sound (star_trans reads.sound (star_trans reread.sound written))

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPFirstStore
