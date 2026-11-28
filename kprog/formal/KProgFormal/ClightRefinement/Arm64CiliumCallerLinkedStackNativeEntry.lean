import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeStackMemory
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeRegisters

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackNativeEntry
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

/-- SAME actual linked entry, retained resources and derived native register relation.
Only precise invocation bindings are premises; no whole-state relation is assumed. -/
theorem entry (m : CC.Mem) (abi : ABI m) (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (results : Bool → CC.Block) (resultOffsets : Bool → CC.Integers.Ptrofs)
    (contextInputs : Arm64CiliumCallerLinkedContextPrefix.Inputs abi ctx ctxOfs results resultOffsets)
    (inputs : Fin 30 → BitVec 64) (outcomes : Outcomes m inputs)
    (flagInputs : Fin 4 → BitVec 64)
    (flagOutcomes : Arm64CiliumCallerLinkedFlagSequence.Outcomes m flagInputs)
    (vectors : Storage m) (vectorInputs : Fin 64 → BitVec 64)
    (vectorOutcomes : Arm64CiliumCallerLinkedVectorSequence.Outcomes vectors vectorInputs)
    (addresses : Arm64Registers.PointerOrigins)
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
    ∃ traceGPR traceFlags traceVectors finalMem finalLe,
      CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m)
        (CC.Eapp (CC.Eapp (CC.Eapp (CC.Eapp context.traceFirst context.traceSecond) traceGPR) traceFlags) traceVectors)
        (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 finalLe finalMem) ∧
      finalLe.get _i = some (.Vint (32#32)) ∧
      (∀ id,id ≠ _i → finalLe.get id = ((Arm64CiliumCallerVectorSequence.finalTemps vectorInputs 0 64
            (Arm64CiliumCallerFlagSequence.finalTemps flagInputs 0 4
            (finalTemps inputs 0 31 (Arm64CiliumCallerGPREntry.contextTemps ctx ctxOfs results resultOffsets))))).get id) ∧
      Arm64CiliumCallerVectorPointerLoopSequence.Initialized header vectors finalMem 32 ∧
      Arm64CiliumCallerHeaderTailSequence.Initialized header tailLocals finalMem 16 ∧
      Arm64CiliumCallerHeaderSequence.Initialized header sources finalMem 12 ∧
      CC.Mem.load .Mint64 finalMem resource.block 0 = some (.Vptr abi.block 0) ∧
      CC.Mem.load .Mint64 finalMem helper.block 0 = some (.Vptr ctx ctxOfs) ∧
      (∀ i : Fin 2,CC.Mem.load (Arm64CiliumCallerEntryScalars.chunk i) finalMem (scalars.block i) 0 =
        some (Arm64CiliumCallerEntryScalars.value i)) ∧
      (∀ i : Fin 8,CC.Mem.load .Mint8unsigned finalMem stackTags.block (i.val : Int) = some (.Vint 0)) ∧
      Arm64CiliumCallerVectorSequence.Initialized vectors finalMem vectorInputs 64 ∧
      CC.Mem.load .Mint64 finalMem lr.block 0 = some (.Vlong (0#64)) ∧
      Arm64CiliumCallerFlagSequence.Initialized m finalMem flagInputs 4 ∧
      CurrentGPR m finalMem ctx ctxOfs inputs ∧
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
      Reads finalMem header.block ctx ctxOfs inputs flagInputs vectorInputs ∧
      Arm64Registers.Represents addresses origins (fun i => i.val) finalMem.nextblock finalMem (.Vptr header.block 0) s ∧
      tailLocals.block 0 = context.resource.block 0 ∧
      (∀ c o,CC.Mem.load c finalMem (context.resource.block 0) o =
        CC.Mem.load c context.suppliedSecond (context.resource.block 0) o) ∧
      CC.Mem.rangePerm finalMem (context.resource.block 0) 0 32 .Cur .Freeable = true ∧
      (CC.Mem.load .Mint64 finalMem header.block 608 = some (.Vptr (tailLocals.block 0) 0) ∧
        CC.Mem.load .Mint64 finalMem header.block 616 = some (.Vptr (tailLocals.block 0) 0) ∧
        CC.Mem.load .Mint32 finalMem header.block 656 = some (.Vint (32#32)) ∧
        CC.Mem.load .Mint64 finalMem header.block 672 = some (.Vlong (32#64))) ∧
      (∀ native : Reference.Memory,
        Arm64CiliumCallerNativeMemory.Region context.suppliedSecond native
          (context.resource.block 0) 0 (origins.stack - (32#64)) 32 →
        Arm64CiliumCallerNativeMemory.Region finalMem native
          (tailLocals.block 0) 0 (origins.stack - (32#64)) 32) ∧
      FrameBelow m.nextblock m finalMem ∧ finalMem.access = (allocation m).2.access ∧
      finalMem.nextblock = (allocation m).2.nextblock := by
  obtain ⟨context,tailLocals,header,sources,updates,resource,helper,scalars,stackTags,lr,words,tags,wordCells,tagCells,locals,
      traceGPR,traceFlags,traceVectors,finalMem,finalLe,run,finalIndex,temps,
      vectorPointers,tailReads,headerReads,baseRead,helperRead,scalarReads,stackReads,vectorReads,
      lrRead,flags,gprs,wordReads,tagReads,wordEntry,tagEntry,dataRead,endRead,cbReads,defaultReads,
      reads,sameStack,privateStackReads,privateStackPerm,frame,access,next⟩ :=
    Arm64CiliumCallerLinkedStackReaderEntry.entry m abi ctx ctxOfs results resultOffsets contextInputs inputs outcomes
      flagInputs flagOutcomes vectors vectorInputs vectorOutcomes k
  have registers := Arm64CiliumCallerNativeRegisters.registers reads addresses origins
    contextAddress binding s gprMatch spMatch vectorMatch flagMatch
  have headerStack := Arm64CiliumCallerNativeStackMemory.header_stack header tailLocals tailReads
  have suppliedAccess : finalMem.access = context.suppliedSecond.access :=
    access.trans (context.access.symm.trans (CC.Mem.store_access context.storedSecond))
  have privateRegion : ∀ native : Reference.Memory,
      Arm64CiliumCallerNativeMemory.Region context.suppliedSecond native
        (context.resource.block 0) 0 (origins.stack - (32#64)) 32 →
      Arm64CiliumCallerNativeMemory.Region finalMem native
        (tailLocals.block 0) 0 (origins.stack - (32#64)) 32 := by
    intro native prior
    rw [sameStack]
    exact Arm64CiliumCallerNativeStackMemory.transport (context.resource.block 0)
      suppliedAccess privateStackReads native 0 (origins.stack - (32#64)) 32 prior
  exact ⟨context,tailLocals,header,sources,updates,resource,helper,scalars,stackTags,lr,words,tags,wordCells,tagCells,locals,
    traceGPR,traceFlags,traceVectors,finalMem,finalLe,run,finalIndex,temps,
    vectorPointers,tailReads,headerReads,baseRead,helperRead,scalarReads,stackReads,vectorReads,
    lrRead,flags,gprs,wordReads,tagReads,wordEntry,tagEntry,dataRead,endRead,cbReads,defaultReads,
    reads,registers,sameStack,privateStackReads,privateStackPerm,headerStack,privateRegion,frame,access,next⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackNativeEntry
