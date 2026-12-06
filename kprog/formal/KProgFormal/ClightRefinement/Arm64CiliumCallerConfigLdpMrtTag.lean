import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtSwitch

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtTag
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpComponent
open Arm64CiliumCallerConfigLdpMrtHead (switch setTag afterMrt body loopCont)
open Arm64CiliumCallerConfigLdpMrtSwitch (abi context)

/-- The value tag is stored into the first pair tag. -/
theorem set_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (tag : le.get ___a64_mrt_value_tag__4 = some (.Vint 2)) :
    ∃ n, InternalRun ge n (.State procedure setTag k e le memory)
      (.State procedure .Sskip k e (le.set ___a64_pm_t0__1 (.Vint 2)) memory) := by
  ldp_walk [] [] [tag]


private theorem skipSeq (a : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure .Sskip (.Kseq a k) e le memory)
      (.State procedure a k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem breakSeq (a : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure .Sbreak (.Kseq a k) e le memory)
      (.State procedure .Sbreak k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem breakSwitch (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure .Sbreak (.Kswitch k) e le memory)
      (.State procedure .Sskip k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem loopExit (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    ∃ n, InternalRun ge n (.State procedure .Sskip (loopCont k) e le memory)
      (.State procedure .Sskip (.Kseq afterMrt k) e le memory) :=
  ⟨2,.step trivial (CC.doStep_sound _ _ _ _ rfl) (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))⟩


/-- The first value's tag computation (ABI-context source, XDP, register 19 at the
context, offset 0) ends the loop with the packet-data tag 2 in the first pair tag. -/
theorem first_tag (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (abiB xdpB cellsTable regCell ctx hb : CC.Block) (ofs : CC.Integers.Ptrofs)
    (abiBinding : e.get ___a64_sim_abi_kind = some (abiB,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned memory abiB 0 = some (.Vint 0))
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdpB,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned memory xdpB 0 = some (.Vint 1))
    (cellsBinding : e.get ___a64_cells = some (cellsTable,CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (cellsSlot : CC.Mem.load .Mint64 memory cellsTable 152 = some (.Vptr regCell 0))
    (stored : CC.Mem.load .Mint64 memory regCell 0 = some (.Vptr ctx ofs))
    (helperBinding : e.get ___a64_sim_helper_ctx = some (hb,CC.tptr CC.tvoid))
    (helperRead : CC.Mem.load .Mint64 memory hb 0 = some (.Vptr ctx ofs))
    (mrtTag : le.get ___a64_mrt_tag__4 = some (.Vint 1))
    (width : le.get ___a64_l_width__6 = some (.Vint 8))
    (off : le.get ___a64_mrt_off__4 = some (.Vlong (0#64))) :
    ∃ n reached, InternalRun ge n (.State procedure switch (.Kseq setTag (loopCont k)) e le memory)
      (.State procedure afterMrt k e reached memory) ∧
      reached.get ___a64_pm_t0__1 = some (.Vint 2) ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 ∧
      reached.get ___a64_l_width__6 = le.get ___a64_l_width__6 ∧
      reached.get ___a64_pm_v0__1 = le.get ___a64_pm_v0__1 ∧
      reached.get ___a64_pm_v1__1 = le.get ___a64_pm_v1__1 := by
  obtain ⟨n1,r1⟩ := Arm64CiliumCallerConfigLdpMrtSwitch.enter e le memory
    (.Kseq setTag (loopCont k)) abiB abiBinding abiRead mrtTag width
  obtain ⟨n2,c,r2,ctxOff,cOff,cSlots,cHi,cWidth,cV0,cV1⟩ := Arm64CiliumCallerConfigLdpMrtSwitch.context_run e
    (((((((le.set _t'1122 (.Vint 0)).set _t'1122 (.Vint 0)).set _t'1120 (.Vint 1)).set _t'1121 (.Vint 1)).set _t'13852 (.Vint 0)).set ___a64_mrt_context_off__4 (.Vlong (0#64)))) memory
    (.Kseq abi (.Kseq setTag (loopCont k)))
    xdpB cellsTable regCell ctx hb ofs xdpBinding xdpRead cellsBinding cellsSlot stored helperBinding helperRead
  have offC : c.get ___a64_mrt_off__4 = some (.Vlong (0#64)) := by
    simp (disch := decide +kernel) only [cOff,CC.PTree.gso]
    exact off
  obtain ⟨n3,d,r3,tag,dSlots,dHi,dWidth,dV0,dV1⟩ := Arm64CiliumCallerConfigLdpMrtSwitch.abi_run e c memory
    (.Kseq setTag (loopCont k)) abiB abiBinding abiRead ctxOff offC
  obtain ⟨n4,r4⟩ := set_run e d memory (loopCont k) tag
  obtain ⟨n5,r5⟩ := loopExit k e (d.set ___a64_pm_t0__1 (.Vint 2)) memory
  refine ⟨n1 + n2 + 1 + n3 + 1 + n4 + n5 + 1, d.set ___a64_pm_t0__1 (.Vint 2), ?_, CC.PTree.gss _ _ _, ?_, ?_, ?_, ?_, ?_⟩
  · have c1 := r1.trans r2
    have c2 := c1.trans (skipSeq abi _ e c memory)
    have c3 := c2.trans r3
    have c4 := c3.trans (skipSeq setTag _ e d memory)
    exact ((c4.trans r4).trans r5).trans (skipSeq afterMrt _ e _ memory)
  · simp (disch := decide +kernel) only [dSlots,cSlots,CC.PTree.gso]
  · simp (disch := decide +kernel) only [dHi,cHi,CC.PTree.gso]
  · simp (disch := decide +kernel) only [dWidth,cWidth,CC.PTree.gso]
  · simp (disch := decide +kernel) only [dV0,cV0,CC.PTree.gso]
  · simp (disch := decide +kernel) only [dV1,cV1,CC.PTree.gso]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtTag
