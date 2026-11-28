import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedContextStack
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedGPREntry

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackGPREntry
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerContext (ABI)
open Arm64CiliumCallerHeaderTailValues (Storage localName localType)
open Arm64CiliumCallerDefaults (Locals)
open Arm64CiliumCallerGPRFrames (localRead Initialized)
open Arm64CiliumCallerGPRSequence (finalTemps Outside)
open Arm64CiliumCallerGPREntry (contextTemps abi_frame defaults_frame)

/-- Equal-length internal executions have the same endpoint. This uses only
the existing internal-step determinism, without external-call determinism. -/
private theorem same_length {n : Nat} {s a b : CC.State}
    (first : InternalRun ge n s a) (second : InternalRun ge n s b) : a = b := by
  induction first generalizing b with
  | refl _ => cases second;rfl
  | step hs step rest ih =>
    cases second with
    | step _ other tail =>
      have same := (internal_step_unique hs step other).2
      cases same
      exact ih tail

private theorem stack_default_names :
    ∀ i : Fin 9,localName 0 ≠ Arm64CiliumCallerDefaults.name i := by decide +kernel

private theorem defaults_stack_rows {m before : CC.Mem} (resource : Storage m)
    (locals : Locals m) (rows : List (Fin 9))
    (access : before.access = (allocation m).2.access)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) :
    ∃ after,
      InternalRun ge (3*rows.length)
        (.State procedure (rows.foldr (fun i next =>
          .Ssequence (Arm64CiliumCallerDefaults.row i) next) rest)
          k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le after) ∧
      (∀ c o,CC.Mem.load c after (resource.block 0) o =
        CC.Mem.load c before (resource.block 0) o) ∧ after.access = before.access := by
  induction rows generalizing before with
  | nil => exact ⟨before,.refl _,fun _ _ => rfl,rfl⟩
  | cons head tail ih =>
    let next := tail.foldr (fun i next =>
      .Ssequence (Arm64CiliumCallerDefaults.row i) next) rest
    obtain ⟨middle,headRun,_,_,other,_,headAccess,_⟩ :=
      Arm64CiliumCallerLinkedDefaults.store_row locals head access le (.Kseq next k)
    have separate : resource.block 0 ≠ locals.block head :=
      (allocated_local_storage (Arm64CiliumCallerLink.allocated m)).2
        _ _ _ _ (resource.binding 0) (locals.binding head) (stack_default_names head)
    have first : InternalRun ge 3
        (.State procedure (.Ssequence (Arm64CiliumCallerDefaults.row head) next)
          k (allocation m).1 le before)
        (.State procedure next k (allocation m).1 le middle) :=
      .step trivial (CC.doStep_sound _ _ _ _ rfl)
        (headRun.trans (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))
    obtain ⟨after,tailRun,tailReads,tailAccess⟩ := ih (headAccess.trans access)
    refine ⟨after,?_,fun c o => (tailReads c o).trans
      (other (resource.block 0) separate c o),tailAccess.trans headAccess⟩
    simpa only [List.foldr_cons,List.length_cons,Nat.mul_add,Nat.mul_one,Nat.add_comm,next]
      using first.trans tailRun

/-- The original defaults run, including all its readback witnesses, preserves
the private stack. A framing run is identified with it by internal determinism. -/
theorem defaults_stack_frame {m before after : CC.Mem} (resource : Storage m)
    (locals : Locals m) (access : before.access = (allocation m).2.access)
    (le : CC.TempEnv) (k : CC.Cont)
    (run : InternalRun ge 27
      (.State procedure Arm64CiliumCallerCB.after k (allocation m).1 le before)
      (.State procedure Arm64CiliumCallerDefaults.after k (allocation m).1 le after)) :
    ∀ c o,CC.Mem.load c after (resource.block 0) o =
      CC.Mem.load c before (resource.block 0) o := by
  obtain ⟨other,framing,reads,_⟩ := defaults_stack_rows resource locals
    (List.finRange 9) access le k Arm64CiliumCallerDefaults.after
  have framingRun : InternalRun ge 27
      (.State procedure Arm64CiliumCallerCB.after k (allocation m).1 le before)
      (.State procedure Arm64CiliumCallerDefaults.after k (allocation m).1 le other) := by
    rw [Arm64CiliumCallerDefaults.source,List.foldr_map]
    simpa only [List.length_finRange] using framing
  have agreement := same_length run framingRun
  have heaps : after = other := by injection agreement
  simpa only [heaps] using reads

private theorem stack_outside : Outside ___a64_stack := by
  unfold Outside
  decide +kernel

/-- Execute the same two context calls, five CB stores, nine defaults and
31 GPR initializers. The stack snapshot is the actual second supplied heap;
later kind6 outcomes retain the existing explicit local-frame contract. -/
theorem entry (m : CC.Mem) (abi : ABI m) (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (results : Bool → CC.Block) (resultOffsets : Bool → CC.Integers.Ptrofs)
    (contextInputs : Arm64CiliumCallerLinkedContextPrefix.Inputs abi ctx ctxOfs results resultOffsets)
    (words : Fin 30 → BitVec 64) (outcomes : Arm64CiliumCallerLinkedGPRSequence.Outcomes m words)
    (k : CC.Cont) :
    ∃ context : Arm64CiliumCallerLinkedContextStack.Reached m abi ctx ctxOfs results resultOffsets k,
    ∃ locals : Locals m,∃ traceGPR finalMem,
      CC.Star (CC.Step2 ge)
        (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m)
        (CC.Eapp (CC.Eapp context.traceFirst context.traceSecond) traceGPR)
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
      (∀ c o,CC.Mem.load c finalMem (context.resource.block 0) o =
        CC.Mem.load c context.suppliedSecond (context.resource.block 0) o) ∧
      CC.Mem.rangePerm finalMem (context.resource.block 0) 0 32 .Cur .Freeable = true ∧
      FrameBelow m.nextblock m finalMem ∧ finalMem.access = (allocation m).2.access ∧
      finalMem.nextblock = (allocation m).2.nextblock := by
  obtain ⟨context⟩ := Arm64CiliumCallerLinkedContextStack.entry m abi ctx ctxOfs
    results resultOffsets contextInputs k
  obtain ⟨locals⟩ := Arm64CiliumCallerDefaults.local_storage m
  let temps := contextTemps ctx ctxOfs results resultOffsets
  obtain ⟨afterCB,cbRun,cbReads,cbBlocks,cbLow,cbFrame,cbAccess,cbNext⟩ :=
    Arm64CiliumCallerLinkedCB.execute abi context.access temps k
  obtain ⟨beforeGPR,defaultRun,defaultReads,defaultABI,defaultFrame,defaultAccess,defaultNext⟩ :=
    Arm64CiliumCallerLinkedDefaults.execute abi locals (cbAccess.trans context.access) temps k
  have defaultStack := defaults_stack_frame context.resource locals
    (cbAccess.trans context.access) temps k defaultRun
  obtain ⟨traceGPR,finalMem,gprRun,initialized,lastAccess,lastNext,lastFrame,localFrames⟩ :=
    Arm64CiliumCallerLinkedGPRSequence.execute words outcomes
      (defaultAccess.trans (cbAccess.trans context.access)) temps k
  have abiReads := abi_frame abi localFrames
  have defaultReadsFrame := defaults_frame locals localFrames
  have stackBinding : (allocation m).1.get ___a64_stack =
      some (context.resource.block 0,localType 0) := context.resource.binding 0
  have stackGPR : ∀ c o,CC.Mem.load c finalMem (context.resource.block 0) o =
      CC.Mem.load c beforeGPR (context.resource.block 0) o := by
    intro c o
    simpa only [localRead,stackBinding,Option.bind_some] using
      localFrames ___a64_stack stack_outside c o
  have separate : context.resource.block 0 ≠ abi.block :=
    (allocated_local_storage (Arm64CiliumCallerLink.allocated m)).2
      _ _ _ _ (context.resource.binding 0) abi.binding
      (by decide : localName 0 ≠ ___a64_sim_abi)
  have access := lastAccess.trans (defaultAccess.trans (cbAccess.trans context.access))
  refine ⟨context,locals,traceGPR,finalMem,?_,initialized,
    (abiReads .Mint64 0).trans ((defaultABI .Mint64 0).trans
      ((cbLow .Mint64 0 (by decide)).trans context.dataRead)),
    (abiReads .Mint64 8).trans ((defaultABI .Mint64 8).trans
      ((cbLow .Mint64 8 (by decide)).trans context.endRead)),
    (fun i => (abiReads .Mint32 _).trans ((defaultABI .Mint32 _).trans (cbReads i))),
    (fun i => (defaultReadsFrame i).trans (defaultReads i)),
    (fun c o => (stackGPR c o).trans ((defaultStack c o).trans
      ((cbBlocks _ separate c o).trans (context.stackReads c o)))),
    Arm64CiliumCallerLinkedContextStack.stack_permissions context.resource access,
    ((context.frame.trans cbFrame).trans defaultFrame).trans lastFrame,access,
    lastNext.trans (defaultNext.trans (cbNext.trans context.frontier))⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil,temps,contextTemps] using
    star_trans context.run (star_trans cbRun.sound (star_trans defaultRun.sound gprRun))

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackGPREntry
