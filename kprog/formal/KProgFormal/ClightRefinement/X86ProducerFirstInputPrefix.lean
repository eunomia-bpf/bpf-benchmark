import KProgFormal.ClightRefinement.X86ProducerFirstInput

namespace KProgFormal.ClightRefinement.X86ProducerFirstInputPrefix
open X86ProducerGhostSource X86ProducerGhostStore
open X86ProducerInitialPrefix (contextValues)
open X86ProducerHeaderSource (producer)
open X86ProducerHeaderLocals (Local)
open X86ProducerCacheAllocation (allocation)
open X86ProducerLayout (ge)

/-- The SAME original entry/ABI/ghost/context execution reaches the first real
kind-6 external Callstate in the imported Clight transition closure, preserving
all constructed readbacks, the derived shared tag-word read, current typed
inputs/rights and the genuine caller continuation.
The provider's actual output trace/word/supplied memory is still an independent obligation. -/
theorem from_call (before : CC.Mem) (ctx : CC.Val) (k : CC.Cont) :
    ∃ abi : Local ge.genv_cenv before X86_program_profile_bpf.___x86_sim_abi X86ProducerAbiSource.abiType,
    ∃ locals : Locals before, ∃ after,
    CC.Star (CC.Step2 ge) (.Callstate (.Internal producer) [ctx] k before) CC.E0
      (.Callstate X86RegisterWriteRspReleaseWord.inputFunction [.Vint (6#32)]
        (X86ProducerFirstInput.continuation (allocation ge.genv_cenv before).1
          (finalTemps (contextTemps (X86ProducerEntry.initialTemps ctx))) k) after) ∧
    (∀ i, CC.Mem.load (X86ProducerAbiSource.chunk i) after abi.block (X86ProducerAbiSource.offset i) = some (X86ProducerAbiSource.value i)) ∧
    (∀ i, CC.Mem.load (chunk i) after (locals i).block 0 = some (value i)) ∧
    (∀ source : X86ProducerHeaderLocals.SourceLocal ge.genv_cenv before (8 : Fin 19),
      CC.Mem.load .Mint64 after source.block 0 = some (.Vlong 0)) ∧
    X86ProducerContextSource.Typed contextValues ∧
    (∀ i, (finalTemps (contextTemps (X86ProducerEntry.initialTemps ctx))).get
      (X86ProducerContextSource.tempName i) = some (contextValues i)) ∧
    FrameBelow before.nextblock before after ∧
    after.access = (allocation ge.genv_cenv before).2.access ∧ after.nextblock = (allocation ge.genv_cenv before).2.nextblock := by
  obtain ⟨abi, locals, after, run, abiReads, ghostReads, tagWord, typed, inputs, frame, access, frontier⟩ :=
    X86ProducerInitialPrefix.from_call before ctx k
  exact ⟨abi, locals, after,
    star_trans run (X86ProducerFirstInput.enter before after
      (finalTemps (contextTemps (X86ProducerEntry.initialTemps ctx))) k).sound,
    abiReads, ghostReads, tagWord, typed, inputs, frame, access, frontier⟩

end KProgFormal.ClightRefinement.X86ProducerFirstInputPrefix
