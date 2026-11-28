import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedContextPrefix
import KProgFormal.ClightRefinement.Arm64CiliumCallerHeaderTailValues

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedContextStack
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerContext (ABI effect next)
open Arm64CiliumCallerHeaderTailValues (Storage localName localType)

/-- The actual union local has 32 bytes. Permission comes from its original
allocation and the existing adapter access contract, independently of contents. -/
theorem stack_permissions {m heap : CC.Mem} (resource : Storage m)
    (access : heap.access = (allocation m).2.access) :
    CC.Mem.rangePerm heap (resource.block 0) 0 32 .Cur .Freeable = true := by
  have owned := ((allocated_local_storage (Arm64CiliumCallerLink.allocated m)).1
    _ _ (resource.binding 0)).2.2
  have size : CC.sizeof Arm64CiliumCallerLink.ge.genv_cenv (localType 0) = 32 := rfl
  rw [size] at owned
  apply CC.Mem.rangePerm_intro
  intro o lower upper
  simpa only [CC.Mem.perm,access] using
    CC.Mem.rangePerm_perm _ _ _ _ _ _ owned o lower upper

/-- These are the SAME two callback outcomes and ABI stores. The private stack
is observed after the second callback; no pre-callback byte is fabricated. -/
structure Reached (m : CC.Mem) (abi : ABI m) (ctx : CC.Block)
    (ctxOfs : CC.Integers.Ptrofs) (results : Bool → CC.Block)
    (resultOffsets : Bool → CC.Integers.Ptrofs) (k : CC.Cont) where
  resource : Storage m
  traceFirst : CC.Trace
  suppliedFirst : CC.Mem
  afterFirst : CC.Mem
  traceSecond : CC.Trace
  suppliedSecond : CC.Mem
  after : CC.Mem
  run : CC.Star (CC.Step2 ge)
    (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m)
    (CC.Eapp traceFirst traceSecond)
    (.State procedure (next true) k (allocation m).1
      (((Arm64CiliumCallerLink.initialTemps (.Vptr ctx ctxOfs)).set _t'1
        (.Vptr (results false) (resultOffsets false))).set _t'2
          (.Vptr (results true) (resultOffsets true))) after)
  callFirst : CC.externalCall effect ge.genv_genv.toSenv
    [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (0#32)] (allocation m).2
    traceFirst (.Vptr (results false) (resultOffsets false)) suppliedFirst
  storedFirst : CC.Mem.store .Mint64 suppliedFirst abi.block 0
    (.Vptr (results false) (resultOffsets false)) = some afterFirst
  callSecond : CC.externalCall effect ge.genv_genv.toSenv
    [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (4#32)] afterFirst
    traceSecond (.Vptr (results true) (resultOffsets true)) suppliedSecond
  storedSecond : CC.Mem.store .Mint64 suppliedSecond abi.block 8
    (.Vptr (results true) (resultOffsets true)) = some after
  dataRead : CC.Mem.load .Mint64 after abi.block 0 =
    some (.Vptr (results false) (resultOffsets false))
  endRead : CC.Mem.load .Mint64 after abi.block 8 =
    some (.Vptr (results true) (resultOffsets true))
  frame : FrameBelow m.nextblock m after
  access : after.access = (allocation m).2.access
  frontier : after.nextblock = (allocation m).2.nextblock
  stackReads : ∀ c o,CC.Mem.load c after (resource.block 0) o =
    CC.Mem.load c suppliedSecond (resource.block 0) o
  stackPerm : CC.Mem.rangePerm after (resource.block 0) 0 32 .Cur .Freeable = true

/-- Retain the actual reached stack contents and permissions without adding
an adapter frame premise. Both original external calls execute exactly once. -/
theorem entry (m : CC.Mem) (abi : ABI m) (ctx : CC.Block)
    (ctxOfs : CC.Integers.Ptrofs) (results : Bool → CC.Block)
    (resultOffsets : Bool → CC.Integers.Ptrofs)
    (inputs : Arm64CiliumCallerLinkedContextPrefix.Inputs abi ctx ctxOfs results resultOffsets)
    (k : CC.Cont) : Nonempty (Reached m abi ctx ctxOfs results resultOffsets k) := by
  obtain ⟨resource⟩ := Arm64CiliumCallerHeaderTailValues.storage m
  obtain ⟨traceFirst,suppliedFirst,afterFirst,traceSecond,suppliedSecond,after,
      run,callFirst,storedFirst,callSecond,storedSecond,dataRead,endRead,frame,access,frontier⟩ :=
    Arm64CiliumCallerLinkedContextPrefix.execute m abi ctx ctxOfs results resultOffsets inputs k
  have separate : resource.block 0 ≠ abi.block := by
    apply (allocated_local_storage (Arm64CiliumCallerLink.allocated m)).2
      _ _ _ _ (resource.binding 0) abi.binding
    exact (by decide : localName 0 ≠ ___a64_sim_abi)
  exact ⟨⟨resource,traceFirst,suppliedFirst,afterFirst,traceSecond,suppliedSecond,after,
    run,callFirst,storedFirst,callSecond,storedSecond,dataRead,endRead,frame,access,frontier,
    (fun c o => CC.Mem.load_store_other storedSecond c (resource.block 0) o (.inl separate)),
    stack_permissions resource access⟩⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedContextStack
