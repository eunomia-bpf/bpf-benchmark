import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfWriteSequence
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfValue
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigHalf
import CCLib.MemoryLemmas

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfPair
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)

structure Stores (before : CC.Mem) (wordCell tagCell : CC.Block) (value : BitVec 64) where
  middle : CC.Mem
  after : CC.Mem
  word : CC.Mem.store .Mint64 before wordCell 0 (.Vlong value) = some middle
  tag : CC.Mem.store .Mint8unsigned middle tagCell 0 (.Vint 0) = some after

theorem stores {before : CC.Mem} {wordCell tagCell : CC.Block} {value : BitVec 64}
    (wordRight : CC.Mem.validAccess before .Mint64 wordCell 0 .Writable = true)
    (tagRight : CC.Mem.validAccess before .Mint8unsigned tagCell 0 .Writable = true) :
    Nonempty (Stores before wordCell tagCell value) := by
  obtain ⟨middle,word⟩ : ∃ middle,CC.Mem.store .Mint64 before wordCell 0 (.Vlong value) = some middle := by
    simp only [CC.Mem.store,wordRight,ite_true]
    exact ⟨_,rfl⟩
  have writable : CC.Mem.validAccess middle .Mint8unsigned tagCell 0 .Writable = true :=
    (CC.Mem.validAccess_store_eq word .Mint8unsigned tagCell 0 .Writable).trans tagRight
  obtain ⟨after,tag⟩ : ∃ after,CC.Mem.store .Mint8unsigned middle tagCell 0 (.Vint 0) = some after := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  exact ⟨⟨middle,after,word,tag⟩⟩

theorem readback {before : CC.Mem} {wordCell tagCell : CC.Block} {value : BitVec 64}
    (effect : Stores before wordCell tagCell value) (separate : wordCell ≠ tagCell) :
    CC.Mem.load .Mint64 effect.after wordCell 0 = some (.Vlong value) ∧
    CC.Mem.load .Mint8unsigned effect.after tagCell 0 = some (.Vint 0) := by
  constructor
  · rw [CC.Mem.load_store_other effect.tag .Mint64 wordCell 0 (.inl separate)]
    exact CC.Mem.load_store_same effect.word
  · exact CC.Mem.load_store_same effect.tag

/-- The original post-read result-tag loop, real scalar call and post-writeback
run on the same store witnesses as the actual fetched native LDRH. The shared
physical bytes derive equality of source register13 and native W13. -/
theorem execute (world : CC.CGenv) (layout : Arm64CiliumCallerConfigHalfScalarStore.Layout world)
    (e : CC.Env) (le : CC.TempEnv) (before : CC.Mem) (k : CC.Cont)
    (entry sp words wordCell tags tagCell sourceTags sourceTag callee : CC.Block)
    (oldSP : CC.Val) (lo hi : CC.Byte)
    (loaded : le.get ___a64_load_value__2 = some (.Vlong (Arm64CiliumCallerConfigHalfCopyRead.widened lo hi)))
    (width : le.get ___a64_l_width__9 = some (.Vint 2))
    (clear : le.get ___a64_load_fault__2 = some (.Vint 0))
    (sourceBinding : e.get ___a64_tag_cells = some (sourceTags,CC.tarray (CC.tptr CC.tuchar) 31))
    (sourceSlot : CC.Mem.load .Mint64 before sourceTags 72 = some (.Vptr sourceTag 0))
    (sourceRead : CC.Mem.load .Mint8unsigned before sourceTag 0 = some (.Vint 2))
    (binding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (free : e.get _kprog_arm64_program_write = none)
    (symbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_write = some callee)
    (found : CC.Genv.findFunctPtr world.genv_genv callee = some (.Internal Arm64Program.f_kprog_arm64_program_write))
    (spPointer : CC.Mem.load .Mint64 before entry 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 before sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 before entry 0 = some (.Vptr words 0))
    (wordSlot : CC.Mem.load .Mint64 before words 104 = some (.Vptr wordCell 0))
    (tagRoot : CC.Mem.load .Mint64 before entry 8 = some (.Vptr tags 0))
    (tagSlot : CC.Mem.load .Mint64 before tags 104 = some (.Vptr tagCell 0))
    (entryWord : entry ≠ wordCell) (tagsWord : tags ≠ wordCell) (separate : wordCell ≠ tagCell)
    (wordRight : CC.Mem.validAccess before .Mint64 wordCell 0 .Writable = true)
    (tagRight : CC.Mem.validAccess before .Mint8unsigned tagCell 0 .Writable = true)
    (origin : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64)
    (pc : Reference.AArch64.pc s = origin+48#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (base : Reference.AArch64.gpr s 9+12#64 = address)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable address 2 = true)
    (noError : read_err s.machine = .None)
    (low : read_mem address s.machine = lo) (high : read_mem (address+1#64) s.machine = hi) :
    ∃ written : Stores before wordCell tagCell (Arm64CiliumCallerConfigHalfCopyRead.widened lo hi),
      ∃ count reached, InternalRun world count
        (.State procedure Arm64CiliumCallerConfigHalfReadHead.rest (.Kseq Arm64CiliumCallerConfigHalfWrite.tail k) e le before)
        (.State procedure .Sskip k e reached written.after) ∧
      CC.Mem.load .Mint64 written.after wordCell 0 =
        some (.Vlong (Reference.AArch64.gpr (Arm64CiliumCallerNativeConfigHalf.after s profile address) 13)) ∧
      CC.Mem.load .Mint8unsigned written.after tagCell 0 = some (.Vint 0) ∧
      Reference.AArch64.step s = ⟨Arm64CiliumCallerNativeConfigHalf.after s profile address,
        [Arm64CiliumCallerNativeConfigHalf.observation s profile address],none⟩ ∧
      Reference.AArch64.pc (Arm64CiliumCallerNativeConfigHalf.after s profile address) =
        Reference.AArch64.pc s+4#64 := by
  obtain ⟨written⟩ := stores (value := Arm64CiliumCallerConfigHalfCopyRead.widened lo hi) wordRight tagRight
  have currentRoot := (CC.Mem.load_store_other written.word .Mint64 entry 8 (.inl entryWord)).trans tagRoot
  have currentSlot := (CC.Mem.load_store_other written.word .Mint64 tags 104 (.inl tagsWord)).trans tagSlot
  have maskedWord : CC.Mem.store .Mint64 before wordCell 0
      (.Vlong (Arm64CiliumCallerConfigHalfCopyRead.widened lo hi &&& BitVec.ofInt 64 65535)) = some written.middle := by
    rw [Arm64CiliumCallerConfigHalfValue.masked]
    exact written.word
  obtain ⟨count,reached,source⟩ := Arm64CiliumCallerConfigHalfWriteSequence.execute world layout e le
    before written.middle written.after k entry sp words wordCell tags tagCell sourceTags sourceTag callee
    oldSP (Arm64CiliumCallerConfigHalfCopyRead.widened lo hi) loaded width clear sourceBinding sourceSlot sourceRead
    binding free symbol found spPointer spRead wordRoot wordSlot currentRoot currentSlot maskedWord written.tag
  have observed := readback written separate
  have frame := Arm64CiliumCallerNativeConfigHalf.frame s profile address profileRead readable
  have same : Reference.AArch64.gpr (Arm64CiliumCallerNativeConfigHalf.after s profile address) 13 =
      Arm64CiliumCallerConfigHalfCopyRead.widened lo hi :=
    frame.2.1.trans (Arm64CiliumCallerConfigHalfValue.native s address lo hi low high).symm
  refine ⟨written,count,reached,source,?_,observed.2,?_,frame.1⟩
  · rw [same]
    exact observed.1
  · exact Arm64CiliumCallerNativeConfigHalf.at_site origin s profile address pc code base profileRead readable noError

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfPair
