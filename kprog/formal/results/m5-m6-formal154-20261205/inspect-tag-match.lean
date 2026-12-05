import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterScalar20
open Lean Meta Elab Command Term
run_elab do
  let t ← Term.elabTerm (← `(KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterScalar20.after)) none
  let loop ← withTransparency .all (whnf t)
  let body ← withTransparency .all (whnf loop.getAppArgs[0]!)
  let tail ← withTransparency .all (whnf body.getAppArgs[1]!)
  for i in [415:435] do
    let name := Name.str `Arm64CiliumCallerUnit ("s_trusted_arm64_arm64_sim_xdp_" ++ toString i)
    if (← getEnv).contains name then
      if ← isDefEq tail.getAppArgs[1]! (mkConst name) then logInfo m!"MATCH {i}"
  logInfo m!"TOP: {tail.getAppArgs[1]!.getAppFn}"

