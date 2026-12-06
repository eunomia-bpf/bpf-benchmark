import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondDataPrefix

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondDataEntry
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

/-- The actual original second-width call supplied width1 before the external
call. All return/fault assignment temporaries preserve that caller value for
BOTH answers; no property of the returned source heap is needed. -/
theorem provider_width (le : CC.TempEnv) (cell word target : CC.Block) :
    (Arm64CiliumCallerConfigByteSecondExit.resultEnv le cell word target).get ___a64_l_width__5 =
      some (.Vint (1#32)) ∧
    (Arm64CiliumCallerConfigByteSecondExit.resultEnv le cell word target).get ___a64_load_fault__1 =
      some (.Vint (0#32)) := by
  constructor <;> simp (disch := decide +kernel) only [Arm64CiliumCallerConfigByteSecondExit.resultEnv,
    Arm64CiliumCallerConfigByteSecondInput.resultEnv,Arm64CiliumCallerConfigByteSecondFault.resultEnv,
    Arm64CiliumCallerConfigByteSecondTag.resultEnv,Arm64CiliumCallerConfigByteSecondWidth.resultEnv,
    CC.PTree.gss,CC.PTree.gso] <;> rfl

private theorem cached_source (k : CC.Cont) :
    Arm64CiliumCallerConfigByteSecondDataPrefix.tag = Arm64CiliumCallerConfigByteSecondDataRoute.tag ∧
    Arm64CiliumCallerConfigByteSecondDataPrefix.continuation k =
      .Kseq Arm64CiliumCallerConfigByteSecondDataRoute.tail (Arm64CiliumCallerConfigByteSecondTagPrefix.afterRead k) := ⟨rfl,rfl⟩

/-- Execute the real post-provider guards/preupdate/offset and current borrowed
tag/source selection on the SAME arbitrary reached heap. The actual reached
environment supplies tag6/source3/offset0 and preserves live width5 for the
following byte-copy proof. No selected branch, return value or completed Run
is supplied. The caller still establishes current table/tag loads after FFI. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (.Vptr cell 0))
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint 6))
    (xdpBlock abiBlock : CC.Block) (xdp abi : BitVec 8)
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdpBlock,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned memory xdpBlock 0 = some (.Vint (xdp.setWidth 32)))
    (abiBinding : e.get ___a64_sim_abi_kind = some (abiBlock,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned memory abiBlock 0 = some (.Vint (abi.setWidth 32))) :
    ∃ count reached, InternalRun ge count
      (.State procedure Arm64CiliumCallerConfigByteSecondExit.data k e le memory)
      (.State procedure Arm64CiliumCallerConfigByteSecondDataTag.rest
        (Arm64CiliumCallerConfigByteSecondDataTag.continuation
          (Arm64CiliumCallerConfigByteSecondTagPrefix.afterRead k)) e reached memory) ∧
      reached.get ___a64_memory_tag__3 = some (.Vint 6) ∧
      reached.get ___a64_memory_source__3 = some (.Vint 3) ∧
      reached.get ___a64_memory_off__3 = some (.Vlong 0) ∧
      reached.get ___a64_l_width__5 = le.get ___a64_l_width__5 ∧
      reached.get ___a64_load_fault__1 = le.get ___a64_load_fault__1 := by
  obtain ⟨count,middle,«prefix»,zero,live,fault⟩ :=
    Arm64CiliumCallerConfigByteSecondDataPrefix.execute e le memory k
  rw [(cached_source k).1,(cached_source k).2] at «prefix»
  have selected := Arm64CiliumCallerConfigByteSecondDataTag.execute e memory table cell binding slot stored
    xdpBlock abiBlock xdp abi xdpBinding xdpRead abiBinding abiRead middle
    (Arm64CiliumCallerConfigByteSecondTagPrefix.afterRead k)
  let reached := Arm64CiliumCallerConfigByteSecondDataTag.resultEnv
    (Arm64CiliumCallerConfigByteSecondDataTag.guardEnv
      (Arm64CiliumCallerConfigByteSecondDataTag.tagEnv middle cell) xdp abi)
  refine ⟨_,reached,«prefix».trans selected,?_,?_,?_,?_,?_⟩
  · simp (disch := decide +kernel) only [reached,Arm64CiliumCallerConfigByteSecondDataTag.resultEnv,
      Arm64CiliumCallerConfigByteSecondDataTag.tagEnv,Arm64CiliumCallerConfigByteSecondDataTag.guardEnv,CC.PTree.gss,CC.PTree.gso]
  · exact Arm64CiliumCallerConfigByteSecondDataTag.value _
  · simp (disch := decide +kernel) only [reached,Arm64CiliumCallerConfigByteSecondDataTag.resultEnv,
      Arm64CiliumCallerConfigByteSecondDataTag.tagEnv,Arm64CiliumCallerConfigByteSecondDataTag.guardEnv,CC.PTree.gso]
    exact zero
  · simp (disch := decide +kernel) only [reached,Arm64CiliumCallerConfigByteSecondDataTag.resultEnv,
      Arm64CiliumCallerConfigByteSecondDataTag.tagEnv,Arm64CiliumCallerConfigByteSecondDataTag.guardEnv,CC.PTree.gso]
    exact live
  · simp (disch := decide +kernel) only [reached,Arm64CiliumCallerConfigByteSecondDataTag.resultEnv,
      Arm64CiliumCallerConfigByteSecondDataTag.tagEnv,Arm64CiliumCallerConfigByteSecondDataTag.guardEnv,CC.PTree.gso]
    exact fault

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondDataEntry
