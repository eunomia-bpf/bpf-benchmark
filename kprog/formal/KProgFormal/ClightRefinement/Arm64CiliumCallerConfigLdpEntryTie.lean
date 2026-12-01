import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSequence2c
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpValues
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigAdd

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpEntryTie

open Arm64CiliumCallerNativeConfigLdp (after)

/-- The native state before the compare at offset 0x28: the entry state `s` after the pair
load at 0x20 (physical address `address`) and the add at 0x24. -/
def beforeCompare (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) :
    Reference.AArch64.State :=
  Arm64CiliumCallerNativeConfigAdd.after (after s profile address)

/-- The native values of X12 and X8 before the compare follow from the entry state alone:
X12 is the 8-byte physical word at `address` plus 14 and X8 is the 8-byte word at
`address+8`; the provider results are those context words (`ValueRep` of a numeric value
is equality with the native word). -/
theorem native_registers (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64)
    (result1 result2 : CC.Integers.Int64) (addresses : Arm64Registers.PointerOrigins)
    (dataRep : Arm64Registers.ValueRep addresses (.Vlong result1) (read_mem_bytes 8 address s.machine))
    (endRep : Arm64Registers.ValueRep addresses (.Vlong result2) (read_mem_bytes 8 (address+8#64) s.machine)) :
    Reference.AArch64.gpr (beforeCompare s profile address) 12 = result1 + 14#64 ∧
    Reference.AArch64.gpr (beforeCompare s profile address) 8 = result2 := by
  have physical := Arm64CiliumCallerConfigLdpValues.values s profile address
  simp only [Arm64Registers.ValueRep] at dataRep endRep
  unfold beforeCompare
  constructor
  · rw [Arm64CiliumCallerNativeConfigAdd.gprs]
    simp [physical.1,dataRep]
  · rw [Arm64CiliumCallerNativeConfigAdd.gprs]
    simp [physical.2,endRep]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpEntryTie
