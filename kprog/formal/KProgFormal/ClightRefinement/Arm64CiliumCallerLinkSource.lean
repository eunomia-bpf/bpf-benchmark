import KProgFormal.Clight.Arm64CiliumCaller

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLink
open Arm64CiliumCallerUnit

noncomputable def procedure : CC.Function := f_trusted_arm64_arm64_sim_xdp
noncomputable def ge : CC.CGenv := prog.globalenv
noncomputable def label : CC.Ident := _arm64_l_54
noncomputable def token : BitVec 64 := 88#64

end KProgFormal.ClightRefinement.Arm64CiliumCallerLink
