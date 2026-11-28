import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedNativeEntry

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMemory
open Arm64CiliumCallerLinkedProgram (program ge)

/-- Initialize the complete actual linked export, including Cilium's LICENSE. -/
private theorem initialized : program.initMem.isSome = true := by decide +kernel

noncomputable def initialMemory : CC.Mem := program.initMem.get initialized

theorem init_mem : program.initMem = some initialMemory :=
  (Option.some_get initialized).symm

/-- The frontier counts every real definition; no earlier fixture memory is reused. -/
theorem initial_next : initialMemory.nextblock.toNat = 1 + program.prog_defs.length := by
  decide +kernel

theorem initial_frame : FrameBelow CC.Mem.empty.nextblock CC.Mem.empty initialMemory := by
  intro b below
  have positive := CC.Positive.toNat_pos b
  change b.toNat < 1 at below
  omega

private theorem license_found :
    (CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._LICENSE).isSome = true := by
  decide +kernel

noncomputable def licenseBlock : CC.Block :=
  (CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._LICENSE).get license_found

theorem license_symbol :
    CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._LICENSE = some licenseBlock :=
  (Option.some_get license_found).symm

/-- The four actual initialized bytes, rather than assumed native data. -/
theorem license_bytes : ∀ i : Fin 4,
    CC.Mem.load .Mint8unsigned initialMemory licenseBlock (i.val : Int) =
      some (.Vint ([71#32,80#32,76#32,0#32][i])) := by
  decide +kernel

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedMemory
