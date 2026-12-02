import KProgFormal.ClightRefinement.Arm64CiliumCallerWriterRead

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerWriter
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure ge allocation)

noncomputable def outerContinuation (k : CC.Cont) : CC.Cont :=
  .Kloop1 (.Ssequence Arm64CiliumCallerLink.lrStatement writer) .Sbreak k

/-- One original LR store followed by the real eager SP read:8 source steps.
Allocator permissions derive both successful operations;the same after-memory
and exact two original loop continuations are retained. This starts at the
actual site,not at a claimed reached prefix. SP's value is not prescribed. -/
theorem begin_allocated (m : CC.Mem) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ lr : Arm64CiliumCallerLink.LRLocal m, ∃ after block value,
      InternalRun ge 8
        (.State procedure Arm64CiliumCallerLink.site k (allocation m).1 le (allocation m).2)
        (.State procedure rest (continuation (outerContinuation k)) (allocation m).1
          (le.set ___a64_write_old_sp value) after) ∧
      CC.Mem.store .Mint64 (allocation m).2 lr.block 0
        (.Vlong Arm64CiliumCallerLink.token) = some after ∧
      CC.Mem.load .Mint64 after lr.block 0 = some (.Vlong Arm64CiliumCallerLink.token) ∧
      CC.Mem.load .Mint64 after block 0 = some value ∧
      FrameBelow m.nextblock (allocation m).2 after ∧
      after.access = (allocation m).2.access ∧ after.nextblock = (allocation m).2.nextblock := by
  obtain ⟨lr⟩ := Arm64CiliumCallerLink.lr_local m
  obtain ⟨after,first,stored,lrread,frame,access,next⟩ :=
    Arm64CiliumCallerLink.begin_link lr le k lr.live
  obtain ⟨block,value,binding,read⟩ := sp_after_lr lr stored
  have middle : InternalRun ge 4
      (.State procedure Arm64CiliumCallerLink.site k (allocation m).1 le (allocation m).2)
      (.State procedure writer (outerContinuation k) (allocation m).1 le after) := first
  have second := read_sp block value binding read le (outerContinuation k)
  exact ⟨lr,after,block,value,middle.trans second,stored,lrread,read,frame,access,next⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerWriter
