import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextSequence
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfPair
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigNext
import KProgFormal.ClightRefinement.Arm64ProducerGprView

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextPair
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)

/-- The complete original numeric ADD34 body and the actual fetched native
ADD share X9's bits. Current permissions construct the real X11 word/tag
stores; those same stores read back the native result after the source run. -/
theorem execute (world : CC.CGenv)
    (readLayout : Arm64RegisterReads.GprLayout world)
    (writeLayout : Arm64CiliumCallerConfigHalfScalarStore.Layout world)
    (e : CC.Env) (le : CC.TempEnv) (before : CC.Mem) (k : CC.Cont)
    (entry frontier readCallee selectorCallee tagCallee writeCallee : CC.Block)
    (sourceTags sourceTag sp words wordCell tags tagCell : CC.Block)
    (oldSP : CC.Val) (x : BitVec 64)
    (widthInput : le.get ___a64_l_width__10 = some (.Vint 8))
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (readFree : e.get _kprog_arm64_program_read = none)
    (readSymbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_read = some readCallee)
    (readFunction : CC.Genv.findFunctPtr world.genv_genv readCallee = some (.Internal Arm64Program.f_kprog_arm64_program_read))
    (selectorFree : e.get _kprog_arm64_alu_source = none)
    (selectorSymbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_alu_source = some selectorCallee)
    (selectorFunction : CC.Genv.findFunctPtr world.genv_genv selectorCallee = some (.Internal Arm64Numeric.f_kprog_arm64_alu_source))
    (tagFree : e.get _kprog_arm64_program_tag = none)
    (tagSymbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_tag = some tagCallee)
    (tagFunction : CC.Genv.findFunctPtr world.genv_genv tagCallee = some (.Internal Arm64Program.f_kprog_arm64_program_tag))
    (writeFree : e.get _kprog_arm64_program_write = none)
    (writeSymbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_write = some writeCallee)
    (writeFunction : CC.Genv.findFunctPtr world.genv_genv writeCallee = some (.Internal Arm64Program.f_kprog_arm64_program_write))
    (observed : Arm64EntryMemory.gpr frontier before (.Vptr entry 0) 9 = some (.Vlong x,.Vint 0))
    (sourceRoot : CC.Mem.load .Mint64 before entry 8 = some (.Vptr sourceTags 0))
    (sourceSlot : CC.Mem.load .Mint64 before sourceTags 72 = some (.Vptr sourceTag 0))
    (sourceRead : CC.Mem.load .Mint8unsigned before sourceTag 0 = some (.Vint 0))
    (spPointer : CC.Mem.load .Mint64 before entry 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 before sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 before entry 0 = some (.Vptr words 0))
    (wordSlot : CC.Mem.load .Mint64 before words 88 = some (.Vptr wordCell 0))
    (tagRoot : CC.Mem.load .Mint64 before entry 8 = some (.Vptr tags 0))
    (tagSlot : CC.Mem.load .Mint64 before tags 88 = some (.Vptr tagCell 0))
    (entryWord : entry ≠ wordCell) (tagsWord : tags ≠ wordCell) (separate : wordCell ≠ tagCell)
    (wordRight : CC.Mem.validAccess before .Mint64 wordCell 0 .Writable = true)
    (tagRight : CC.Mem.validAccess before .Mint8unsigned tagCell 0 .Writable = true)
    (origin : BitVec 64) (native : Reference.AArch64.State)
    (nativeMatch : Reference.AArch64.gpr native 9 = x)
    (pc : Reference.AArch64.pc native = origin+52#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin native.machine)
    (noError : read_err native.machine = .None) :
    ∃ written : Arm64CiliumCallerConfigHalfPair.Stores before wordCell tagCell (x+34),
    ∃ count reached, InternalRun world count
      (.State procedure s_trusted_arm64_arm64_sim_xdp_1516 k e le before)
      (.State procedure .Sskip k e reached written.after) ∧
      CC.Mem.load .Mint64 written.after wordCell 0 =
        some (.Vlong (Reference.AArch64.gpr (Arm64CiliumCallerNativeConfigNext.after native) 11)) ∧
      CC.Mem.load .Mint8unsigned written.after tagCell 0 = some (.Vint 0) ∧
      Reference.AArch64.step native = ⟨Arm64CiliumCallerNativeConfigNext.after native,[],none⟩ ∧
      Reference.AArch64.pc (Arm64CiliumCallerNativeConfigNext.after native) = Reference.AArch64.pc native+4#64 := by
  obtain ⟨written⟩ := Arm64CiliumCallerConfigHalfPair.stores (value := x+34) wordRight tagRight
  have currentRoot := (CC.Mem.load_store_other written.word .Mint64 entry 8 (.inl entryWord)).trans tagRoot
  have currentSlot := (CC.Mem.load_store_other written.word .Mint64 tags 88 (.inl tagsWord)).trans tagSlot
  obtain ⟨count,reached,source⟩ := Arm64CiliumCallerConfigNextSequence.execute world readLayout writeLayout
    e le before written.middle written.after k entry frontier readCallee selectorCallee tagCallee writeCallee
    sourceTags sourceTag sp words wordCell tags tagCell oldSP x widthInput entryBinding
    readFree readSymbol readFunction selectorFree selectorSymbol selectorFunction tagFree tagSymbol tagFunction
    writeFree writeSymbol writeFunction observed sourceRoot sourceSlot sourceRead spPointer spRead wordRoot wordSlot
    currentRoot currentSlot written.word written.tag
  have readbacks := Arm64CiliumCallerConfigHalfPair.readback written separate
  refine ⟨written,count,reached,source,?_,readbacks.2,?_,Arm64CiliumCallerNativeConfigNext.pc native⟩
  · rw [Arm64CiliumCallerNativeConfigNext.result,nativeMatch]
    exact readbacks.1
  · exact Arm64CiliumCallerNativeConfigNext.at_site origin native pc code noError

/-- The same actual X11 stores preserve both table walks and expose the
native ADD result through the existing complete source GPR observer. -/
theorem source_result {before : CC.Mem} {entry words wordCell tags tagCell : CC.Block}
    {x : BitVec 64}
    (written : Arm64CiliumCallerConfigHalfPair.Stores before wordCell tagCell (x+34))
    (wordRoot : CC.Mem.load .Mint64 before entry 0 = some (.Vptr words 0))
    (wordSlot : CC.Mem.load .Mint64 before words 88 = some (.Vptr wordCell 0))
    (tagRoot : CC.Mem.load .Mint64 before entry 8 = some (.Vptr tags 0))
    (tagSlot : CC.Mem.load .Mint64 before tags 88 = some (.Vptr tagCell 0))
    (entryWord : entry ≠ wordCell) (wordsWord : words ≠ wordCell) (tagsWord : tags ≠ wordCell)
    (entryTag : entry ≠ tagCell) (wordsTag : words ≠ tagCell) (tagsTag : tags ≠ tagCell)
    (separate : wordCell ≠ tagCell) (native : Reference.AArch64.State)
    (nativeMatch : Reference.AArch64.gpr native 9 = x) :
    Arm64EntryMemory.gpr written.after.nextblock written.after (.Vptr entry 0) 11 =
      some (.Vlong (Reference.AArch64.gpr (Arm64CiliumCallerNativeConfigNext.after native) 11),.Vint 0) := by
  have frame (block : CC.Block) (notWord : block ≠ wordCell) (notTag : block ≠ tagCell)
      (chunk : CC.Chunk) (offset : Int) :
      CC.Mem.load chunk written.after block offset = CC.Mem.load chunk before block offset :=
    (CC.Mem.load_store_other written.tag chunk block offset (.inl notTag)).trans
      (CC.Mem.load_store_other written.word chunk block offset (.inl notWord))
  have readbacks := Arm64CiliumCallerConfigHalfPair.readback written separate
  rw [Arm64CiliumCallerNativeConfigNext.result,nativeMatch]
  apply Arm64ProducerGprView.gpr_readback written.after entry words tags wordCell tagCell
    (11 : Fin 31) (.Vlong (x+34)) (.Vint 0)
  · exact (frame entry entryWord entryTag .Mint64 0).trans wordRoot
  · exact (frame entry entryWord entryTag .Mint64 8).trans tagRoot
  · exact (frame words wordsWord wordsTag .Mint64 88).trans wordSlot
  · exact (frame tags tagsWord tagsTag .Mint64 88).trans tagSlot
  · exact readbacks.1
  · exact readbacks.2

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextPair
