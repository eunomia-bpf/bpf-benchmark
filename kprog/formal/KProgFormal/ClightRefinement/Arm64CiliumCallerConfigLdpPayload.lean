import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtRoute

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpPayload
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpComponent
open Arm64CiliumCallerConfigLdpMrtRoute (payload0 payload1 afterRoute afterPayload0 afterPayload1)
open Arm64CiliumCallerConfigLdpMrtSwitch (proveComponentWith)

/-- A packet-data pointer tag (2) is neither stack nor return: the payload of the
first value stays as read. -/
theorem payload0_stmt (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (x : CC.Val)
    (t0 : le.get ___a64_pm_t0__1 = some (.Vint 2))
    (v0 : le.get ___a64_pm_v0__1 = some x) :
    ∃ count reached, InternalRun ge count (.State procedure payload0 k e le memory)
      (.State procedure .Sskip k e reached memory) ∧
      reached.get ___a64_pm_v0__1 = some x ∧
      reached.get ___a64_pm_mask__1 = le.get ___a64_pm_mask__1 ∧
      reached.get ___a64_pm_t0__1 = le.get ___a64_pm_t0__1 ∧
      reached.get ___a64_pm_t1__1 = le.get ___a64_pm_t1__1 ∧
      reached.get ___a64_pm_v1__1 = le.get ___a64_pm_v1__1 ∧
      reached.get ___a64_l_width__6 = le.get ___a64_l_width__6 ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 ∧
      reached.get ___a64_pm_load__1 = le.get ___a64_pm_load__1 := by
  ldp_component_with [] [t0,v0]

/-- The packet-end tag (3) is neither stack nor return: the payload of the second
value stays as read. -/
theorem payload1_stmt (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (y : CC.Val)
    (t1 : le.get ___a64_pm_t1__1 = some (.Vint 3))
    (v1 : le.get ___a64_pm_v1__1 = some y) :
    ∃ count reached, InternalRun ge count (.State procedure payload1 k e le memory)
      (.State procedure .Sskip k e reached memory) ∧
      reached.get ___a64_pm_v1__1 = some y ∧
      reached.get ___a64_pm_mask__1 = le.get ___a64_pm_mask__1 ∧
      reached.get ___a64_pm_t0__1 = le.get ___a64_pm_t0__1 ∧
      reached.get ___a64_pm_t1__1 = le.get ___a64_pm_t1__1 ∧
      reached.get ___a64_pm_v0__1 = le.get ___a64_pm_v0__1 ∧
      reached.get ___a64_l_width__6 = le.get ___a64_l_width__6 ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 ∧
      reached.get ___a64_pm_load__1 = le.get ___a64_pm_load__1 := by
  ldp_component_with [] [t1,v1]

/-- Both payloads of the pair load stay as read; mask, tags and width are kept. -/
theorem payload_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (x y : CC.Val)
    (t0 : le.get ___a64_pm_t0__1 = some (.Vint 2))
    (t1 : le.get ___a64_pm_t1__1 = some (.Vint 3))
    (v0 : le.get ___a64_pm_v0__1 = some x)
    (v1 : le.get ___a64_pm_v1__1 = some y) :
    ∃ n reached, InternalRun ge n (.State procedure afterRoute k e le memory)
      (.State procedure afterPayload1 k e reached memory) ∧
      reached.get ___a64_pm_v0__1 = some x ∧
      reached.get ___a64_pm_v1__1 = some y ∧
      reached.get ___a64_pm_mask__1 = le.get ___a64_pm_mask__1 ∧
      reached.get ___a64_pm_t0__1 = some (.Vint 2) ∧
      reached.get ___a64_pm_t1__1 = some (.Vint 3) ∧
      reached.get ___a64_l_width__6 = le.get ___a64_l_width__6 ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 ∧
      reached.get ___a64_pm_load__1 = le.get ___a64_pm_load__1 := by
  obtain ⟨n1,a,r1,aV0,aMask,aT0,aT1,aV1,aW,aS,aH,aL⟩ := payload0_stmt e le memory (.Kseq afterPayload0 k) x t0 v0
  have t1a : a.get ___a64_pm_t1__1 = some (.Vint 3) := aT1.trans t1
  have v1a : a.get ___a64_pm_v1__1 = some y := aV1.trans v1
  obtain ⟨n2,b,r2,bV1,bMask,bT0,bT1,bV0,bW,bS,bH,bL⟩ := payload1_stmt e a memory (.Kseq afterPayload1 k) y t1a v1a
  have enter1 : InternalRun ge 1 (.State procedure afterRoute k e le memory)
      (.State procedure payload0 (.Kseq afterPayload0 k) e le memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have mid : InternalRun ge 1 (.State procedure .Sskip (.Kseq afterPayload0 k) e a memory)
      (.State procedure afterPayload0 k e a memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have enter2 : InternalRun ge 1 (.State procedure afterPayload0 k e a memory)
      (.State procedure payload1 (.Kseq afterPayload1 k) e a memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have leave : InternalRun ge 1 (.State procedure .Sskip (.Kseq afterPayload1 k) e b memory)
      (.State procedure afterPayload1 k e b memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  refine ⟨1 + n1 + 1 + 1 + n2 + 1,b,?_,bV0.trans aV0,bV1,bMask.trans aMask,?_,bT1.trans t1a,
    bW.trans aW,bS.trans aS,bH.trans aH,bL.trans aL⟩
  · exact ((((enter1.trans r1).trans mid).trans enter2).trans r2).trans leave
  · exact bT0.trans (aT0.trans t0)

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpPayload
