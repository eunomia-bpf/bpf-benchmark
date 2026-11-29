import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVInitializerPrefix

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVEntryInitializers
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerContext (ABI effect)
open Arm64CiliumCallerMOVInitializerPrefix (Resources Rights)

/-- Only actual current callback outcomes and genuine store equations; no source run is a field. -/
structure Callbacks (m : CC.Mem) (abi : ABI m) (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs) where
  firstResult : CC.Block
  firstOfs : CC.Integers.Ptrofs
  secondResult : CC.Block
  secondOfs : CC.Integers.Ptrofs
  firstTrace : CC.Trace
  secondTrace : CC.Trace
  suppliedFirst : CC.Mem
  afterFirst : CC.Mem
  suppliedSecond : CC.Mem
  afterSecond : CC.Mem
  firstProvider : CC.externalCall effect ge.genv_genv.toSenv
    [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (0#32)] (allocation m).2 firstTrace (.Vptr firstResult firstOfs) suppliedFirst
  firstStore : CC.Mem.store .Mint64 suppliedFirst abi.block 0 (.Vptr firstResult firstOfs) = some afterFirst
  secondProvider : CC.externalCall effect ge.genv_genv.toSenv
    [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (4#32)] afterFirst secondTrace (.Vptr secondResult secondOfs) suppliedSecond
  secondStore : CC.Mem.store .Mint64 suppliedSecond abi.block 8 (.Vptr secondResult secondOfs) = some afterSecond

noncomputable def temps {m : CC.Mem} {abi : ABI m} {ctx : CC.Block} {ctxOfs : CC.Integers.Ptrofs}
    (calls : Callbacks m abi ctx ctxOfs) : CC.TempEnv :=
  Arm64CiliumCallerMOVContextPrefix.secondTemps ctx ctxOfs calls.firstResult calls.firstOfs calls.secondResult calls.secondOfs

def trace {m : CC.Mem} {abi : ABI m} {ctx : CC.Block} {ctxOfs : CC.Integers.Ptrofs}
    (calls : Callbacks m abi ctx ctxOfs) : CC.Trace := CC.Eapp calls.firstTrace calls.secondTrace

private theorem store_right {c : CC.Chunk} {before after : CC.Mem} {b : CC.Block} {o : Int} {v : CC.Val}
    (stored : CC.Mem.store c before b o v = some after) : CC.Mem.validAccess before c b o .Writable = true := by
  cases right : CC.Mem.validAccess before c b o .Writable with
  | false => simp only [CC.Mem.store,right,Bool.false_eq_true,ite_false] at stored; cases stored
  | true => rfl

/-- Rebuild both actual invocations in the current world and identify their exact heaps. -/
theorem callbacks {m : CC.Mem} {abi : ABI m} {ctx : CC.Block} {ctxOfs : CC.Integers.Ptrofs}
    (calls : Callbacks m abi ctx ctxOfs) (k : CC.Cont) :
    ∃ first : Arm64CiliumCallerMOVContextPrefix.First m abi ctx ctxOfs calls.firstResult calls.firstOfs
        calls.firstTrace calls.suppliedFirst k,
    ∃ final : Arm64CiliumCallerMOVContextPrefix.Final first calls.secondResult calls.secondOfs
        calls.secondTrace calls.suppliedSecond,
      final.after = calls.afterSecond := by
  obtain ⟨first,next⟩ := Arm64CiliumCallerMOVContextPrefix.execute abi ctx ctxOfs
    calls.firstResult calls.firstOfs calls.firstTrace calls.firstProvider (store_right calls.firstStore) k
  have firstHeap : first.after = calls.afterFirst := Option.some.inj (first.stored.symm.trans calls.firstStore)
  have secondProvider : CC.externalCall effect ge.genv_genv.toSenv
      [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (4#32)] first.after calls.secondTrace
      (.Vptr calls.secondResult calls.secondOfs) calls.suppliedSecond := by
    rw [firstHeap]
    exact calls.secondProvider
  obtain ⟨final⟩ := next calls.secondResult calls.secondOfs calls.secondTrace calls.suppliedSecond
    secondProvider (store_right calls.secondStore)
  exact ⟨first,final,Option.some.inj (final.stored.symm.trans calls.secondStore)⟩

/-- The original parameter survives exactly these two callback temporary updates. -/
theorem context_temp {m : CC.Mem} {abi : ABI m} {ctx : CC.Block} {ctxOfs : CC.Integers.Ptrofs}
    (calls : Callbacks m abi ctx ctxOfs) : (temps calls).get _ctx = some (.Vptr ctx ctxOfs) := by
  unfold temps Arm64CiliumCallerMOVContextPrefix.secondTemps
  rw [CC.PTree.gso _ _ _ _ (by decide +kernel : Arm64CiliumCallerContext.temp true ≠ _ctx)]
  exact Arm64CiliumCallerMOVContextPrefix.context_temp ctx ctxOfs calls.firstResult calls.firstOfs

/-- Actual current function entry and all initializer stages reach the real caller label.
Every later callback chain starts on the preceding heap; rights are at the reached heaps. -/
theorem entry {m : CC.Mem} (r : Resources m) (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (calls : Callbacks m r.abi ctx ctxOfs) (locals : Arm64CiliumCallerDefaults.Locals m)
    (cbRights : ∀ i : Fin 5,CC.Mem.validAccess calls.afterSecond .Mint32 r.abi.block (Arm64CiliumCallerCB.offset i) .Writable = true)
    (defaultRights : ∀ i : Fin 9,CC.Mem.validAccess calls.afterSecond (Arm64CiliumCallerDefaults.chunk i) (locals.block i) 0 .Writable = true)
    (words : Arm64CiliumCallerTables.Table false m) (tags : Arm64CiliumCallerTables.Table true m)
    (wordCells : Arm64CiliumCallerInitializers.Cells false m) (tagCells : Arm64CiliumCallerInitializers.Cells true m)
    (lr : Arm64CiliumCallerLink.LRLocal m)
    (inputs : Fin 30 → BitVec 64) (flagInputs : Fin 4 → BitVec 64) (vectorInputs : Fin 64 → BitVec 64) (k : CC.Cont) :
    ∃ beforeGPR,
      CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m) (trace calls)
        (.State procedure Arm64CiliumCallerDefaults.after k (allocation m).1 (temps calls) beforeGPR) ∧
      ∀ (afterGPR : CC.Mem) (traceGPR : CC.Trace)
        (gprs : Arm64CiliumCallerMOVGPRSequence.Chain m inputs 0 31 beforeGPR traceGPR afterGPR),
      (∀ i : Fin 31,CC.Mem.validAccess afterGPR .Mint64 words.block (8*(i.val : Int)) .Writable = true) →
      (∀ i : Fin 31,CC.Mem.validAccess afterGPR .Mint64 tags.block (8*(i.val : Int)) .Writable = true) →
      ∃ beforeFlags,
        CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m) (CC.Eapp (trace calls) traceGPR)
          (.State procedure Arm64CiliumCallerInitializers.afterTables k (allocation m).1
            (Arm64CiliumCallerGPRSequence.finalTemps inputs 0 31 (temps calls)) beforeFlags) ∧
        ∀ (beforeLR : CC.Mem) (traceFlags : CC.Trace)
          (flags : Arm64CiliumCallerMOVFlags.Chain m flagInputs 0 4 beforeFlags traceFlags beforeLR),
        CC.Mem.validAccess beforeLR .Mint64 lr.block 0 .Writable = true →
        ∃ beforeVectors,
          CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m)
            (CC.Eapp (CC.Eapp (trace calls) traceGPR) traceFlags)
            (.State procedure Arm64CiliumCallerFlags.vectorStart k (allocation m).1
              (Arm64CiliumCallerFlagSequence.finalTemps flagInputs 0 4
                (Arm64CiliumCallerGPRSequence.finalTemps inputs 0 31 (temps calls))) beforeVectors) ∧
          ∀ (afterVectors : CC.Mem) (traceVectors : CC.Trace)
            (vectors : Arm64CiliumCallerMOVVectorSequence.Chain m r.vectors vectorInputs 0 64 beforeVectors traceVectors afterVectors),
          Rights r afterVectors →
          ∃ finalMem finalLe,CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m)
              (CC.Eapp (CC.Eapp (trace calls) traceGPR) (CC.Eapp traceFlags traceVectors))
              (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 finalLe finalMem) ∧
            finalLe.get _i = some (.Vint (32#32)) ∧
            Arm64CiliumCallerVectorPointerLoopSequence.Initialized r.header r.vectors finalMem 32 ∧
            Arm64CiliumCallerMOVHeaderTail.Initialized r.header r.tail finalMem 16 ∧
            Arm64CiliumCallerHeaderSequence.Initialized r.header r.sources finalMem 12 := by
  obtain ⟨first,outcome,sameHeap⟩ := callbacks calls k
  have actualCB : ∀ i : Fin 5,CC.Mem.validAccess outcome.after .Mint32 r.abi.block (Arm64CiliumCallerCB.offset i) .Writable = true := by
    simpa only [sameHeap] using cbRights
  have actualDefaults : ∀ i : Fin 9,CC.Mem.validAccess outcome.after (Arm64CiliumCallerDefaults.chunk i) (locals.block i) 0 .Writable = true := by
    simpa only [sameHeap] using defaultRights
  obtain ⟨beforeGPR,firstRun,defaults,cb,dataRead,endRead,firstFrame,firstAccess,firstNext⟩ :=
    Arm64CiliumCallerMOVDefaults.from_callbacks locals first outcome actualCB actualDefaults
  refine ⟨beforeGPR,firstRun,?_⟩
  intro afterGPR traceGPR gprs wordRights tagRights
  obtain ⟨beforeFlags,tableRun,wordReads,tagReads,wordEntry,tagEntry,tableBlocks,tableFrame,tableAccess,tableNext⟩ :=
    Arm64CiliumCallerMOVInitializers.from_chain gprs words tags wordCells tagCells wordRights tagRights (temps calls) k
  have beforeFlagsRun := star_trans firstRun tableRun
  refine ⟨beforeFlags,beforeFlagsRun,?_⟩
  intro beforeLR traceFlags flags lrRight
  have currentInput : (Arm64CiliumCallerGPRSequence.finalTemps inputs 0 31 (temps calls)).get _ctx = some (.Vptr ctx ctxOfs) := by
    rw [Arm64CiliumCallerHelperSetup.gpr_temps]
    exact context_temp calls
  obtain ⟨beforeVectors,flagRun,complete⟩ := Arm64CiliumCallerMOVInitializerPrefix.from_flags r flags lr lrRight
    vectorInputs ctx ctxOfs (Arm64CiliumCallerGPRSequence.finalTemps inputs 0 31 (temps calls)) k currentInput
  refine ⟨beforeVectors,star_trans beforeFlagsRun flagRun,?_⟩
  intro afterVectors traceVectors vectors rights
  obtain ⟨finalMem,finalLe,full,index,ptrs,tail,header⟩ := complete afterVectors traceVectors vectors rights
  exact ⟨finalMem,finalLe,star_trans beforeFlagsRun full,index,ptrs,tail,header⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVEntryInitializers
