import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeMemory
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedStackReaderEntry

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeStackMemory
open Arm64CiliumCallerNativeMemory (Region)

/-- Unlike an old-block frame, observed loads and the access map also apply
to a newly allocated private stack. They preserve the original byte binding,
including undefined bytes, without assuming a final native-memory relation. -/
theorem transport {before after : CC.Mem} (block : CC.Block)
    (access : after.access = before.access)
    (loads : ∀ c o,CC.Mem.load c after block o = CC.Mem.load c before block o)
    (native : Reference.Memory) (offset : Int) (origin : BitVec 64) (size : Nat)
    (prior : Region before native block offset origin size) :
    Region after native block offset origin size := by
  refine ⟨?_,?_,?_⟩
  · intro i
    simpa only [CC.Mem.perm,access] using prior.readable i
  · intro i
    simpa only [CC.Mem.perm,access] using prior.writable i
  · intro i readable
    rw [loads]
    exact prior.bytes i readable

/-- The actual sixteen tail stores identify both stack views, byte extent32,
and bias32. These are the exported caller's readbacks, not a fixture layout. -/
theorem header_stack {m heap : CC.Mem} (header : Arm64CiliumCallerHeaderSource.Header m)
    (resource : Arm64CiliumCallerHeaderTailValues.Storage m)
    (reads : Arm64CiliumCallerHeaderTailSequence.Initialized header resource heap 16) :
    CC.Mem.load .Mint64 heap header.block 608 = some (.Vptr (resource.block 0) 0) ∧
    CC.Mem.load .Mint64 heap header.block 616 = some (.Vptr (resource.block 0) 0) ∧
    CC.Mem.load .Mint32 heap header.block 656 = some (.Vint (32#32)) ∧
    CC.Mem.load .Mint64 heap header.block 672 = some (.Vlong (32#64)) :=
  ⟨reads 0 (by decide),reads 1 (by decide),reads 6 (by decide),reads 9 (by decide)⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeStackMemory
