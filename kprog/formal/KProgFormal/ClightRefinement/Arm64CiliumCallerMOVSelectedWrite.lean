import KProgFormal.ClightRefinement.Arm64CiliumCallerGOTPair

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSelectedWrite
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerMOVWrite (Resources Effect)
open Arm64CiliumCallerMOVContext (TableBinding)
open Arm64CiliumCallerMOVGPRFrame (Cells)
open Arm64CiliumCallerMOVRegisters (Extra)
open Arm64CiliumCallerMOVADRPPending (Pending)
open Arm64CiliumCallerNativeContextMOV (after)

private theorem allocated {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) :
    CC.AllocVariables ge.genv_cenv CC.emptyEnv initial procedure.fn_vars e heap := by
  cases entered with
  | intro _ _ _ alloc _ => exact alloc

/-- The real ordinary pointer writer derives its stores from the two current
selected-cell permissions. Every other frame follows the same actual allocation. -/
theorem write {args : List CC.Val} {initial heap m : CC.Mem} {e : CC.Env} {le : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e le heap)
    (entry sp table word tags tagCell ctx : CC.Block)
    (oldSP : CC.Val) (ofs : CC.Integers.Ptrofs)
    (resources : Resources e m entry sp table word tags tagCell oldSP)
    (wordRight : CC.Mem.validAccess m .Mint64 word 0 .Writable = true)
    (tagRight : CC.Mem.validAccess m .Mint8unsigned tagCell 0 .Writable = true)
    (k : CC.Cont) (valid : CC.isCallCont k = true) :
    ∃ after, Effect initial m after e word tagCell ctx ofs ∧
      InternalRun ge 53 (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write_pointer)
        [.Vptr entry 0,.Vlong 19,.Vptr ctx ofs,.Vint 1] k m) (.Returnstate .Vundef k after) := by
  obtain ⟨middle,wordStore⟩ : ∃ middle, CC.Mem.store .Mint64 m word 0 (.Vptr ctx ofs) = some middle := by
    simp only [CC.Mem.store,wordRight,ite_true]
    exact ⟨_,rfl⟩
  have tagRights := (CC.Mem.validAccess_store_eq wordStore .Mint8unsigned tagCell 0 .Writable).trans tagRight
  obtain ⟨after,tagStore⟩ : ∃ after, CC.Mem.store .Mint8unsigned middle tagCell 0 (.Vint 1) = some after := by
    simp only [CC.Mem.store,tagRights,ite_true]
    exact ⟨_,rfl⟩
  have distinct := (allocated_local_storage (allocated entered)).2
  have headerOther := distinct _ _ _ _ resources.wordBinding resources.header (by decide)
  have tableOther := distinct _ _ _ _ resources.wordBinding resources.tagTable (by decide)
  have tagOther := distinct _ _ _ _ resources.wordBinding resources.tagBinding (by decide)
  have tagRoot := (CC.Mem.load_store_other wordStore CC.Mptr entry 8 (.inl (Ne.symm headerOther))).trans resources.tagRoot
  have tagSlot := (CC.Mem.load_store_other wordStore CC.Mptr tags 152 (.inl (Ne.symm tableOther))).trans resources.tagSlot
  have run := Arm64PointerWrite.execute_value_stores_loaded_layout ge Arm64CiliumCallerMOVWrite.layout k valid m middle after
    entry sp table word tags tagCell oldSP 19 (.Vptr ctx ofs) 1 resources.spPointer resources.spRead
    resources.wordRoot resources.wordSlot tagRoot tagSlot (fun _ => rfl) wordStore tagStore
  have tagResult : CC.Val.loadResult .Mint8unsigned (.Vint 1) = .Vint 1 := by decide +kernel
  refine ⟨after,⟨⟨middle,wordStore,tagStore⟩,?_,?_,?_,?_,?_,?_⟩,run⟩
  · exact (CC.Mem.load_store_other tagStore .Mint64 word 0 (.inl tagOther)).trans (CC.Mem.load_store_same wordStore)
  · simpa only [tagResult] using CC.Mem.load_store_same tagStore
  · intro id ty b binding notWord notTag chunk offset
    exact (CC.Mem.load_store_other tagStore chunk b offset
      (.inl (distinct _ _ _ _ binding resources.tagBinding notTag))).trans
      (CC.Mem.load_store_other wordStore chunk b offset
        (.inl (distinct _ _ _ _ binding resources.wordBinding notWord)))
  · exact (FrameBelow.store ((allocated_local_storage (allocated entered)).1 _ _ resources.wordBinding).1 wordStore).trans
      (FrameBelow.store ((allocated_local_storage (allocated entered)).1 _ _ resources.tagBinding).1 tagStore)
  · exact (CC.Mem.store_access tagStore).trans (CC.Mem.store_access wordStore)
  · exact (CC.Mem.store_nextblock tagStore).trans (CC.Mem.store_nextblock wordStore)

private theorem finish (world : CC.CGenv) (m : CC.Mem) (e : CC.Env) (le : CC.TempEnv)
    (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (k : CC.Cont) :
    InternalRun world 3 (.Returnstate .Vundef (Arm64CiliumCallerMOVReaders.continuation e le ctx ofs k) m)
      (.State procedure .Sskip k e (Arm64CiliumCallerMOVReaders.temps le ctx ofs) m) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))

/-- Reuse the actual110-step reader invocation and original53-step writer,
then the original three return steps; no whole-access-map premise is needed. -/
theorem execute {args : List CC.Val} {initial heap memory : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    (entry sp table word tags tagCell ctx r0Cell r0Tag : CC.Block) (oldSP : CC.Val) (ofs : CC.Integers.Ptrofs)
    (resources : Resources e memory entry sp table word tags tagCell oldSP)
    (reads : Arm64CiliumCallerMOVReaders.Reads memory entry table r0Cell tags r0Tag ctx ofs)
    (addresses : Arm64Registers.PointerOrigins) (raw : BitVec 64)
    (represented : Arm64Registers.ValueRep addresses (.Vptr ctx ofs) raw)
    (wordRight : CC.Mem.validAccess memory .Mint64 word 0 .Writable = true)
    (tagRight : CC.Mem.validAccess memory .Mint8unsigned tagCell 0 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ final, Effect initial memory final e word tagCell ctx ofs ∧
      InternalRun ge 166 (.State procedure Arm64CiliumCallerMOVPrefix.loop k e le memory)
        (.State procedure .Sskip k e (Arm64CiliumCallerMOVReaders.temps le ctx ofs) final) := by
  obtain ⟨final,effect,writer⟩ := write entered entry sp table word tags tagCell ctx oldSP ofs resources
    wordRight tagRight (Arm64CiliumCallerMOVReaders.continuation e le ctx ofs k) rfl
  have readers := Arm64CiliumCallerMOVReaders.invoke entered memory entry table r0Cell tags r0Tag ctx ofs reads
    addresses raw represented resources.header le k
  exact ⟨final,effect,(readers.trans writer).trans (finish ge final e le ctx ofs k)⟩

/-- The original MOV caller preserves the pending GOT relation using only
its actual selected write rights and the same reached heap/reader observations. -/
theorem caller {args : List CC.Val} {initial heap memory : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    {entry sp table word tags tagCell ctx r0Cell r0Tag vectors : CC.Block}
    {oldSP : CC.Val} {ofs : CC.Integers.Ptrofs} {flagCells : Fin 4 → CC.Block}
    (resources : Resources e memory entry sp table word tags tagCell oldSP)
    (tableBinding : TableBinding e table) (extra : Extra e memory entry sp vectors flagCells)
    (blocks : Bool → Fin 31 → CC.Block) (cells : Cells e memory table tags blocks)
    (reads : Arm64CiliumCallerMOVReaders.Reads memory entry table r0Cell tags r0Tag ctx ofs)
    {labels addresses origins} (s : Reference.AArch64.State) (configAddress gotPage : BitVec 64)
    (h : Pending labels addresses origins memory (.Vptr entry 0) s configAddress gotPage)
    (wordRight : CC.Mem.validAccess memory .Mint64 word 0 .Writable = true)
    (tagRight : CC.Mem.validAccess memory .Mint8unsigned tagCell 0 .Writable = true)
    (origin : BitVec 64) (pc : Reference.AArch64.pc s = origin+12#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (noError : read_err s.machine = .None) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ final, Effect initial memory final e word tagCell ctx ofs ∧
      InternalRun ge 169 (.State procedure Arm64CiliumCallerMOVADRPSource.rest k e le memory)
        (.State procedure Arm64CiliumCallerMOVPendingCaller.rest k e (Arm64CiliumCallerMOVReaders.temps le ctx ofs) final) ∧
      Reference.AArch64.step s = ⟨after s,[],none⟩ ∧
      Pending labels addresses origins final (.Vptr entry 0) (after s) configAddress gotPage := by
  have input := Arm64CiliumCallerMOVPendingCopy.incoming h table r0Cell tags r0Tag ctx ofs reads
  obtain ⟨final,effect,run⟩ := execute entered entry sp table word tags tagCell ctx r0Cell r0Tag oldSP ofs
    resources reads addresses (Reference.AArch64.gpr s 0) input wordRight tagRight le
    (.Kseq Arm64CiliumCallerMOVPendingCaller.rest k)
  exact ⟨final,effect,(Arm64CiliumCallerMOVPendingCaller.start_run e le memory k).trans
      (run.trans (Arm64CiliumCallerMOVPendingCaller.leave e (Arm64CiliumCallerMOVReaders.temps le ctx ofs) final k)),
    Arm64CiliumCallerNativeContextMOV.at_site origin s pc code noError,
    Arm64CiliumCallerMOVPendingCopy.copy resources tableBinding extra effect blocks cells reads s configAddress gotPage h⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSelectedWrite
