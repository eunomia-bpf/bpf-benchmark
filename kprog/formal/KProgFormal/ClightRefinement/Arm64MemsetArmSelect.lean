import KProgFormal.ClightRefinement.Arm64MemsetTagRead

set_option Elab.async false

noncomputable section

namespace KProgFormal.ClightRefinement.Arm64MemsetArmSelect

open Arm64ProgramEntryAllocation (world)
open Arm64MemsetSource (handler)

/-- The exported writer enters the ABI reader directly. -/
def abi : CC.Stmt := Arm64MemsetTagRead.afterTag

def temps (le : CC.TempEnv) : CC.TempEnv := le

/-- The current source retains the tag and temporary environment at ABI entry. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (tagged : le.get Arm64Program.___a64_mwr_tag = some (.Vint ((4#8).setWidth 32))) :
    InternalRun world 0 (.State handler Arm64MemsetTagRead.afterTag k e le m)
      (.State handler abi k e (temps le) m) := by
  exact .refl _

/-- Compose the original operation premises through the current direct ABI entry. -/
theorem original {initial before pointerWritten markWritten markAfter constantWritten constantAfter : CC.Mem}
    {entry : Arm64Producer.HeaderLocal initial}
    {storage : Arm64ProducerRegisterStorage.Storage initial before entry}
    {raw : BitVec 64} {addresses : Arm64Registers.PointerOrigins}
    {origins : Reference.Provenance.AArch64.Origins} {prior next : Reference.AArch64.State}
    {priorK nextK : CC.Cont} (mark : BitVec 32)
    (pointer : Arm64PointerWrite.Result storage 0 raw (4#8) pointerWritten)
    (bound : (Arm64Producer.allocation initial).2.nextblock.toNat ≤ pointerWritten.nextblock.toNat)
    (first : Arm64MovImmediate.OrdinaryCall.Result pointer.storage 1 (mark.setWidth 64)
      addresses origins prior priorK markWritten markAfter)
    (second : Arm64MovImmediate.OrdinaryCall.Result (first.storage bound) 2 (16#64)
      addresses origins next nextK constantWritten constantAfter) (k : CC.Cont) :
    ∃ current : Arm64ProducerRegisterStorage.Storage initial (Arm64MemsetSource.allocation constantAfter).2 entry,
      InternalRun world 278 (.Callstate (.Internal handler) [.Vptr entry.block 0] k constantAfter)
        (.State handler abi
          (Arm64MemsetTagRead.continuation
            (Arm64MemsetLoop.writeCont (.Kseq Arm64MemsetLoop.effects (Arm64MemsetSource.continuation k))))
          (Arm64MemsetSource.allocation constantAfter).1
          (temps (Arm64MemsetTagRead.finalTemps (Arm64MemsetStackSetup.temps
            (Arm64MemsetLoop.initializedTemps entry.block (mark.setWidth 64) (16#64)) 0)
            (current.tables true).tableBlock ((current.tables true).cellBlock 0) (4#8)))
          (Arm64MemsetSource.allocation constantAfter).2) ∧
      Arm64EntryMemory.gpr constantAfter.nextblock (Arm64MemsetSource.allocation constantAfter).2
        (.Vptr entry.block 0) 0 = some (.Vlong raw,.Vint ((4#8).setWidth 32)) ∧
      CC.Mem.load CC.Mptr (Arm64MemsetSource.allocation constantAfter).2 entry.block 40 = some (.Vptr storage.sp.block 0) ∧
      CC.Mem.load .Mint64 (Arm64MemsetSource.allocation constantAfter).2 storage.sp.block 0 = some (.Vlong storage.spValue) := by
  obtain ⟨current,prefixRun,r0,sp⟩ := Arm64MemsetTagRead.original mark pointer bound first second k
  have selected := execute (Arm64MemsetSource.allocation constantAfter).1
    (Arm64MemsetTagRead.finalTemps (Arm64MemsetStackSetup.temps
      (Arm64MemsetLoop.initializedTemps entry.block (mark.setWidth 64) (16#64)) 0)
      (current.tables true).tableBlock ((current.tables true).cellBlock 0) (4#8))
    (Arm64MemsetSource.allocation constantAfter).2
    (Arm64MemsetTagRead.continuation
      (Arm64MemsetLoop.writeCont (.Kseq Arm64MemsetLoop.effects (Arm64MemsetSource.continuation k))))
    (by simp only [Arm64MemsetTagRead.finalTemps,CC.PTree.gss])
  exact ⟨current,prefixRun.trans selected,r0,sp⟩

end KProgFormal.ClightRefinement.Arm64MemsetArmSelect
