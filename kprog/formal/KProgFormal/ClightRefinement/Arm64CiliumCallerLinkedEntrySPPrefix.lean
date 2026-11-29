import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedWidthEntry
import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedSPPreindex

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedEntrySPPrefix
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerEntryScalars (Locals)

noncomputable def continuation (k : CC.Cont) : CC.Cont :=
  .Kloop1 Arm64CiliumCallerSPAlignment.body .Sbreak
    (.Kseq Arm64CiliumCallerMemOffsetPrefix.stage (Arm64CiliumCallerStoreSuccessor.continuation k))

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  Arm64CiliumCallerSPPreindex.resultEnv (Arm64CiliumCallerLinkedWidthEntry.resultEnv le)

/-- The actual entry endpoint's label0/width/operand/SP guards(46) and
actual signed SP preindex writer(59) execute ONCE on the SAME caller heap.
This is a105-step prefix of the first STR macro, not its memory-store body. -/
theorem execute {m before : CC.Mem} (header : Header m) (sources : Sources m) (scalars : Locals m)
    (access : before.access = (allocation m).2.access)
    (pointers : Arm64CiliumCallerHeaderSequence.Initialized header sources before 12)
    (reads : ∀ i : Fin 2,CC.Mem.load (Arm64CiliumCallerEntryScalars.chunk i)
      before (scalars.block i) 0 = some (Arm64CiliumCallerEntryScalars.value i))
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ result : Arm64CiliumCallerSPWriteMemory.Store (before := before) header sources scalars,
      InternalRun ge 105
        (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 le before)
        (.State procedure .Sskip (continuation k) (allocation m).1 (resultEnv le) result.after) ∧
      Arm64EntryMemory.borrowed result.after.nextblock .Mint64 result.after (.Vptr header.block 0)
        Arm64Program._sp = some (.Vlong Arm64CiliumCallerSPPreindex.delta) := by
  have guards := Arm64CiliumCallerLinkedWidthEntry.execute scalars reads le k
  obtain ⟨result,store,read⟩ := Arm64CiliumCallerLinkedSPPreindex.execute header sources scalars
    access pointers reads (Arm64CiliumCallerLinkedWidthEntry.resultEnv le) (continuation k)
  exact ⟨result,guards.trans store,read⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedEntrySPPrefix
