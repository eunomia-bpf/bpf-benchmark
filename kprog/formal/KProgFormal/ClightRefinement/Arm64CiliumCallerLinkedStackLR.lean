import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackFlagEntry
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLR
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedFlagEntry
import KProgFormal.ClightRefinement.Arm64CiliumCallerLR

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackLR
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation LRLocal)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerContext (ABI)
open Arm64CiliumCallerDefaults (Locals)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells lastCell)
open Arm64CiliumCallerGPRFrames (Initialized)
open Arm64CiliumCallerGPRSequence (finalTemps)
open Arm64CiliumCallerLinkedGPRSequence (Outcomes)
open Arm64CiliumCallerLR (observers_outside local_frame bound_frame)

/-- SAME whole entry followed by the actual LRzero assignment. -/
theorem entry (m : CC.Mem) (abi : ABI m) (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (results : Bool → CC.Block) (resultOffsets : Bool → CC.Integers.Ptrofs)
    (contextInputs : Arm64CiliumCallerLinkedContextPrefix.Inputs abi ctx ctxOfs results resultOffsets)
    (inputs : Fin 30 → BitVec 64) (outcomes : Outcomes m inputs)
    (flagInputs : Fin 4 → BitVec 64)
    (flagOutcomes : Arm64CiliumCallerLinkedFlagSequence.Outcomes m flagInputs) (k : CC.Cont) :
    ∃ context : Arm64CiliumCallerLinkedContextStack.Reached m abi ctx ctxOfs results resultOffsets k,
    ∃ lr : LRLocal m,∃ words : Table false m,∃ tags : Table true m,
    ∃ wordCells : Cells false m,∃ tagCells : Cells true m,∃ locals : Locals m,
    ∃ traceGPR traceFlags finalMem,
      CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m)
        (CC.Eapp (CC.Eapp (CC.Eapp context.traceFirst context.traceSecond) traceGPR) traceFlags)
        (.State procedure Arm64CiliumCallerFlags.vectorStart k (allocation m).1
          (Arm64CiliumCallerFlagSequence.finalTemps flagInputs 0 4
            (finalTemps inputs 0 31 (Arm64CiliumCallerGPREntry.contextTemps ctx ctxOfs results resultOffsets))) finalMem) ∧
      CC.Mem.load .Mint64 finalMem lr.block 0 = some (.Vlong (0#64)) ∧
      Arm64CiliumCallerFlagSequence.Initialized m finalMem flagInputs 4 ∧
      Initialized m finalMem inputs 31 ∧
      (∀ i,CC.Mem.load .Mint64 finalMem words.block (8*(i.val : Int)) =
        some (.Vptr (wordCells.block i) 0)) ∧
      (∀ i,CC.Mem.load .Mint64 finalMem tags.block (8*(i.val : Int)) =
        some (.Vptr (tagCells.block i) 0)) ∧
      Nonempty (Arm64CiliumCallerLinkedInitializers.Initialized false m finalMem words (lastCell false wordCells)) ∧
      Nonempty (Arm64CiliumCallerLinkedInitializers.Initialized true m finalMem tags (lastCell true tagCells)) ∧
      CC.Mem.load .Mint64 finalMem abi.block 0 = some (.Vptr (results false) (resultOffsets false)) ∧
      CC.Mem.load .Mint64 finalMem abi.block 8 = some (.Vptr (results true) (resultOffsets true)) ∧
      (∀ i,CC.Mem.load .Mint32 finalMem abi.block (Arm64CiliumCallerCB.offset i) = some (.Vint (0#32))) ∧
      (∀ i,CC.Mem.load (Arm64CiliumCallerDefaults.chunk i) finalMem (locals.block i) 0 =
        some (Arm64CiliumCallerDefaults.value i)) ∧
      (∀ c o,CC.Mem.load c finalMem (context.resource.block 0) o =
        CC.Mem.load c context.suppliedSecond (context.resource.block 0) o) ∧
      CC.Mem.rangePerm finalMem (context.resource.block 0) 0 32 .Cur .Freeable = true ∧
      FrameBelow m.nextblock m finalMem ∧ finalMem.access = (allocation m).2.access ∧
      finalMem.nextblock = (allocation m).2.nextblock := by
  obtain ⟨context,words,tags,wordCells,tagCells,locals,traceGPR,traceFlags,beforeLR,
      firstRun,flags,gprs,wordReads,tagReads,⟨wordEntry⟩,⟨tagEntry⟩,dataRead,endRead,cbReads,
      defaultReads,stackReads,_,firstFrame,firstAccess,firstNext⟩ :=
    Arm64CiliumCallerLinkedStackFlagEntry.entry m abi ctx ctxOfs results resultOffsets contextInputs inputs outcomes
      flagInputs flagOutcomes k
  obtain ⟨lr⟩ := Arm64CiliumCallerLink.lr_local m
  let temps := Arm64CiliumCallerFlagSequence.finalTemps flagInputs 0 4
    (finalTemps inputs 0 31 (Arm64CiliumCallerGPREntry.contextTemps ctx ctxOfs results resultOffsets))
  obtain ⟨finalMem,lrRun,stored,lrRead,blocks,lastFrame,lastAccess,lastNext⟩ :=
    Arm64CiliumCallerLinkedLR.execute lr firstAccess temps k
  have wordFrame := bound_frame lr blocks words.binding (observers_outside.2.2.2.1 false)
  have tagFrame := bound_frame lr blocks tags.binding (observers_outside.2.2.2.1 true)
  have abiFrame := bound_frame lr blocks abi.binding observers_outside.2.1
  have gprReads : Initialized m finalMem inputs 31 := by
    constructor
    · intro i below
      exact (local_frame lr blocks _ (observers_outside.1 i).1 .Mint64 0).trans (gprs.word i below)
    · intro i below
      exact (local_frame lr blocks _ (observers_outside.1 i).2 .Mint8unsigned 0).trans (gprs.tag i below)
  have flagReads : Arm64CiliumCallerFlagSequence.Initialized m finalMem flagInputs 4 := by
    intro i below
    exact (local_frame lr blocks _ (observers_outside.2.2.2.2 i) .Mint8unsigned 0).trans (flags i below)
  have defaultFrame (i : Fin 9) :=
    bound_frame lr blocks (locals.binding i) (observers_outside.2.2.1 i)
      (Arm64CiliumCallerDefaults.chunk i) 0
  have stackFrame := bound_frame lr blocks (context.resource.binding 0)
    (by decide : Arm64CiliumCallerHeaderTailValues.localName 0 ≠ ___a64_lr)
  refine ⟨context,lr,words,tags,wordCells,tagCells,locals,traceGPR,traceFlags,finalMem,?_,
    lrRead,flagReads,gprReads,(fun i => (wordFrame .Mint64 _).trans (wordReads i)),
    (fun i => (tagFrame .Mint64 _).trans (tagReads i)),
    ⟨Arm64CiliumCallerLinkedFlagEntry.table_frame wordEntry wordFrame⟩,
    ⟨Arm64CiliumCallerLinkedFlagEntry.table_frame tagEntry tagFrame⟩,
    (abiFrame .Mint64 0).trans dataRead,(abiFrame .Mint64 8).trans endRead,
    (fun i => (abiFrame .Mint32 (Arm64CiliumCallerCB.offset i)).trans (cbReads i)),
    (fun i => (defaultFrame i).trans (defaultReads i)),
    (fun c o => (stackFrame c o).trans (stackReads c o)),
    Arm64CiliumCallerLinkedContextStack.stack_permissions context.resource (lastAccess.trans firstAccess),
    firstFrame.trans lastFrame,
    lastAccess.trans firstAccess,lastNext.trans firstNext⟩
  simpa only [CC.Eapp,CC.E0,List.append_nil,temps] using star_trans firstRun lrRun.sound

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackLR
