import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackHelperEntry
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedABIBase
import KProgFormal.ClightRefinement.Arm64CiliumCallerABIEntry

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackABIEntry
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
open Arm64CiliumCallerVectorSource (Storage)
open Arm64CiliumCallerStackTags (StackTagLocal)
open Arm64CiliumCallerABIEntry (Outside defaultValue observers_outside bound_frame local_frame)

private theorem private_stack_outside :
    Arm64CiliumCallerABIEntry.Outside (Arm64CiliumCallerHeaderTailValues.localName 0) := by
  unfold Arm64CiliumCallerABIEntry.Outside
  decide +kernel

/-- SAME actual whole entry followed by original ABI-base address assignment;
default8 updates to real ABI pointer,default7 ctx/default6 one retained. -/
theorem entry (m : CC.Mem) (abi : ABI m) (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (results : Bool → CC.Block) (resultOffsets : Bool → CC.Integers.Ptrofs)
    (contextInputs : Arm64CiliumCallerLinkedContextPrefix.Inputs abi ctx ctxOfs results resultOffsets)
    (inputs : Fin 30 → BitVec 64) (outcomes : Outcomes m inputs)
    (flagInputs : Fin 4 → BitVec 64)
    (flagOutcomes : Arm64CiliumCallerLinkedFlagSequence.Outcomes m flagInputs)
    (vectors : Storage m) (vectorInputs : Fin 64 → BitVec 64)
    (vectorOutcomes : Arm64CiliumCallerLinkedVectorSequence.Outcomes vectors vectorInputs) (k : CC.Cont) :
    ∃ context : Arm64CiliumCallerLinkedContextStack.Reached m abi ctx ctxOfs results resultOffsets k,
    ∃ resource : Arm64CiliumCallerABIBase.Storage m,∃ helper : Arm64CiliumCallerHelperSetup.Storage m,∃ scalars : Arm64CiliumCallerEntryScalars.Locals m,∃ stackTags : StackTagLocal m,∃ lr : LRLocal m,∃ words : Table false m,∃ tags : Table true m,
    ∃ wordCells : Cells false m,∃ tagCells : Cells true m,∃ locals : Locals m,
    ∃ traceGPR traceFlags traceVectors finalMem,
      CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m)
        (CC.Eapp (CC.Eapp (CC.Eapp (CC.Eapp context.traceFirst context.traceSecond) traceGPR) traceFlags) traceVectors)
        (.State procedure Arm64CiliumCallerABIBase.after k (allocation m).1
          (Arm64CiliumCallerVectorSequence.finalTemps vectorInputs 0 64
            (Arm64CiliumCallerFlagSequence.finalTemps flagInputs 0 4
            (finalTemps inputs 0 31 (Arm64CiliumCallerGPREntry.contextTemps ctx ctxOfs results resultOffsets)))) finalMem) ∧
      CC.Mem.load .Mint64 finalMem resource.block 0 = some (.Vptr abi.block 0) ∧
      CC.Mem.load .Mint64 finalMem helper.block 0 = some (.Vptr ctx ctxOfs) ∧
      (∀ i : Fin 2,CC.Mem.load (Arm64CiliumCallerEntryScalars.chunk i) finalMem (scalars.block i) 0 =
        some (Arm64CiliumCallerEntryScalars.value i)) ∧
      (∀ i : Fin 8,CC.Mem.load .Mint8unsigned finalMem stackTags.block (i.val : Int) = some (.Vint 0)) ∧
      Arm64CiliumCallerVectorSequence.Initialized vectors finalMem vectorInputs 64 ∧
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
        some (defaultValue ctx ctxOfs abi.block i)) ∧
      (∀ c o,CC.Mem.load c finalMem (context.resource.block 0) o =
        CC.Mem.load c context.suppliedSecond (context.resource.block 0) o) ∧
      CC.Mem.rangePerm finalMem (context.resource.block 0) 0 32 .Cur .Freeable = true ∧
      FrameBelow m.nextblock m finalMem ∧ finalMem.access = (allocation m).2.access ∧
      finalMem.nextblock = (allocation m).2.nextblock := by
  obtain ⟨context,helper,scalars,stackTags,lr,words,tags,wordCells,tagCells,locals,traceGPR,traceFlags,
      traceVectors,beforeBase,firstRun,helperRead,scalarReads,stackReads,vectorReads,lrRead,flags,gprs,wordReads,tagReads,
      ⟨wordEntry⟩,⟨tagEntry⟩,dataRead,endRead,cbReads,defaultReads,privateStackReads,_,firstFrame,firstAccess,firstNext⟩ :=
    Arm64CiliumCallerLinkedStackHelperEntry.entry m abi ctx ctxOfs results resultOffsets contextInputs inputs outcomes
      flagInputs flagOutcomes vectors vectorInputs vectorOutcomes k
  let temps := Arm64CiliumCallerHelperSetup.entryTemps ctx ctxOfs results resultOffsets inputs flagInputs vectorInputs
  obtain ⟨resource⟩ := Arm64CiliumCallerABIBase.storage m
  obtain ⟨finalMem,baseRun,stored,baseRead,blocks,baseFrame,baseAccess,baseNext⟩ :=
    Arm64CiliumCallerLinkedABIBase.execute resource abi firstAccess temps k
  have helperFrame := bound_frame resource blocks helper.binding
    (by unfold Outside;decide +kernel : Outside ___a64_sim_helper_ctx)
  have wordFrame := bound_frame resource blocks words.binding (observers_outside.2.2.2.1 false)
  have tagFrame := bound_frame resource blocks tags.binding (observers_outside.2.2.2.1 true)
  have abiFrame := bound_frame resource blocks abi.binding observers_outside.2.1
  have lrFrame := bound_frame resource blocks lr.binding observers_outside.2.2.2.2.2.1
  have vectorFrame := bound_frame resource blocks vectors.binding observers_outside.2.2.2.2.2.2.1
  have stackFrame := bound_frame resource blocks stackTags.binding observers_outside.2.2.2.2.2.2.2.1
  have scalarFrame (i : Fin 2) := bound_frame resource blocks (scalars.binding i) (observers_outside.2.2.2.2.2.2.2.2 i)
  have gprReads : Initialized m finalMem inputs 31 := by
    constructor
    · intro i below
      exact (local_frame resource blocks _ (observers_outside.1 i).1 .Mint64 0).trans (gprs.word i below)
    · intro i below
      exact (local_frame resource blocks _ (observers_outside.1 i).2 .Mint8unsigned 0).trans (gprs.tag i below)
  have flagReads : Arm64CiliumCallerFlagSequence.Initialized m finalMem flagInputs 4 := by
    intro i below
    exact (local_frame resource blocks _ (observers_outside.2.2.2.2.1 i) .Mint8unsigned 0).trans (flags i below)
  have currentDefaults (i : Fin 9) :
      CC.Mem.load (Arm64CiliumCallerDefaults.chunk i) finalMem (locals.block i) 0 =
        some (defaultValue ctx ctxOfs abi.block i) := by
    by_cases changed : i = 8
    · subst i
      have oldBinding := locals.binding 8
      change (allocation m).1.get ___a64_sim_helper_abi_base =
        some (locals.block 8,CC.tptr CC.tvoid) at oldBinding
      have same : locals.block 8 = resource.block :=
        congrArg Prod.fst (Option.some.inj (oldBinding.symm.trans resource.binding))
      change CC.Mem.load .Mint64 finalMem (locals.block 8) 0 = some (.Vptr abi.block 0)
      rw [same]
      exact baseRead
    · have frame := bound_frame resource blocks (locals.binding i) (observers_outside.2.2.1 i changed)
        (Arm64CiliumCallerDefaults.chunk i) 0
      simpa only [defaultValue,if_neg changed] using frame.trans (defaultReads i)
  have privateStackFrame := bound_frame resource blocks (context.resource.binding 0) private_stack_outside
  refine ⟨context,resource,helper,scalars,stackTags,lr,words,tags,wordCells,tagCells,locals,traceGPR,traceFlags,traceVectors,
    finalMem,?_,baseRead,(helperFrame .Mint64 0).trans helperRead,(fun i => (scalarFrame i _ 0).trans (scalarReads i)),(fun i => (stackFrame .Mint8unsigned _).trans (stackReads i)),(fun i below => (vectorFrame .Mint64 _).trans (vectorReads i below)),(lrFrame .Mint64 0).trans lrRead,flagReads,gprReads,
    (fun i => (wordFrame .Mint64 _).trans (wordReads i)),
    (fun i => (tagFrame .Mint64 _).trans (tagReads i)),
    ⟨Arm64CiliumCallerLinkedFlagEntry.table_frame wordEntry wordFrame⟩,
    ⟨Arm64CiliumCallerLinkedFlagEntry.table_frame tagEntry tagFrame⟩,
    (abiFrame .Mint64 0).trans dataRead,(abiFrame .Mint64 8).trans endRead,
    (fun i => (abiFrame .Mint32 (Arm64CiliumCallerCB.offset i)).trans (cbReads i)),
    currentDefaults,
    (fun c o => (privateStackFrame c o).trans (privateStackReads c o)),
    Arm64CiliumCallerLinkedContextStack.stack_permissions context.resource (baseAccess.trans firstAccess),
    firstFrame.trans baseFrame,
    baseAccess.trans firstAccess,baseNext.trans firstNext⟩
  simpa only [temps,Arm64CiliumCallerHelperSetup.entryTemps,CC.E0,CC.Eapp,List.append_nil] using star_trans firstRun baseRun.sound

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackABIEntry
