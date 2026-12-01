import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpWrite

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpPost
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpComponent
open Arm64CiliumCallerConfigLdpPre (post)

/-- The post-access address update (writeback offset 0, no base update) completes
on the same memory. -/
theorem post_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ count reached, InternalRun ge count (.State procedure post k e le memory)
      (.State procedure .Sskip k e reached memory) ∧
      reached.get ___a64_pm_load__1 = le.get ___a64_pm_load__1 := by ldp_component

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpPost
