import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextPair

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextLabel
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)

/-- The real goto resolves label34 in the complete caller, executes its actual
width-eight helper and complete numeric ADD body, then resumes the original
landing continuation with the same native X11 readback and fetched step. -/
theorem execute (world : CC.CGenv)
    (readLayout : Arm64RegisterReads.GprLayout world)
    (writeLayout : Arm64CiliumCallerConfigHalfScalarStore.Layout world)
    (e : CC.Env) (le : CC.TempEnv) (before : CC.Mem) (k : CC.Cont)
    (entry frontier readCallee selectorCallee tagCallee writeCallee : CC.Block)
    (sourceTags sourceTag sp words wordCell tags tagCell : CC.Block)
    (oldSP : CC.Val) (x : BitVec 64)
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
    (noError : read_err native.machine = .None)
    (widthCallee : CC.Block)
    (widthFree : e.get _arm64_width_effective = none)
    (widthSymbol : CC.Genv.findSymbol world.genv_genv _arm64_width_effective = some widthCallee)
    (widthFunction : CC.Genv.findFunctPtr world.genv_genv widthCallee = some (.Internal f_arm64_width_effective)) :
    ∃ written : Arm64CiliumCallerConfigHalfPair.Stores before wordCell tagCell (x+34),
    ∃ count reached, InternalRun world count
      (.State procedure (.Sgoto _arm64_l_34) k e le before)
      (.State procedure .Sskip (Arm64CiliumCallerConfigHalfNext.landing (CC.callCont k)) e reached written.after) ∧
      CC.Mem.load .Mint64 written.after wordCell 0 =
        some (.Vlong (Reference.AArch64.gpr (Arm64CiliumCallerNativeConfigNext.after native) 11)) ∧
      CC.Mem.load .Mint8unsigned written.after tagCell 0 = some (.Vint 0) ∧
      Reference.AArch64.step native = ⟨Arm64CiliumCallerNativeConfigNext.after native,[],none⟩ ∧
      Reference.AArch64.pc (Arm64CiliumCallerNativeConfigNext.after native) = Reference.AArch64.pc native+4#64 := by
  let landedK := Arm64CiliumCallerConfigHalfNext.landing (CC.callCont k)
  let loopK := CC.Cont.Kloop1 Arm64CiliumCallerConfigNextWidth.body .Sbreak landedK
  let bodyK := CC.Cont.Kloop1 s_trusted_arm64_arm64_sim_xdp_1516 .Sbreak loopK
  let prepared := Arm64CiliumCallerConfigNextWidth.resultEnv le
  have actualWidth : prepared.get ___a64_l_width__10 = some (.Vint 8) := CC.PTree.gss _ _ _
  obtain ⟨written,count,reached,source,word,tag,step,pcAfter⟩ := Arm64CiliumCallerConfigNextPair.execute
    world readLayout writeLayout e prepared before bodyK
    entry frontier readCallee selectorCallee tagCallee writeCallee sourceTags sourceTag sp words wordCell tags tagCell
    oldSP x actualWidth entryBinding readFree readSymbol readFunction selectorFree selectorSymbol selectorFunction
    tagFree tagSymbol tagFunction writeFree writeSymbol writeFunction observed sourceRoot sourceSlot sourceRead
    spPointer spRead wordRoot wordSlot tagRoot tagSlot entryWord tagsWord separate wordRight tagRight
    origin native nativeMatch pc code noError
  have go := Arm64CiliumCallerConfigHalfNext.goto world e le before k
  have entered := Arm64CiliumCallerConfigNextWidth.enter world e le before landedK
  have widthRun := Arm64CiliumCallerConfigNextWidth.execute world e le before landedK widthCallee
    widthFree widthSymbol widthFunction
  have tailSource : Arm64CiliumCallerConfigNextWidth.tail = .Sloop s_trusted_arm64_arm64_sim_xdp_1516 .Sbreak := rfl
  have bodyEntry : InternalRun world 1
      (.State procedure Arm64CiliumCallerConfigNextWidth.tail loopK e prepared before)
      (.State procedure s_trusted_arm64_arm64_sim_xdp_1516 bodyK e prepared before) := by
    rw [tailSource]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have finish : InternalRun world 4 (.State procedure .Sskip bodyK e reached written.after)
      (.State procedure .Sskip landedK e reached written.after) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl)
        (.step trivial (CC.doStep_sound _ _ _ _ rfl)
          (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))))
  exact ⟨written,_,reached,go.trans (entered.trans (widthRun.trans (bodyEntry.trans (source.trans finish)))),
    word,tag,step,pcAfter⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextLabel
