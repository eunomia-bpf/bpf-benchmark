import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPFirstStoreFrame

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPFirstStoreTemps
open Arm64CiliumCallerUnit
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerSPPreindex (delta)

noncomputable def key (i : Fin 3) : CC.Ident :=
  if i.val = 0 then ___a64_pm_slots else if i.val = 1 then ___a64_pm_hi else ___a64_l_width__1

private theorem source_frame (le : CC.TempEnv) (i : Fin 3) :
    (Arm64CiliumCallerMOVSTPWriterSuffix20.sourceEnv le).get (key i) = le.get (key i) := by
  unfold Arm64CiliumCallerMOVSTPWriterSuffix20.sourceEnv
  rw [Arm64CiliumCallerMOVSTPWriterSP20.temp_frame _ delta (key i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'499) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_mwr_bsrc__1) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_mwr_base__1) i),
    Arm64CiliumCallerMOVSTPWriterGuard20.temp_frame _ (key i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'543) i),
    Arm64CiliumCallerMOVSTPWriterPrefix20.temp_frame _ (key i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_mwr_off__1) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_l_reg__62) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'493) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_mwr_tag__1) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'14232) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'544) i)]

private theorem address_frame (le : CC.TempEnv) (value : BitVec 64) (i : Fin 3) :
    (Arm64CiliumCallerMOVSTPWriterSuffix20.addressEnv le value).get (key i) = le.get (key i) := by
  unfold Arm64CiliumCallerMOVSTPWriterSuffix20.addressEnv
  rw [Arm64CiliumCallerMOVSTPWriterAddress20.temp_frame _ (delta + (16#64)) value (key i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_loss_off__1) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_loss_width__1) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_loss_value__1) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_stw_index__2) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_stw_width__2) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_stw_tag_index__2) i)]
  exact source_frame le i

private theorem word_frame (le : CC.TempEnv) (value : BitVec 64) (i : Fin 3) :
    (Arm64CiliumCallerMOVSTPWriterSuffix20.wordEnv le value).get (key i) = le.get (key i) := by
  unfold Arm64CiliumCallerMOVSTPWriterSuffix20.wordEnv
  rw [Arm64CiliumCallerMOVSTPWriterMask20.temp_frame _ value (key i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'501) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_stw_value__2) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'502) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'503) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_stw_action__2) i)]
  exact address_frame le value i

private theorem scalar_frame (le : CC.TempEnv) (value : BitVec 64) (i : Fin 3) :
    (Arm64CiliumCallerMOVSTPWriterSuffix20.scalarEnv le value).get (key i) = le.get (key i) := by
  unfold Arm64CiliumCallerMOVSTPWriterSuffix20.scalarEnv
  rw [Arm64CiliumCallerMOVSTPWriterScalar20.temp_frame _ (key i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'508) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_stw_tag__2) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'505) i)]
  exact word_frame le value i

private theorem tag_frame {m : CC.Mem} (header : Storage m) (le : CC.TempEnv)
    (original : BitVec 64) (i : Fin 3) :
    (Arm64CiliumCallerMOVSTPWriterTag20.resultEnv header le original).get (key i) = le.get (key i) := by
  unfold Arm64CiliumCallerMOVSTPWriterTag20.resultEnv Arm64CiliumCallerMOVSTPWriterTag20.loadEnv
    Arm64CiliumCallerMOVSTPWriterTag20.pointerEnv
  repeat rw [CC.PTree.gso _ (key i) _ _ (by apply Ne.symm; revert i; decide +kernel)]

/-- Every original first writer stage preserves exactly the three caller
inputs needed by the original second-slot selection and offset computation. -/
theorem writer_frame {m : CC.Mem} (header : Storage m) (le : CC.TempEnv)
    (value original : BitVec 64) (i : Fin 3) :
    (Arm64CiliumCallerMOVSTPWriterSuffix20.resultEnv header le value original).get (key i) = le.get (key i) := by
  unfold Arm64CiliumCallerMOVSTPWriterSuffix20.resultEnv
  rw [Arm64CiliumCallerMOVSTPWriterTail20.temp_frame _ (key i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'14215) i)]
  unfold Arm64CiliumCallerMOVSTPWriterTail20.incomingEnv
  rw [tag_frame, Arm64CiliumCallerMOVSTPWriterTagIndex20.temp_frame _ (key i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___ti__10) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___ts__6) i)]
  exact scalar_frame le value i

noncomputable def readerEnv {m : CC.Mem} (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) (value : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerMOVSTPWriteTag20.resultEnv tagCells (0#8)
    (Arm64CiliumCallerMOVSTPScalar20.resultEnv
      (Arm64CiliumCallerMOVSTPTag20.resultEnv tagCells (0#8)
        (Arm64CiliumCallerMOVSTPWord20.resultEnv wordCells value le)) value)

/-- The actual GPR20 word/tag read, scalar materialization and source-tag
reread preserve the same selected caller temporaries. -/
theorem reader_frame {m : CC.Mem} (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) (value : BitVec 64) (i : Fin 3) :
    (readerEnv wordCells tagCells le value).get (key i) = le.get (key i) := by
  unfold readerEnv
  rw [Arm64CiliumCallerMOVSTPWriteTag20.temp_frame tagCells (0#8) _ (key i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_l_reg__61) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'14235) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'14236) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'492) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_mwg_tag) i),
    Arm64CiliumCallerMOVSTPScalar20.temp_frame _ value (key i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_mat_value__10) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_mat_tag__10) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_mwg_value) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_mat_pair__10) i),
    Arm64CiliumCallerMOVSTPTag20.temp_frame tagCells (0#8) _ (key i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_l_reg__60) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'14239) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'14240) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'489) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_read_tag__10) i),
    Arm64CiliumCallerMOVSTPWord20.temp_frame wordCells value _ (key i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_l_reg__59) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'14241) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'14242) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ _t'488) i) (by exact (by decide +kernel : ∀ j : Fin 3, key j ≠ ___a64_read_value__10) i)]

/-- The actual original numeric offset16 prefix also leaves these keys intact. -/
theorem numeric_frame (le : CC.TempEnv) (i : Fin 3) :
    (Arm64CiliumCallerMOVSTPMemOffsetNumeric.finalEnv le).get (key i) = le.get (key i) := by
  unfold Arm64CiliumCallerMOVSTPMemOffsetNumeric.finalEnv Arm64CiliumCallerMOVSTPMemOffsetNumeric.resultEnv
    Arm64CiliumCallerMOVSTPMemOffset.resultEnv
  repeat rw [CC.PTree.gso _ (key i) _ _ (by apply Ne.symm; revert i; decide +kernel)]

noncomputable def resultEnv {m : CC.Mem} (header : Storage m)
    (wordCells : Cells false m) (tagCells : Cells true m) (le : CC.TempEnv)
    (value original : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerMOVSTPWriterSuffix20.resultEnv header (readerEnv wordCells tagCells (Arm64CiliumCallerMOVSTPMemOffsetNumeric.finalEnv le) value) value original

theorem combined_frame {m : CC.Mem} (header : Storage m) (wordCells : Cells false m)
    (tagCells : Cells true m) (le : CC.TempEnv) (value original : BitVec 64) (i : Fin 3) :
    (resultEnv header wordCells tagCells le value original).get (key i) = le.get (key i) :=
  (writer_frame header _ value original i).trans
    ((reader_frame wordCells tagCells (Arm64CiliumCallerMOVSTPMemOffsetNumeric.finalEnv le) value i).trans
      (numeric_frame le i))

/-- Exact incoming slots2/hi8/width8 reach the real second offset prefix;
this proves frames only and does not assume a source execution. -/
theorem values {m : CC.Mem} (header : Storage m) (wordCells : Cells false m)
    (tagCells : Cells true m) (le : CC.TempEnv) (value original : BitVec 64)
    (slots : le.get ___a64_pm_slots = some (.Vint (2#32)))
    (hi : le.get ___a64_pm_hi = some (.Vint (8#32)))
    (width : le.get ___a64_l_width__1 = some (.Vint (8#32))) :
    (resultEnv header wordCells tagCells le value original).get ___a64_pm_slots = some (.Vint (2#32)) ∧
    (resultEnv header wordCells tagCells le value original).get ___a64_pm_hi = some (.Vint (8#32)) ∧
    (resultEnv header wordCells tagCells le value original).get ___a64_l_width__1 = some (.Vint (8#32)) :=
  ⟨(combined_frame header wordCells tagCells le value original 0).trans slots,
    (combined_frame header wordCells tagCells le value original 1).trans hi,
    (combined_frame header wordCells tagCells le value original 2).trans width⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPFirstStoreTemps
