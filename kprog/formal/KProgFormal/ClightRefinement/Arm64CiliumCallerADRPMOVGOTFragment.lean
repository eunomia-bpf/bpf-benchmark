import KProgFormal.ClightRefinement.Arm64CiliumCallerFragmentResources

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerADRPMOVGOTFragment
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources declaration)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerFragmentResources (blocks)
open Arm64CiliumCallerNativeSTRBytes (view)

abbrev state1 (s : Reference.AArch64.State) (hi : BitVec 19) (lo : BitVec 2) :=
  Arm64CiliumCallerNativeConfigADRP.after s hi lo
abbrev state2 (s : Reference.AArch64.State) (hi : BitVec 19) (lo : BitVec 2) :=
  Arm64CiliumCallerNativeContextMOV.after (state1 s hi lo)
abbrev state3 (s : Reference.AArch64.State) (hi : BitVec 19) (lo : BitVec 2) (profile : MemoryProfile) (slot : BitVec 64) :=
  Arm64CiliumCallerNativeConfigGOT.after (state2 s hi lo) profile slot
noncomputable def resultEnv (le : CC.TempEnv) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) : CC.TempEnv :=
  Arm64CiliumCallerGOTSource.resultEnv
    (Arm64CiliumCallerMOVReaders.temps (Arm64CiliumCallerMOVADRPSource.resultEnv le) ctx ofs)

/-- Compose the actual three instructions on their SAME reached heaps.
All intermediate reader, permission and register resources are derived. -/
theorem execute {m before : CC.Mem} {args : List CC.Val} {initial heap : CC.Mem} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial (allocation m).1 temps heap)
    (entry : Header m) (sources : Sources m) (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m) (vectors : Arm64CiliumCallerVectorSource.Storage m)
    (storage : Arm64CiliumCallerHeaderTailValues.Storage m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0))
    (pointers : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors before 32)
    (oldSP : CC.Val) (spRead : CC.Mem.load .Mint64 before (sources.block 5) 0 = some oldSP)
    (ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (word0 : CC.Mem.load .Mint64 before (wordCells.block 0) 0 = some (.Vptr ctx ofs))
    (tag0 : CC.Mem.load .Mint8unsigned before (tagCells.block 0) 0 = some (.Vint (1#32)))
    (word8Right : CC.Mem.validAccess before .Mint64 (wordCells.block 8) 0 .Writable = true)
    (tag8Right : CC.Mem.validAccess before .Mint8unsigned (tagCells.block 8) 0 .Writable = true)
    (word19Right : CC.Mem.validAccess before .Mint64 (wordCells.block 19) 0 .Writable = true)
    (tag19Right : CC.Mem.validAccess before .Mint8unsigned (tagCells.block 19) 0 .Writable = true)
    {labels addresses origins} (s : Reference.AArch64.State) (profile : MemoryProfile)
    (rep : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val) before.nextblock before (.Vptr entry.block 0) s)
    (prior : Arm64CiliumCallerNativeMemory.Region before (view s.machine profile) (storage.block 0) 0 (Reference.AArch64.sp s) 32)
    (origin configAddress gotPage slot : BitVec 64) (hi : BitVec 19) (lo : BitVec 2) (imm : BitVec 12)
    (adrp got : Reference.AArch64.Instruction)
    (adrpShape : adrp.decoded = .DPI (.PC_rel_addressing (Arm64CiliumCallerNativeConfigADRP.fields hi lo)))
    (gotShape : got.decoded = .LDST (.Reg_unsigned_imm (Arm64CiliumCallerNativeConfigGOT.fields imm)))
    (pc : Reference.AArch64.pc s = origin+8#64)
    (adrpFetch : fetch_inst (origin+8#64) s.machine = some adrp.encoding)
    (gotFetch : fetch_inst (origin+16#64) s.machine = some got.encoding)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (symbol : addresses Arm64CiliumCallerMOVADRPSource.symbolBlock = some configAddress)
    (relocation : Arm64CiliumCallerNativeConfigADRP.result (origin+8#64) hi lo = gotPage)
    (geometry : gotPage+Arm64CiliumCallerNativeConfigGOT.offset imm = slot)
    (slotValue : read_mem_bytes 8 slot s.machine = configAddress)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable slot 8 = true)
    (noError : read_err s.machine = .None) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ first : Arm64CiliumCallerMOVADRPWrite.Stores before wordCells tagCells,
      ∃ middle : CC.Mem, ∃ effect : Arm64CiliumCallerMOVWrite.Effect initial first.after middle (allocation m).1
          (wordCells.block 19) (tagCells.block 19) ctx ofs,
        ∃ last : Arm64CiliumCallerGOTWrite.Stores middle wordCells tagCells,
          InternalRun ge 357 (.State procedure Arm64CiliumCallerMOVSTPPrefix.rest k (allocation m).1 le before)
            (.State procedure Arm64CiliumCallerGOTSource.rest k (allocation m).1 (resultEnv le ctx ofs) last.after) ∧
          Reference.AArch64.step s = ⟨state1 s hi lo,[],none⟩ ∧
          Reference.AArch64.step (state1 s hi lo) = ⟨state2 s hi lo,[],none⟩ ∧
          Reference.AArch64.step (state2 s hi lo) = ⟨state3 s hi lo profile slot,
            [Arm64CiliumCallerNativeConfigGOT.observation (state2 s hi lo) profile slot],none⟩ ∧
          Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val) last.after.nextblock last.after
            (.Vptr entry.block 0) (state3 s hi lo profile slot) ∧
          Arm64CiliumCallerNativeMemory.Region last.after (view (state3 s hi lo profile slot).machine profile)
            (storage.block 0) 0 (Reference.AArch64.sp (state3 s hi lo profile slot)) 32 := by
  have spPointer : CC.Mem.load .Mint64 before entry.block 40 = some (.Vptr (sources.block 5) 0) := headerReads 5 (by decide)
  obtain ⟨first,adrpRun,adrpStep,pending1⟩ := Arm64CiliumCallerMOVADRPPair.execute entry sources words tags
    wordCells tagCells headerReads wordSlots tagSlots vectors pointers s rep (sources.block 5) oldSP spPointer spRead
    word8Right tag8Right origin configAddress gotPage hi lo pc symbol relocation adrp adrpShape adrpFetch noError le k
  have header1 := Arm64CiliumCallerMOVADRPFrames.header first entry sources headerReads
  have words1 := Arm64CiliumCallerMOVADRPFrames.table_slots first false words wordCells wordSlots
  have tags1 := Arm64CiliumCallerMOVADRPFrames.table_slots first true tags tagCells tagSlots
  have vectors1 := Arm64CiliumCallerMOVADRPFrames.pointers first entry vectors pointers
  have sp1 := (Arm64CiliumCallerMOVADRPFrames.bound_frame first (sources.binding 5) (by decide +kernel) .Mint64 0).trans spRead
  have word01 := (Arm64CiliumCallerMOVADRPFrames.bound_frame first (wordCells.binding 0) (by decide +kernel) .Mint64 0).trans word0
  have tag01 := (Arm64CiliumCallerMOVADRPFrames.bound_frame first (tagCells.binding 0) (by decide +kernel) .Mint8unsigned 0).trans tag0
  obtain ⟨resources1,tableBinding1,extra1,cells1,reads1⟩ := Arm64CiliumCallerFragmentResources.views
    entry sources words tags wordCells tagCells vectors header1 words1 tags1 vectors1 oldSP sp1 ctx ofs word01 tag01
  have wr19 := (Arm64CiliumCallerFragmentResources.adrp_right first .Mint64 (wordCells.block 19) 0 .Writable).trans word19Right
  have tr19 := (Arm64CiliumCallerFragmentResources.adrp_right first .Mint8unsigned (tagCells.block 19) 0 .Writable).trans tag19Right
  rcases Arm64CiliumCallerNativeConfigADRP.frame s hi lo with
    ⟨_,_,_,fields1,mem1,profile1,_,program1,_,_,_⟩
  have pc1 := (Arm64CiliumCallerNativeConfigADRP.target origin gotPage s hi lo pc relocation).2
  have noError1 : read_err (state1 s hi lo).machine = .None :=
    (fields1 .ERR (by decide +kernel) (by decide +kernel)).trans noError
  have code1 : Arm64CiliumCallerNativeCode.UnaffectedCode origin (state1 s hi lo).machine := by
    intro i unaffected;simpa only [fetch_inst,program1] using code i unaffected
  obtain ⟨middle,effect,movRun,movStep,pending2⟩ := Arm64CiliumCallerMOVSelectedWrite.caller entered
    resources1 tableBinding1 extra1 (blocks wordCells tagCells) cells1 reads1 (state1 s hi lo) configAddress gotPage
    pending1 wr19 tr19 origin pc1 code1 noError1 (Arm64CiliumCallerMOVADRPSource.resultEnv le) k
  have headerKept := effect.other _ _ _ entry.binding (by decide +kernel) (by decide +kernel)
  have wordTableKept := effect.other _ _ _ words.binding (by decide +kernel) (by decide +kernel)
  have tagTableKept := effect.other _ _ _ tags.binding (by decide +kernel) (by decide +kernel)
  have header2 : Arm64CiliumCallerHeaderSequence.Initialized entry sources middle 12 :=
    fun i bound => (headerKept .Mint64 _).trans (header1 i bound)
  have words2 : ∀ i : Fin 31,CC.Mem.load .Mint64 middle words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0) :=
    fun i => (wordTableKept .Mint64 _).trans (words1 i)
  have tags2 : ∀ i : Fin 31,CC.Mem.load .Mint64 middle tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0) :=
    fun i => (tagTableKept .Mint64 _).trans (tags1 i)
  have vectors2 : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors middle 32 :=
    fun high i bound => (headerKept .Mint64 _).trans (vectors1 high i bound)
  have sp2 := (effect.other _ _ _ (sources.binding 5) (by decide +kernel) (by decide +kernel) .Mint64 0).trans sp1
  have spPointer2 : CC.Mem.load .Mint64 middle entry.block 40 = some (.Vptr (sources.block 5) 0) := header2 5 (by decide)
  have wr8 := (Arm64CiliumCallerFragmentResources.mov_right effect .Mint64 (wordCells.block 8) 0 .Writable).trans
    ((Arm64CiliumCallerFragmentResources.adrp_right first .Mint64 (wordCells.block 8) 0 .Writable).trans word8Right)
  have tr8 := (Arm64CiliumCallerFragmentResources.mov_right effect .Mint8unsigned (tagCells.block 8) 0 .Writable).trans
    ((Arm64CiliumCallerFragmentResources.adrp_right first .Mint8unsigned (tagCells.block 8) 0 .Writable).trans tag8Right)
  rcases Arm64CiliumCallerNativeContextMOV.frame (state1 s hi lo) with
    ⟨movPC,_,_,fields2,mem2,profile2,_,program2,_,_,_⟩
  have pcMove : Reference.AArch64.pc (state2 s hi lo) = Reference.AArch64.pc (state1 s hi lo)+4#64 := movPC
  have pc2 : Reference.AArch64.pc (state2 s hi lo) = origin+16#64 := by rw [pcMove,pc1,BitVec.add_assoc];rfl
  have noError2 : read_err (state2 s hi lo).machine = .None :=
    (fields2 .ERR (by decide +kernel) (by decide +kernel)).trans noError1
  have program20 := program2.trans program1
  have mem20 := mem2.trans mem1
  have profile20 := profile2.trans profile1
  have fetched2 : fetch_inst (origin+16#64) (state2 s hi lo).machine = some got.encoding := by
    simpa only [fetch_inst,program20] using gotFetch
  have profileRead2 : read_memory_profile (state2 s hi lo).machine = some profile := by
    simpa only [read_memory_profile,profile20] using profileRead
  have slotValue2 : read_mem_bytes 8 slot (state2 s hi lo).machine = configAddress := by
    simpa only [read_mem_bytes,read_mem,mem20] using slotValue
  obtain ⟨last,gotRun,gotStep,represented⟩ := Arm64CiliumCallerGOTPair.execute entered entry sources words tags wordCells tagCells
    header2 words2 tags2 vectors vectors2 (state2 s hi lo) profile slot configAddress gotPage pending2
    (sources.block 5) oldSP spPointer2 sp2 wr8 tr8 profileRead2 readable slotValue2 origin imm got gotShape pc2 fetched2 geometry noError2
    (Arm64CiliumCallerMOVReaders.temps (Arm64CiliumCallerMOVADRPSource.resultEnv le) ctx ofs) k
  rcases Arm64CiliumCallerNativeConfigGOT.frame (state2 s hi lo) profile slot profileRead2 readable with
    ⟨_,_,_,fields3,mem3,_,_,_,_,_,_⟩
  have nativeSP1 : Reference.AArch64.sp (state1 s hi lo) = Reference.AArch64.sp s :=
    fields1 (.GPR (31#5)) (by decide +kernel) (by decide +kernel)
  have nativeSP2 : Reference.AArch64.sp (state2 s hi lo) = Reference.AArch64.sp (state1 s hi lo) :=
    fields2 (.GPR (31#5)) (by decide +kernel) (by decide +kernel)
  have nativeSP3 : Reference.AArch64.sp (state3 s hi lo profile slot) = Reference.AArch64.sp s :=
    (fields3 (.GPR (31#5)) (by decide +kernel) (by decide +kernel)).trans (nativeSP2.trans nativeSP1)
  have mem30 := mem3.trans mem20
  have nativeView : view (state3 s hi lo profile slot).machine profile = view s.machine profile := by
    simp only [view,mem30]
  have stackKept (o : Int) : CC.Mem.load .Mint8unsigned last.after (storage.block 0) o =
      CC.Mem.load .Mint8unsigned before (storage.block 0) o :=
    (Arm64CiliumCallerGOTFrames.bound_frame last (storage.binding 0) (by decide +kernel) .Mint8unsigned o).trans
      ((effect.other _ _ _ (storage.binding 0) (by decide +kernel) (by decide +kernel) .Mint8unsigned o).trans
        (Arm64CiliumCallerMOVADRPFrames.bound_frame first (storage.binding 0) (by decide +kernel) .Mint8unsigned o))
  have sourceAccess := (Arm64CiliumCallerGOTWrite.access last).trans (effect.access.trans (Arm64CiliumCallerMOVADRPWrite.access first))
  refine ⟨first,middle,effect,last,?_,adrpStep,movStep,gotStep,represented,?_⟩
  · simpa only [resultEnv] using adrpRun.trans (movRun.trans gotRun)
  · rw [nativeView,nativeSP3]
    exact Arm64CiliumCallerFragmentResources.region_bound _ _ _ _ _ sourceAccess stackKept prior

end KProgFormal.ClightRefinement.Arm64CiliumCallerADRPMOVGOTFragment
