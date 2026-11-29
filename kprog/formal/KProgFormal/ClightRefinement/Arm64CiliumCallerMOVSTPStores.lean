import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPSecondStore

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPStores
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerSPPreindex (delta)

noncomputable def resultEnv {m : CC.Mem} (header : Storage m)
    (wordCells : Cells false m) (tagCells : Cells true m) (le : CC.TempEnv)
    (value20 value19 original : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerMOVSTPSecondStore.resultEnv header wordCells tagCells
    (Arm64CiliumCallerMOVSTPFirstStoreTemps.resultEnv header wordCells tagCells le value20 original)
    value19 (Arm64CiliumCallerMOVSTPWriterTag20.updated original)

/-- The complete original store branch from the alignment boundary uses the
two actual word stores and two actual tag RMWs in order. Reads, selected rights
and caller temporaries for slot19 follow from these same first-slot stores. -/
theorem execute {m before : CC.Mem} (header : Storage m)
    (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) (value20 value19 original : BitVec 64)
    (storeMode : le.get ___a64_pm_load = some (.Vint (0#32)))
    (slots : le.get ___a64_pm_slots = some (.Vint (2#32)))
    (hi : le.get ___a64_pm_hi = some (.Vint (8#32)))
    (width : le.get ___a64_l_width__1 = some (.Vint (8#32)))
    (wordSlot20 : CC.Mem.load .Mint64 before words.block 160 = some (.Vptr (wordCells.block 20) 0))
    (word20 : CC.Mem.load .Mint64 before (wordCells.block 20) 0 = some (.Vlong value20))
    (tagSlot20 : CC.Mem.load .Mint64 before tags.block 160 = some (.Vptr (tagCells.block 20) 0))
    (tag20 : CC.Mem.load .Mint8unsigned before (tagCells.block 20) 0 = some (.Vint (0#32)))
    (wordSlot19 : CC.Mem.load .Mint64 before words.block 152 = some (.Vptr (wordCells.block 19) 0))
    (word19 : CC.Mem.load .Mint64 before (wordCells.block 19) 0 = some (.Vlong value19))
    (tagSlot19 : CC.Mem.load .Mint64 before tags.block 152 = some (.Vptr (tagCells.block 19) 0))
    (tag19 : CC.Mem.load .Mint8unsigned before (tagCells.block 19) 0 = some (.Vint (0#32)))
    (abi : CC.Mem.load .Mint8unsigned before (header.block 6) 0 = some (.Vint (1#32)))
    (sp : CC.Mem.load .Mint64 before (scalars.block 0) 0 = some (.Vlong delta))
    (write16 : CC.Mem.validAccess before .Mint64 (header.block 0) 16 .Writable = true)
    (write24 : CC.Mem.validAccess before .Mint64 (header.block 0) 24 .Writable = true)
    (writeTag : CC.Mem.validAccess before .Mint64 (header.block 2) 0 .Writable = true)
    (currentTag : CC.Mem.load .Mint64 before (header.block 2) 0 = some (.Vlong original))
    (k : CC.Cont) :
    ∃ firstWord : Arm64CiliumCallerMOVSTPWriterWord20.Store (before := before) header value20,
      ∃ firstTag : Arm64CiliumCallerMOVSTPWriterTag20.Store (before := firstWord.after) header original,
        ∃ secondWord : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := firstTag.after) header value19,
          ∃ secondTag : Arm64CiliumCallerMOVSTPWriterTag19.Store (before := secondWord.after) header
              (Arm64CiliumCallerMOVSTPWriterTag20.updated original),
            CC.Star (CC.Step2 ge)
              (.State procedure Arm64CiliumCallerMOVSTPAlignment.after k (allocation m).1 le before)
              CC.E0 (.State procedure .Sskip k (allocation m).1
                (resultEnv header wordCells tagCells le value20 value19 original) secondTag.after) := by
  obtain ⟨firstWord,firstTag,firstRun⟩ := Arm64CiliumCallerMOVSTPFirstStore.execute header scalars
    words tags wordCells tagCells le value20 original storeMode width wordSlot20 word20 tagSlot20 tag20
    abi sp write16 writeTag currentTag k
  have reads := Arm64CiliumCallerMOVSTPFirstStoreFrame.reader19_inputs firstWord firstTag
    words tags wordCells tagCells value19 (0#8) wordSlot19 tagSlot19 word19 tag19
  have memory := Arm64CiliumCallerMOVSTPFirstStoreFrame.sp_abi_inputs firstWord firstTag scalars delta sp abi
  have rights := Arm64CiliumCallerMOVSTPFirstStoreFrame.second_rights firstWord firstTag write24 writeTag
  have temps := Arm64CiliumCallerMOVSTPFirstStoreTemps.values header wordCells tagCells le value20 original
    slots hi width
  obtain ⟨secondWord,secondTag,secondRun⟩ := Arm64CiliumCallerMOVSTPSecondStore.execute header scalars
    words tags wordCells tagCells
    (Arm64CiliumCallerMOVSTPFirstStoreTemps.resultEnv header wordCells tagCells le value20 original)
    value19 (Arm64CiliumCallerMOVSTPWriterTag20.updated original) temps.1 temps.2.1 temps.2.2
    reads.1 reads.2.2.1 reads.2.1 reads.2.2.2 memory.2 memory.1 rights.1 rights.2 firstTag.read k
  refine ⟨firstWord,firstTag,secondWord,secondTag,?_⟩
  simpa only [resultEnv,CC.Eapp,CC.E0,List.nil_append] using star_trans firstRun secondRun

/-- Both final word values and preservation of the preceding STR spill are
read from the same four stores used by the execution theorem. -/
theorem reads {m before : CC.Mem} {header : Storage m} {value20 value19 original : BitVec 64}
    (firstWord : Arm64CiliumCallerMOVSTPWriterWord20.Store (before := before) header value20)
    (firstTag : Arm64CiliumCallerMOVSTPWriterTag20.Store (before := firstWord.after) header original)
    (secondWord : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := firstTag.after) header value19)
    (secondTag : Arm64CiliumCallerMOVSTPWriterTag19.Store (before := secondWord.after) header
      (Arm64CiliumCallerMOVSTPWriterTag20.updated original)) :
    CC.Mem.load .Mint64 secondTag.after (header.block 0) 16 = some (.Vlong value20) ∧
    CC.Mem.load .Mint64 secondTag.after (header.block 0) 24 = some (.Vlong value19) ∧
    CC.Mem.load .Mint64 secondTag.after (header.block 0) 0 = CC.Mem.load .Mint64 before (header.block 0) 0 := by
  have first := Arm64CiliumCallerMOVSTPWriterTag20.word_values firstWord firstTag
  have second := Arm64CiliumCallerMOVSTPWriterTag19.word_values secondWord secondTag
  exact ⟨(Arm64CiliumCallerMOVSTPWriterTag19.word16_value secondWord secondTag).trans first.1,
    second.1,second.2.trans first.2⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPStores
