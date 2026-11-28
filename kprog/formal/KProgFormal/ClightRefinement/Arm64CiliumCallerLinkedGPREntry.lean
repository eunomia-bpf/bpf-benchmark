import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedGPRSequence
import KProgFormal.ClightRefinement.Arm64CiliumCallerGPREntry

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedGPREntry
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerContext (ABI)
open Arm64CiliumCallerDefaults (Locals)
open Arm64CiliumCallerGPRFrames (localRead Initialized)
open Arm64CiliumCallerGPRSequence (Outside finalTemps)
open Arm64CiliumCallerLinkedGPRSequence (Outcomes)
open Arm64CiliumCallerGPREntry (abi_frame defaults_frame contextTemps)

/-- SAME original FunctionEntry/context/CB/default execution,followed ONCE
by all31 actual GPR initializers. All observers use the SAME reached heap. -/
theorem entry (m : CC.Mem) (abi : ABI m) (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (results : Bool → CC.Block) (resultOffsets : Bool → CC.Integers.Ptrofs)
    (contextInputs : Arm64CiliumCallerLinkedContextPrefix.Inputs abi ctx ctxOfs results resultOffsets)
    (words : Fin 30 → BitVec 64) (outcomes : Outcomes m words) (k : CC.Cont) :
    ∃ locals : Locals m,∃ traceFirst traceSecond traceGPR finalMem,
      CC.Star (CC.Step2 ge)
        (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m)
        (CC.Eapp (CC.Eapp traceFirst traceSecond) traceGPR)
        (.State procedure Arm64CiliumCallerInitializers.start k (allocation m).1
          (finalTemps words 0 31 (contextTemps ctx ctxOfs results resultOffsets)) finalMem) ∧
      Initialized m finalMem words 31 ∧
      CC.Mem.load .Mint64 finalMem abi.block 0 =
        some (.Vptr (results false) (resultOffsets false)) ∧
      CC.Mem.load .Mint64 finalMem abi.block 8 =
        some (.Vptr (results true) (resultOffsets true)) ∧
      (∀ i,CC.Mem.load .Mint32 finalMem abi.block (Arm64CiliumCallerCB.offset i) =
        some (.Vint (0#32))) ∧
      (∀ i,CC.Mem.load (Arm64CiliumCallerDefaults.chunk i) finalMem (locals.block i) 0 =
        some (Arm64CiliumCallerDefaults.value i)) ∧
      FrameBelow m.nextblock m finalMem ∧ finalMem.access = (allocation m).2.access ∧
      finalMem.nextblock = (allocation m).2.nextblock := by
  obtain ⟨locals,traceFirst,traceSecond,beforeGPR,firstRun,dataRead,endRead,cbReads,
      defaultReads,firstFrame,firstAccess,firstNext⟩ :=
    Arm64CiliumCallerLinkedDefaults.entry m abi ctx ctxOfs results resultOffsets contextInputs k
  obtain ⟨traceGPR,finalMem,gprRun,initialized,lastAccess,lastNext,lastFrame,localFrames⟩ :=
    Arm64CiliumCallerLinkedGPRSequence.execute words outcomes firstAccess
      (contextTemps ctx ctxOfs results resultOffsets) k
  have abiReads := abi_frame abi localFrames
  have defaultFrame := defaults_frame locals localFrames
  refine ⟨locals,traceFirst,traceSecond,traceGPR,finalMem,?_,initialized,
    (abiReads .Mint64 0).trans dataRead,(abiReads .Mint64 8).trans endRead,
    (fun i => (abiReads .Mint32 (Arm64CiliumCallerCB.offset i)).trans (cbReads i)),
    (fun i => (defaultFrame i).trans (defaultReads i)),firstFrame.trans lastFrame,
    lastAccess.trans firstAccess,lastNext.trans firstNext⟩
  exact star_trans firstRun gprRun

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedGPREntry
