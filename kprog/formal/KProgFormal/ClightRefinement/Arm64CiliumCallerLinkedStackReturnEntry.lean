import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackSPEntry
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedReturnSuffix

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackReturnEntry
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation LRLocal)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerContext (ABI)
open Arm64CiliumCallerDefaults (Locals)
open Arm64CiliumCallerTables (Table tableName)
open Arm64CiliumCallerInitializers (Cells lastCell)
open Arm64CiliumCallerGPRSource (declaration)
open Arm64CiliumCallerGPRFrames (localRead)
open Arm64CiliumCallerGPRSequence (finalTemps)
open Arm64CiliumCallerLinkedGPRSequence (Outcomes)
open Arm64CiliumCallerVectorSource (Storage)
open Arm64CiliumCallerStackTags (StackTagLocal)
open Arm64CiliumCallerContextEntry (CurrentGPR defaultValue)
open Arm64CiliumCallerHeaderSource (Header Sources)


open Arm64CiliumCallerReaderEntry (Reads)

/-- Resume the SAME actual entry/SPStore through143 pure suffix steps to
kind3. All before/post resources are retained, and R30 RETURN10/valid0 are
derived from that original packet. The provider is not executed or assumed. -/
theorem entry (m : CC.Mem) (abi : ABI m) (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (results : Bool → CC.Block) (resultOffsets : Bool → CC.Integers.Ptrofs)
    (contextInputs : Arm64CiliumCallerLinkedContextPrefix.Inputs abi ctx ctxOfs results resultOffsets)
    (inputs : Fin 30 → BitVec 64) (outcomes : Outcomes m inputs)
    (flagInputs : Fin 4 → BitVec 64)
    (flagOutcomes : Arm64CiliumCallerLinkedFlagSequence.Outcomes m flagInputs)
    (vectors : Storage m) (vectorInputs : Fin 64 → BitVec 64)
    (vectorOutcomes : Arm64CiliumCallerLinkedVectorSequence.Outcomes vectors vectorInputs)
    (labels : Arm64CodeRegisters.Labels) (addresses : Arm64Registers.PointerOrigins)
    (origins : Reference.Provenance.AArch64.Origins) (contextAddress : BitVec 64)
    (binding : addresses ctx = some contextAddress) (s : Reference.AArch64.State)
    (gprMatch : ∀ i,Reference.AArch64.gpr s i = Reference.Provenance.AArch64.materialize origins
      (Arm64CiliumCallerNativeRegisters.rawWord contextAddress ctxOfs inputs i)
      (Arm64CiliumCallerNativeRegisters.tag i))
    (spMatch : Reference.AArch64.sp s = origins.stack)
    (vectorMatch : ∀ high i,vectorInputs (Arm64CiliumCallerVectorView.inputIndex high i) =
      Arm64ProducerVectorView.vectorHalf s high i)
    (flagMatch : ∀ i,CC.Val.Vint (Arm64Producer.flagWord (flagInputs i)) =
      Arm64ProducerEntryView.flagValues s i) (k : CC.Cont) :
    ∃ context : Arm64CiliumCallerLinkedContextStack.Reached m abi ctx ctxOfs results resultOffsets k,
    ∃ tailLocals : Arm64CiliumCallerHeaderTailValues.Storage m,∃ header : Arm64CiliumCallerHeaderSource.Header m,∃ sources : Arm64CiliumCallerHeaderSource.Sources m,∃ updates : Arm64CiliumCallerContextGPR.Storage m,∃ resource : Arm64CiliumCallerABIBase.Storage m,∃ helper : Arm64CiliumCallerHelperSetup.Storage m,∃ scalars : Arm64CiliumCallerEntryScalars.Locals m,∃ stackTags : StackTagLocal m,∃ lr : LRLocal m,∃ words : Table false m,∃ tags : Table true m,
    ∃ wordCells : Cells false m,∃ tagCells : Cells true m,∃ locals : Locals m,
    ∃ traceGPR traceFlags traceVectors beforeInstruction entryTemps,
    ∃ spResult : Arm64CiliumCallerSPWriteMemory.Store (before := beforeInstruction) header sources scalars,
      CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m)
        (CC.Eapp (CC.Eapp (CC.Eapp (CC.Eapp context.traceFirst context.traceSecond) traceGPR) traceFlags) traceVectors)
        (.Callstate Arm64OriginCache.inputFunction [.Vint (3#32)]
          (Arm64CiliumCallerLinkedReturnSuffix.continuation wordCells tagCells
            (Arm64CiliumCallerLinkedEntrySPPrefix.resultEnv entryTemps) k) spResult.after) ∧
      entryTemps.get _i = some (.Vint (32#32)) ∧
      (∀ id,id ≠ _i → entryTemps.get id = ((Arm64CiliumCallerVectorSequence.finalTemps vectorInputs 0 64
            (Arm64CiliumCallerFlagSequence.finalTemps flagInputs 0 4
            (finalTemps inputs 0 31 (Arm64CiliumCallerGPREntry.contextTemps ctx ctxOfs results resultOffsets))))).get id) ∧
      Arm64CiliumCallerVectorPointerLoopSequence.Initialized header vectors beforeInstruction 32 ∧
      Arm64CiliumCallerHeaderTailSequence.Initialized header tailLocals beforeInstruction 16 ∧
      Arm64CiliumCallerHeaderSequence.Initialized header sources beforeInstruction 12 ∧
      CC.Mem.load .Mint64 beforeInstruction resource.block 0 = some (.Vptr abi.block 0) ∧
      CC.Mem.load .Mint64 beforeInstruction helper.block 0 = some (.Vptr ctx ctxOfs) ∧
      (∀ i : Fin 2,CC.Mem.load (Arm64CiliumCallerEntryScalars.chunk i) beforeInstruction (scalars.block i) 0 =
        some (Arm64CiliumCallerEntryScalars.value i)) ∧
      (∀ i : Fin 8,CC.Mem.load .Mint8unsigned beforeInstruction stackTags.block (i.val : Int) = some (.Vint 0)) ∧
      Arm64CiliumCallerVectorSequence.Initialized vectors beforeInstruction vectorInputs 64 ∧
      CC.Mem.load .Mint64 beforeInstruction lr.block 0 = some (.Vlong (0#64)) ∧
      Arm64CiliumCallerFlagSequence.Initialized m beforeInstruction flagInputs 4 ∧
      CurrentGPR m beforeInstruction ctx ctxOfs inputs ∧
      (∀ i,CC.Mem.load .Mint64 beforeInstruction words.block (8*(i.val : Int)) =
        some (.Vptr (wordCells.block i) 0)) ∧
      (∀ i,CC.Mem.load .Mint64 beforeInstruction tags.block (8*(i.val : Int)) =
        some (.Vptr (tagCells.block i) 0)) ∧
      Nonempty (Arm64CiliumCallerLinkedInitializers.Initialized false m beforeInstruction words (lastCell false wordCells)) ∧
      Nonempty (Arm64CiliumCallerLinkedInitializers.Initialized true m beforeInstruction tags (lastCell true tagCells)) ∧
      CC.Mem.load .Mint64 beforeInstruction abi.block 0 = some (.Vptr (results false) (resultOffsets false)) ∧
      CC.Mem.load .Mint64 beforeInstruction abi.block 8 = some (.Vptr (results true) (resultOffsets true)) ∧
      (∀ i,CC.Mem.load .Mint32 beforeInstruction abi.block (Arm64CiliumCallerCB.offset i) = some (.Vint (0#32))) ∧
      (∀ i,CC.Mem.load (Arm64CiliumCallerDefaults.chunk i) beforeInstruction (locals.block i) 0 =
        some (defaultValue ctx ctxOfs abi.block i)) ∧
      Reads beforeInstruction header.block ctx ctxOfs inputs flagInputs vectorInputs ∧
      Arm64Registers.Represents addresses origins (fun i => i.val) beforeInstruction.nextblock beforeInstruction (.Vptr header.block 0) s ∧
      Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val) beforeInstruction.nextblock beforeInstruction (.Vptr header.block 0) s ∧
      tailLocals.block 0 = context.resource.block 0 ∧
      (∀ c o,CC.Mem.load c beforeInstruction (context.resource.block 0) o =
        CC.Mem.load c context.suppliedSecond (context.resource.block 0) o) ∧
      CC.Mem.rangePerm beforeInstruction (context.resource.block 0) 0 32 .Cur .Freeable = true ∧
      (CC.Mem.load .Mint64 beforeInstruction header.block 608 = some (.Vptr (tailLocals.block 0) 0) ∧
        CC.Mem.load .Mint64 beforeInstruction header.block 616 = some (.Vptr (tailLocals.block 0) 0) ∧
        CC.Mem.load .Mint32 beforeInstruction header.block 656 = some (.Vint (32#32)) ∧
        CC.Mem.load .Mint64 beforeInstruction header.block 672 = some (.Vlong (32#64))) ∧
      (∀ native : Reference.Memory,
        Arm64CiliumCallerNativeMemory.Region context.suppliedSecond native
          (context.resource.block 0) 0 (origins.stack - (32#64)) 32 →
        Arm64CiliumCallerNativeMemory.Region beforeInstruction native
          (tailLocals.block 0) 0 (origins.stack - (32#64)) 32) ∧
      FrameBelow m.nextblock m beforeInstruction ∧ beforeInstruction.access = (allocation m).2.access ∧
      beforeInstruction.nextblock = (allocation m).2.nextblock ∧
      Arm64EntryMemory.borrowed spResult.after.nextblock .Mint64 spResult.after (.Vptr header.block 0)
        Arm64Program._sp = some (.Vlong Arm64CiliumCallerSPPreindex.delta) ∧
      (∀ c o,CC.Mem.load c spResult.after (context.resource.block 0) o =
        CC.Mem.load c context.suppliedSecond (context.resource.block 0) o) ∧
      CC.Mem.rangePerm spResult.after (context.resource.block 0) 0 32 .Cur .Freeable = true ∧
      (CC.Mem.load .Mint64 spResult.after header.block 608 = some (.Vptr (tailLocals.block 0) 0) ∧
        CC.Mem.load .Mint64 spResult.after header.block 616 = some (.Vptr (tailLocals.block 0) 0) ∧
        CC.Mem.load .Mint32 spResult.after header.block 656 = some (.Vint (32#32)) ∧
        CC.Mem.load .Mint64 spResult.after header.block 672 = some (.Vlong (32#64))) ∧
      (∀ native : Reference.Memory,
        Arm64CiliumCallerNativeMemory.Region context.suppliedSecond native
          (context.resource.block 0) 0 (origins.stack - (32#64)) 32 →
        Arm64CiliumCallerNativeMemory.Region spResult.after native
          (tailLocals.block 0) 0 (origins.stack - (32#64)) 32) ∧
      FrameBelow m.nextblock m spResult.after ∧
      spResult.after.access = (allocation m).2.access ∧
      spResult.after.nextblock = (allocation m).2.nextblock ∧
      Arm64EntryMemory.gpr spResult.after.nextblock spResult.after (.Vptr header.block 0) 30 =
        some (.Vlong (0#64),.Vint (10#32)) ∧
      CC.Mem.load .Mint8unsigned spResult.after (locals.block 5) 0 = some (.Vint (0#32)) := by
  obtain ⟨context,tailLocals,header,sources,updates,resource,helper,scalars,stackTags,lr,words,tags,wordCells,tagCells,locals,
      traceGPR,traceFlags,traceVectors,beforeInstruction,entryTemps,spResult,run,finalIndex,temps,
      vectorPointers,tailReads,headerReads,baseRead,helperRead,scalarReads,stackReads,vectorReads,
      lrRead,flags,gprs,wordReads,tagReads,wordEntry,tagEntry,dataRead,endRead,cbReads,defaultReads,
      reads,registers,codeRegisters,sameStack,privateStackReads,privateStackPerm,headerStack,privateRegion,frame,access,next,
      spRead,postLoads,postPerm,postHeader,postRegion,postFrame,postAccess,postNext⟩ :=
    Arm64CiliumCallerLinkedStackSPEntry.entry m abi ctx ctxOfs results resultOffsets contextInputs inputs outcomes
      flagInputs flagOutcomes vectors vectorInputs vectorOutcomes labels addresses origins contextAddress binding s
      gprMatch spMatch vectorMatch flagMatch k
  have zero := defaultReads 5
  change CC.Mem.load .Mint8unsigned beforeInstruction (locals.block 5) 0 = some (.Vint (0#32)) at zero
  have suffix := Arm64CiliumCallerLinkedReturnSuffix.resume spResult words tags wordCells tagCells
    ctx ctxOfs inputs wordReads tagReads gprs locals zero
    (Arm64CiliumCallerLinkedEntrySPPrefix.resultEnv entryTemps) k
  have r30 := Arm64CiliumCallerSPGPRFrame.r30_readback spResult words tags wordCells tagCells
    ctx ctxOfs inputs wordReads tagReads gprs
  have valid := Arm64CiliumCallerReturnProvider.valid_frame spResult locals zero
  refine ⟨context,tailLocals,header,sources,updates,resource,helper,scalars,stackTags,lr,words,tags,wordCells,tagCells,locals,
    traceGPR,traceFlags,traceVectors,beforeInstruction,entryTemps,spResult,?_,finalIndex,temps,
    vectorPointers,tailReads,headerReads,baseRead,helperRead,scalarReads,stackReads,vectorReads,
    lrRead,flags,gprs,wordReads,tagReads,wordEntry,tagEntry,dataRead,endRead,cbReads,defaultReads,
    reads,registers,codeRegisters,sameStack,privateStackReads,privateStackPerm,headerStack,privateRegion,frame,access,next,
    spRead,postLoads,postPerm,postHeader,postRegion,postFrame,postAccess,postNext,r30,valid⟩
  simpa only [CC.Eapp,CC.E0,List.append_nil] using star_trans run suffix.sound

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackReturnEntry
