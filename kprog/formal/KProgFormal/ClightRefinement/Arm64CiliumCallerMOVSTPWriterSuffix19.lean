import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterTail19

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterSuffix19
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerSPPreindex (delta)

noncomputable def sourceEnv (le : CC.TempEnv) : CC.TempEnv :=
  Arm64CiliumCallerMOVSTPWriterSP19.resultEnv (Arm64CiliumCallerMOVSTPWriterGuard19.resultEnv (Arm64CiliumCallerMOVSTPWriterPrefix19.resultEnv le)) delta
noncomputable def addressEnv (le : CC.TempEnv) (value : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerMOVSTPWriterAddress19.resultEnv (sourceEnv le) (delta + (24#64)) value
noncomputable def wordEnv (le : CC.TempEnv) (value : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerMOVSTPWriterMask19.resultEnv (addressEnv le value) value
noncomputable def scalarEnv (le : CC.TempEnv) (value : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerMOVSTPWriterScalar19.resultEnv (wordEnv le value)
noncomputable def resultEnv {m : CC.Mem} (header : Storage m) (le : CC.TempEnv)
    (value original : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerMOVSTPWriterTail19.resultEnv (Arm64CiliumCallerMOVSTPWriterTail19.incomingEnv header (scalarEnv le value) original)

/-- Derive every original address input from the real prefix/ABI/SP setup. -/
theorem source_values (le : CC.TempEnv) (value : BitVec 64)
    (width : le.get ___a64_l_width__1 = some (.Vint (8#32)))
    (stored : le.get ___a64_mwg_value__1 = some (.Vlong value))
    (tag : le.get ___a64_mwg_tag__1 = some (.Vint (0#32))) :
    (sourceEnv le).get ___a64_mwr_base__2 = some (.Vlong delta) ∧
    (sourceEnv le).get ___a64_mwr_off__2 = some (.Vlong (24#64)) ∧
    (sourceEnv le).get ___a64_l_width__1 = some (.Vint (8#32)) ∧
    (sourceEnv le).get ___a64_mwg_value__1 = some (.Vlong value) ∧
    (sourceEnv le).get ___a64_mwg_tag__1 = some (.Vint (0#32)) := by
  refine ⟨?_,?_,?_,?_,?_⟩
  · unfold sourceEnv
    exact (Arm64CiliumCallerMOVSTPWriterSP19.values _ delta).2.2
  · unfold sourceEnv
    rw [Arm64CiliumCallerMOVSTPWriterSP19.temp_frame _ delta ___a64_mwr_off__2 (by decide +kernel) (by decide +kernel) (by decide +kernel),
      Arm64CiliumCallerMOVSTPWriterGuard19.temp_frame _ ___a64_mwr_off__2 (by decide +kernel) (by decide +kernel) (by decide +kernel)]
    exact (Arm64CiliumCallerMOVSTPWriterPrefix19.values le).1
  · unfold sourceEnv
    rw [Arm64CiliumCallerMOVSTPWriterSP19.temp_frame _ delta ___a64_l_width__1 (by decide +kernel) (by decide +kernel) (by decide +kernel),
      Arm64CiliumCallerMOVSTPWriterGuard19.temp_frame _ ___a64_l_width__1 (by decide +kernel) (by decide +kernel) (by decide +kernel),
      Arm64CiliumCallerMOVSTPWriterPrefix19.temp_frame _ ___a64_l_width__1 (by decide +kernel) (by decide +kernel) (by decide +kernel)
        (by decide +kernel)]
    exact width
  · unfold sourceEnv
    rw [Arm64CiliumCallerMOVSTPWriterSP19.temp_frame _ delta ___a64_mwg_value__1 (by decide +kernel) (by decide +kernel) (by decide +kernel),
      Arm64CiliumCallerMOVSTPWriterGuard19.temp_frame _ ___a64_mwg_value__1 (by decide +kernel) (by decide +kernel) (by decide +kernel),
      Arm64CiliumCallerMOVSTPWriterPrefix19.temp_frame _ ___a64_mwg_value__1 (by decide +kernel) (by decide +kernel) (by decide +kernel)
        (by decide +kernel)]
    exact stored
  · unfold sourceEnv
    rw [Arm64CiliumCallerMOVSTPWriterSP19.temp_frame _ delta ___a64_mwg_tag__1 (by decide +kernel) (by decide +kernel) (by decide +kernel),
      Arm64CiliumCallerMOVSTPWriterGuard19.temp_frame _ ___a64_mwg_tag__1 (by decide +kernel) (by decide +kernel) (by decide +kernel),
      Arm64CiliumCallerMOVSTPWriterPrefix19.temp_frame _ ___a64_mwg_tag__1 (by decide +kernel) (by decide +kernel) (by decide +kernel)
        (by decide +kernel)]
    exact tag

/-- Original address and mask outputs supply the exact index/loss/tag inputs. -/
theorem word_values (le : CC.TempEnv) (value : BitVec 64)
    (width : le.get ___a64_l_width__1 = some (.Vint (8#32)))
    (stored : le.get ___a64_mwg_value__1 = some (.Vlong value))
    (tag : le.get ___a64_mwg_tag__1 = some (.Vint (0#32))) :
    (wordEnv le value).get ___a64_stw_tag_index__4 = some (.Vlong (24#64)) ∧
    (wordEnv le value).get ___a64_loss_off__2 = some (.Vlong (delta + (24#64))) ∧
    (wordEnv le value).get ___a64_mwg_tag__1 = some (.Vint (0#32)) := by
  refine ⟨?_,?_,?_⟩
  · unfold wordEnv
    rw [Arm64CiliumCallerMOVSTPWriterMask19.temp_frame _ value ___a64_stw_tag_index__4 (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel) (by decide +kernel)]
    exact Arm64CiliumCallerMOVSTPWriterAddress19.tag_index24 (sourceEnv le) value
  · unfold wordEnv
    rw [Arm64CiliumCallerMOVSTPWriterMask19.temp_frame _ value ___a64_loss_off__2 (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel) (by decide +kernel)]
    exact (Arm64CiliumCallerMOVSTPWriterAddress19.values (sourceEnv le) (delta + (24#64)) value).1
  · unfold wordEnv addressEnv
    rw [Arm64CiliumCallerMOVSTPWriterMask19.temp_frame _ value ___a64_mwg_tag__1 (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel) (by decide +kernel),
      Arm64CiliumCallerMOVSTPWriterAddress19.temp_frame _ (delta + (24#64)) value ___a64_mwg_tag__1 (by decide +kernel)
        (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)]
    exact (source_values le value width stored tag).2.2.2.2

theorem scalar_values (le : CC.TempEnv) (value : BitVec 64)
    (width : le.get ___a64_l_width__1 = some (.Vint (8#32)))
    (stored : le.get ___a64_mwg_value__1 = some (.Vlong value))
    (tag : le.get ___a64_mwg_tag__1 = some (.Vint (0#32))) :
    (scalarEnv le value).get ___a64_stw_tag_index__4 = some (.Vlong (24#64)) ∧
    (scalarEnv le value).get ___a64_loss_off__2 = some (.Vlong (delta + (24#64))) ∧
    (scalarEnv le value).get ___a64_stw_tag__4 = some (.Vint (0#32)) := by
  have inputs := word_values le value width stored tag
  refine ⟨?_,?_,?_⟩
  · exact (Arm64CiliumCallerMOVSTPWriterScalar19.temp_frame _ ___a64_stw_tag_index__4 (by decide +kernel) (by decide +kernel) (by decide +kernel)).trans inputs.1
  · exact (Arm64CiliumCallerMOVSTPWriterScalar19.temp_frame _ ___a64_loss_off__2 (by decide +kernel) (by decide +kernel) (by decide +kernel)).trans inputs.2.1
  · unfold scalarEnv Arm64CiliumCallerMOVSTPWriterScalar19.resultEnv
    rw [CC.PTree.gso _t'579 ___a64_stw_tag__4 _ _ (by decide +kernel)]
    exact CC.PTree.gss _ _ _

/-- Prefix/ABI/SP44, address/mask/store55 and scalar normalization17 compose on
one exact wordStore. Reached ABI/SP/scalar inputs remain explicit. -/
theorem prefix_run {m before : CC.Mem} (header : Storage m)
    (scalars : Arm64CiliumCallerEntryScalars.Locals m) (le : CC.TempEnv) (value : BitVec 64)
    (abi : CC.Mem.load .Mint8unsigned before (header.block 6) 0 = some (.Vint (1#32)))
    (sp : CC.Mem.load .Mint64 before (scalars.block 0) 0 = some (.Vlong delta))
    (writable : CC.Mem.validAccess before .Mint64 (header.block 0) 24 .Writable = true)
    (offset : le.get ___a64_mwg_off__1 = some (.Vlong (24#64)))
    (width : le.get ___a64_l_width__1 = some (.Vint (8#32)))
    (stored : le.get ___a64_mwg_value__1 = some (.Vlong value))
    (tag : le.get ___a64_mwg_tag__1 = some (.Vint (0#32))) (k : CC.Cont) :
    ∃ word : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := before) header value,
      InternalRun ge 116 (.State procedure Arm64CiliumCallerMOVSTPWriterPrefix19.stage k (allocation m).1 le before)
        (.State procedure Arm64CiliumCallerMOVSTPWriterTagIndex19.stage (Arm64CiliumCallerMOVSTPWriterAddress19.continuation (Arm64CiliumCallerMOVSTPWriterPrefix19.continuation k))
          (allocation m).1 (scalarEnv le value) word.after) := by
  have sourceRun := Arm64CiliumCallerMOVSTPWriterSP19.from_prefix (allocation m).1 le before (header.block 6) (scalars.block 0) delta
    (header.binding 6) abi (scalars.binding 0) sp offset k
  have inputs := source_values le value width stored tag
  obtain ⟨word,written⟩ := Arm64CiliumCallerMOVSTPWriterMask19.from_address header value writable (sourceEnv le)
    inputs.1 inputs.2.1 inputs.2.2.1 inputs.2.2.2.1 (Arm64CiliumCallerMOVSTPWriterPrefix19.continuation k)
  have selected := (word_values le value width stored tag).2.2
  have skipRun := Arm64CiliumCallerMOVSTPWriterScalar19.execute (allocation m).1 (wordEnv le value) word.after selected
    (Arm64CiliumCallerMOVSTPWriterAddress19.continuation (Arm64CiliumCallerMOVSTPWriterPrefix19.continuation k))
  exact ⟨word,sourceRun.trans (written.trans skipRun)⟩

/-- The full original second STP writer uses exactly the derived word24 store
and tagword store. Selected permissions are transferred by their actual access
frame; no payload store, callback purity, source-run or final-state premise. -/
theorem execute {m before : CC.Mem} (header : Storage m)
    (scalars : Arm64CiliumCallerEntryScalars.Locals m) (le : CC.TempEnv) (value original : BitVec 64)
    (abi : CC.Mem.load .Mint8unsigned before (header.block 6) 0 = some (.Vint (1#32)))
    (sp : CC.Mem.load .Mint64 before (scalars.block 0) 0 = some (.Vlong delta))
    (wordWritable : CC.Mem.validAccess before .Mint64 (header.block 0) 24 .Writable = true)
    (tagWritable : CC.Mem.validAccess before .Mint64 (header.block 2) 0 .Writable = true)
    (tagRead : CC.Mem.load .Mint64 before (header.block 2) 0 = some (.Vlong original))
    (offset : le.get ___a64_mwg_off__1 = some (.Vlong (24#64)))
    (width : le.get ___a64_l_width__1 = some (.Vint (8#32)))
    (stored : le.get ___a64_mwg_value__1 = some (.Vlong value))
    (tag : le.get ___a64_mwg_tag__1 = some (.Vint (0#32))) (k : CC.Cont) :
    ∃ word : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := before) header value,
      ∃ tags : Arm64CiliumCallerMOVSTPWriterTag19.Store (before := word.after) header original,
        CC.Star (CC.Step2 ge) (.State procedure Arm64CiliumCallerMOVSTPWriterPrefix19.stage k (allocation m).1 le before)
          CC.E0 (.State procedure .Sskip k (allocation m).1 (resultEnv header le value original) tags.after) := by
  obtain ⟨word,wordRun⟩ := prefix_run header scalars le value abi sp wordWritable offset width stored tag k
  have valid : CC.Mem.validAccess word.after .Mint64 (header.block 2) 0 .Writable =
      CC.Mem.validAccess before .Mint64 (header.block 2) 0 .Writable :=
    CC.Mem.validAccess_congr (fun _ => by simp only [CC.Mem.perm,word.access])
  have currentSP := (Arm64CiliumCallerMOVSTPWriterWord19.bound_frame word (scalars.binding 0) (by decide +kernel) .Mint64 0).trans sp
  have inputs := scalar_values le value width stored tag
  obtain ⟨tags,tailRun⟩ := Arm64CiliumCallerMOVSTPWriterTail19.advance header scalars (scalarEnv le value) original (valid.trans tagWritable)
    inputs.1 inputs.2.2 inputs.2.1 (Arm64CiliumCallerMOVSTPWriterTag19.current_read word tagRead) currentSP k
  refine ⟨word,tags,?_⟩
  simpa only [resultEnv,CC.Eapp,CC.E0,List.nil_append] using star_trans wordRun.sound tailRun

/-- The SAME word24 and tag3 stores expose word24 while preserving BOTH the
first STP word16 and the original STR spill at word0. -/
theorem reads {m before : CC.Mem} {header : Storage m} {value original : BitVec 64}
    (word : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := before) header value)
    (tags : Arm64CiliumCallerMOVSTPWriterTag19.Store (before := word.after) header original) :
    CC.Mem.load .Mint64 tags.after (header.block 0) 24 = some (.Vlong value) ∧
    CC.Mem.load .Mint64 tags.after (header.block 0) 16 = CC.Mem.load .Mint64 before (header.block 0) 16 ∧
    CC.Mem.load .Mint64 tags.after (header.block 0) 0 = CC.Mem.load .Mint64 before (header.block 0) 0 :=
  ⟨(Arm64CiliumCallerMOVSTPWriterTag19.word_values word tags).1,
    Arm64CiliumCallerMOVSTPWriterTag19.word16_value word tags,
    (Arm64CiliumCallerMOVSTPWriterTag19.word_values word tags).2⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterSuffix19
