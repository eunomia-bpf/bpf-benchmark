import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedNativeEntry

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerNativeMemory

/-- A finite invocation-supplied source/native byte binding. Native address
arithmetic wraps; source offsets, permissions and undefined bytes stay explicit. -/
structure Region (source : CC.Mem) (native : Reference.Memory)
    (block : CC.Block) (offset : Int) (origin : BitVec 64) (size : Nat) : Prop where
  readable : ∀ i : Fin size,native.readable (origin + BitVec.ofNat 64 i.val) =
    CC.Mem.perm source block (offset + (i.val : Int)) .Cur .Readable
  writable : ∀ i : Fin size,native.writable (origin + BitVec.ofNat 64 i.val) =
    CC.Mem.perm source block (offset + (i.val : Int)) .Cur .Writable
  bytes : ∀ i : Fin size,native.readable (origin + BitVec.ofNat 64 i.val) = true →
    CC.Mem.load .Mint8unsigned source block (offset + (i.val : Int)) =
      some (if native.initialized (origin + BitVec.ofNat 64 i.val)
        then .Vint ((native.value (origin + BitVec.ofNat 64 i.val)).setWidth 32)
        else .Vundef)

/-- Actual raw frames retain the same native byte/permission binding. Neither
undefined contents nor a refused source load is replaced with a fabricated byte. -/
theorem frame {frontier : CC.Block} {before after : CC.Mem}
    (kept : FrameBelow frontier before after) (native : Reference.Memory)
    (block : CC.Block) (live : block.toNat < frontier.toNat)
    (offset : Int) (origin : BitVec 64) (size : Nat)
    (prior : Region before native block offset origin size) :
    Region after native block offset origin size := by
  refine ⟨?_,?_,?_⟩
  · intro i
    simpa only [CC.Mem.perm,(kept block live).2] using prior.readable i
  · intro i
    simpa only [CC.Mem.perm,(kept block live).2] using prior.writable i
  · intro i readable
    rw [FrameBelow.load kept .Mint8unsigned block _ live]
    exact prior.bytes i readable

end KProgFormal.ClightRefinement.Arm64CiliumCallerNativeMemory
