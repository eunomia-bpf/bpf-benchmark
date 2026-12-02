import KProgFormal.ClightRefinement.Arm64PointerWriteLinkedLayout

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64PointerWrite.Linked

open Arm64Producer (HeaderLocal)
open Arm64ProducerRegisterStorage Arm64ProgramEntryLinked

/-- Derive stores and the complete register effect in the actual linked world,
with the caller's original continuation and all canonical cache locals kept. -/
theorem write {initial before : CC.Mem} {entry : HeaderLocal initial}
    (storage : Storage initial before entry) (i : Fin 31) (value : BitVec 64) (tag : BitVec 8)
    (addresses : Arm64Registers.PointerOrigins) (origins : Reference.Provenance.AArch64.Origins)
    (native : Reference.AArch64.State)
    (represented : Arm64Registers.Represents addresses origins (fun r => r.val)
      before.nextblock before (.Vptr entry.block 0) native)
    (k : CC.Cont) (valid : CC.isCallCont k = true) :
    ∃ after, Result storage i value tag after ∧
      InternalRun ge 53
        (.Callstate (.Internal procedure) (arguments entry.block i value tag) k before)
        (.Returnstate .Vundef k after) ∧
      Arm64Registers.Represents addresses origins (fun r => r.val)
        before.nextblock after (.Vptr entry.block 0) (nativeUpdate origins native i value tag) ∧
      Arm64CacheLocalFrame.Kept initial before after i := by
  obtain ⟨after, result, registers⟩ := write_represents storage i value tag addresses origins native represented
  obtain ⟨middle, payload, provenance⟩ := result.stores
  exact ⟨after, result, execute_stores_layout ge layout k valid initial before middle after entry storage
    i value tag payload provenance, registers, result.kept⟩

end KProgFormal.ClightRefinement.Arm64PointerWrite.Linked
