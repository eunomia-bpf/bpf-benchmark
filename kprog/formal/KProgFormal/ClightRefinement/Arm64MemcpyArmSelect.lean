import KProgFormal.ClightRefinement.Arm64MemcpyDestinationTag

set_option Elab.async false

noncomputable section

namespace KProgFormal.ClightRefinement.Arm64MemcpyArmSelect

open Arm64ProgramEntryAllocation (world)
open Arm64MemcpySource (handler)

/-- The exported tag continuation starts directly at the ABI reader. -/
def abi : CC.Stmt := Arm64MemcpyDestinationTag.afterTag

def temps (le : CC.TempEnv) : CC.TempEnv := le

/-- The exported handler reaches the ABI reader without routing assignments. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (tagged : le.get Arm64Program.___a64_mwr_tag = some (.Vint ((4#8).setWidth 32))) :
    InternalRun world 0 (.State handler Arm64MemcpyDestinationTag.afterTag k e le m)
      (.State handler abi k e (temps le) m) := .refl _

/-- The unchanged environment retains every original input. -/
theorem kept (le : CC.TempEnv) (key : CC.Ident)
    :
    (temps le).get key = le.get key := rfl

/-- The actual destination offset/tag path reaches the original ABI reader
while preserving the reached heap. -/
theorem current {initial seed calleeBefore m : CC.Mem} {entry : Arm64Producer.HeaderLocal initial}
    {base : Arm64MemsetHeaderView.View initial seed entry} {abiLocal : Arm64Producer.TailLocal initial 6} {byte : BitVec 8}
    {gprs : Fin 18 → BitVec 64} {flags : Fin 4 → BitVec 64} {values : Fin 64 → BitVec 64}
    (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) (i : Fin 16)
    (packet : Arm64MemcpyLoopState.Invariant base abiLocal byte gprs flags values calleeBefore i.val m le) :
    InternalRun world 106 (.State handler Arm64MemcpyLoop.write k e le m)
      (.State handler abi (Arm64MemcpyDestinationTag.continuation k) e
        (temps (Arm64MemcpyDestinationTag.finalTemps (Arm64MemcpyStackSetup.temps le (BitVec.ofNat 64 i.val))
          (packet.packet.storage.tables true).tableBlock ((packet.packet.storage.tables true).cellBlock 0) (4#8))) m) := by
  have start := Arm64MemcpyDestinationTag.current e le k i packet
  have choose := execute e
    (Arm64MemcpyDestinationTag.finalTemps (Arm64MemcpyStackSetup.temps le (BitVec.ofNat 64 i.val))
      (packet.packet.storage.tables true).tableBlock ((packet.packet.storage.tables true).cellBlock 0) (4#8))
    m (Arm64MemcpyDestinationTag.continuation k)
    (by simp only [Arm64MemcpyDestinationTag.finalTemps,CC.PTree.gss])
  exact start.trans choose

end KProgFormal.ClightRefinement.Arm64MemcpyArmSelect
