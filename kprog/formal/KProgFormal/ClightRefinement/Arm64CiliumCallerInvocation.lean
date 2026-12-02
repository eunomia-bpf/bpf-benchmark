import KProgFormal.ClightRefinement.Arm64CiliumCallerCodeRegisters

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerInvocation
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation LRLocal)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerContext (ABI)
open Arm64CiliumCallerLinkedGPRSequence (Outcomes)
open Arm64CiliumCallerVectorSource (Storage)
open Arm64CiliumCallerReaderEntry (Reads)

/-- One execution of the complete linked caller allocates and initializes its
actual entry representation. Explicit invocation matching binds all architectural
registers and provenance to the consumer readbacks from that same execution. -/
theorem entry (m : CC.Mem) (abi : ABI m) (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (results : Bool → CC.Block) (resultOffsets : Bool → CC.Integers.Ptrofs)
    (contextInputs : Arm64CiliumCallerLinkedContextPrefix.Inputs abi ctx ctxOfs results resultOffsets)
    (inputs : Fin 30 → BitVec 64) (outcomes : Outcomes m inputs)
    (flagInputs : Fin 4 → BitVec 64)
    (flagOutcomes : Arm64CiliumCallerLinkedFlagSequence.Outcomes m flagInputs)
    (vectors : Storage m) (vectorInputs : Fin 64 → BitVec 64)
    (vectorOutcomes : Arm64CiliumCallerLinkedVectorSequence.Outcomes vectors vectorInputs) (k : CC.Cont)
    (labels : Arm64CodeRegisters.Labels) (addresses : Arm64Registers.PointerOrigins)
    (origins : Reference.Provenance.AArch64.Origins) (contextAddress : BitVec 64)
    (binding : addresses ctx = some contextAddress) (native : Reference.AArch64.State)
    (gprMatch : ∀ i,Reference.AArch64.gpr native i = Reference.Provenance.AArch64.materialize
      origins (Arm64CiliumCallerNativeRegisters.rawWord contextAddress ctxOfs inputs i)
        (Arm64CiliumCallerNativeRegisters.tag i))
    (spMatch : Reference.AArch64.sp native = origins.stack)
    (vectorMatch : ∀ high i,vectorInputs (Arm64CiliumCallerVectorView.inputIndex high i) =
      Arm64ProducerVectorView.vectorHalf native high i)
    (flagMatch : ∀ i,CC.Val.Vint (Arm64Producer.flagWord (flagInputs i)) =
      Arm64ProducerEntryView.flagValues native i) :
    ∃ entryBlock finalMem finalLe trace,
      CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m) trace
        (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 finalLe finalMem) ∧
      Reads finalMem entryBlock ctx ctxOfs inputs flagInputs vectorInputs ∧
      Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
        finalMem.nextblock finalMem (.Vptr entryBlock 0) native ∧
      FrameBelow m.nextblock m finalMem ∧
      finalMem.access = (allocation m).2.access ∧ finalMem.nextblock = (allocation m).2.nextblock := by
  obtain ⟨tailLocals,header,sources,updates,resource,helper,scalars,stackTags,lr,words,tags,wordCells,tagCells,locals,
      traceFirst,traceSecond,traceGPR,traceFlags,traceVectors,finalMem,finalLe,run,finalIndex,temps,
      vectorPointers,tailReads,headerReads,baseRead,helperRead,scalarReads,stackReads,vectorReads,
      lrRead,flags,gprs,wordReads,tagReads,wordEntry,tagEntry,dataRead,endRead,cbReads,defaultReads,
      reads,frame,access,next⟩ :=
    Arm64CiliumCallerLinkedReaderEntry.entry m abi ctx ctxOfs results resultOffsets contextInputs inputs outcomes
      flagInputs flagOutcomes vectors vectorInputs vectorOutcomes k
  exact ⟨header.block,finalMem,finalLe,_,run,reads,
    Arm64CiliumCallerCodeRegisters.registers reads labels addresses origins contextAddress
      binding native gprMatch spMatch vectorMatch flagMatch,frame,access,next⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerInvocation
