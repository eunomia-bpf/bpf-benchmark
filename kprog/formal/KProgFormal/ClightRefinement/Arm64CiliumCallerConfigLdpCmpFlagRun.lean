import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpStores

set_option Elab.async false
set_option linter.unusedSimpArgs false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpFlagRun
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpCmpCalls (flagLoop)
open Arm64CiliumCallerConfigLdpCmpStores (FlagStores operands)

set_option hygiene false in
theorem exit_loop (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) :
    InternalRun ge 7 (.State procedure .Sskip (Arm64CiliumCallerConfigLdpCmpFlags.continuation k) e le m)
      (.State procedure .Sskip k e le m) := by
  run_tac do
    for _ in [:7] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic| simp only [Arm64CiliumCallerConfigLdpCmpFlags.continuation, CC.doStep] <;> rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

open Arm64CiliumCallerConfigLdpCmpFlags (left right result sign temps)
open Arm64Compare.Stores (value)

/-- The whole flag loop of label 28 for width 8: the constant SUB selector, the arithmetic of the
masked operands, the four flag stores and both loop exits; the heap changes only by the flag stores. -/
theorem flag_loop_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (bz bn bc bv : CC.Block)
    (lhs rhs : BitVec 64)
    (width : le.get ___a64_l_width__8 = some (.Vint 8))
    (hl : le.get ___a64_l_lhs = some (.Vlong lhs)) (hr : le.get ___a64_l_rhs = some (.Vlong rhs))
    (zBinding : e.get ___a64_z = some (bz,CC.tuchar)) (nBinding : e.get ___a64_n = some (bn,CC.tuchar))
    (cBinding : e.get ___a64_c = some (bc,CC.tuchar)) (vBinding : e.get ___a64_v = some (bv,CC.tuchar))
    (S : FlagStores m bz bn bc bv (value (left lhs) (right rhs) (result lhs rhs) sign 0)
      (value (left lhs) (right rhs) (result lhs rhs) sign 1) (value (left lhs) (right rhs) (result lhs rhs) sign 2)
      (value (left lhs) (right rhs) (result lhs rhs) sign 3)) :
    ∃ n, InternalRun ge n (.State procedure flagLoop k e le m)
      (.State procedure .Sskip k e (temps le lhs rhs) S.after) := by
  have mathRun := Arm64CiliumCallerConfigLdpCmpFlags.execute ge e le m k lhs rhs width hl hr
  obtain ⟨_,hs,hL,hR,hv⟩ := Arm64CiliumCallerConfigLdpCmpFlags.values le lhs rhs
  obtain ⟨n,storeRun⟩ := Arm64CiliumCallerConfigLdpCmpStores.stores_run e (temps le lhs rhs) m
    (Arm64CiliumCallerConfigLdpCmpFlags.continuation k) bz bn bc bv (left lhs) (right rhs) (result lhs rhs) sign
    zBinding nBinding cBinding vBinding ⟨hL,hR,hv,hs⟩ S
  exact ⟨_,(mathRun.trans storeRun).trans (exit_loop e _ S.after k)⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpFlagRun
