import KProgFormal.ClightRefinement.X86ProducerPushReadReturn
open KProgFormal.ClightRefinement
set_option pp.universes false
set_option pp.fullNames false
example : True := by
  run_tac do
    let first ← Lean.Meta.withTransparency .all (Lean.Meta.whnf (← Lean.Elab.Term.elabTerm (← `(X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_3)) none))
    let second ← Lean.Meta.withTransparency .all (Lean.Meta.whnf first.getAppArgs[1]!)
    let third ← Lean.Meta.withTransparency .all (Lean.Meta.whnf second.getAppArgs[1]!)
    let raw ← Lean.Meta.withTransparency .all (Lean.Meta.whnf third.getAppArgs[0]!)
    Lean.logInfo m!"RSP first statement: {first.getAppArgs[0]!}"
    Lean.logInfo m!"RSP second statement: {second.getAppArgs[0]!}"
    Lean.logInfo m!"RSP third statement: {raw}"
    let following ← Lean.Elab.Term.elabTerm (← `(X86ProducerPushReadReturn.following (CC.Positive.ofNat 1) CC.Cont.Kstop CC.Mem.empty)) none
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf following)
    Lean.logInfo m!"Reader following statement: {node.getAppArgs[0]!}"
    let expected ← Lean.Elab.Term.elabTerm (← `(CC.Stmt.Sloop X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_27 X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_28)) none
    Lean.logInfo m!"Retained stack loop: {expected}"
  trivial
