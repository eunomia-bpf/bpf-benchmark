import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtSecond

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtSecondDone
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpComponent
open Arm64CiliumCallerConfigLdpMrtHead (afterMrt)
open Arm64CiliumCallerConfigLdpMrtSecond

private theorem skipSeq (a : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure .Sskip (.Kseq a k) e le memory)
      (.State procedure a k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem enterSeq (a b : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure (.Ssequence a b) k e le memory)
      (.State procedure a (.Kseq b k) e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem breakSeq (a : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure .Sbreak (.Kseq a k) e le memory)
      (.State procedure .Sbreak k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem breakSwitch (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure .Sbreak (.Kswitch k) e le memory)
      (.State procedure .Sskip k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

/-- The value tag is stored into the second pair tag. -/
theorem set_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (tag : le.get ___a64_mrt_value_tag__5 = some (.Vint 3)) :
    ∃ n, InternalRun ge n (.State procedure setTag k e le memory)
      (.State procedure .Sskip k e (le.set ___a64_pm_t1__1 (.Vint 3)) memory) := by
  ldp_walk [] [] [tag]

/-- After the loop body the loop of the second value tag ends. -/
theorem loopExit (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    ∃ n, InternalRun ge n (.State procedure .Sskip (loopCont k) e le memory)
      (.State procedure afterIf k e le memory) :=
  ⟨3,.step trivial (CC.doStep_sound _ _ _ _ rfl) (.step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))⟩

/-- Two slots, width 8, high offset 8 and register 19 (tag 1 at the tag table, ABI
context pointer at the XDP context): the second value's tag computation reaches
the statements after the second tag with the packet-end tag 3 in the second pair tag. -/
theorem second_tag (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (table cell abiB xdpB cellsTable regCell ctx hb : CC.Block) (ofs : CC.Integers.Ptrofs)
    (tableBinding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (.Vptr cell 0))
    (tag : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint 1))
    (abiBinding : e.get ___a64_sim_abi_kind = some (abiB,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned memory abiB 0 = some (.Vint 0))
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdpB,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned memory xdpB 0 = some (.Vint 1))
    (cellsBinding : e.get ___a64_cells = some (cellsTable,CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (cellsSlot : CC.Mem.load .Mint64 memory cellsTable 152 = some (.Vptr regCell 0))
    (stored : CC.Mem.load .Mint64 memory regCell 0 = some (.Vptr ctx ofs))
    (helperBinding : e.get ___a64_sim_helper_ctx = some (hb,CC.tptr CC.tvoid))
    (helperRead : CC.Mem.load .Mint64 memory hb 0 = some (.Vptr ctx ofs))
    (slots : le.get ___a64_pm_slots__1 = some (.Vint 2))
    (width : le.get ___a64_l_width__6 = some (.Vint 8))
    (hi : le.get ___a64_pm_hi__1 = some (.Vint 8)) :
    ∃ n reached, InternalRun ge n (.State procedure afterMrt k e le memory)
      (.State procedure afterIf k e reached memory) ∧
      reached.get ___a64_pm_t1__1 = some (.Vint 3) ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 ∧
      reached.get ___a64_l_width__6 = le.get ___a64_l_width__6 ∧
      reached.get ___a64_pm_t0__1 = le.get ___a64_pm_t0__1 ∧
      reached.get ___a64_pm_v0__1 = le.get ___a64_pm_v0__1 ∧
      reached.get ___a64_pm_v1__1 = le.get ___a64_pm_v1__1 ∧
      reached.get ___a64_pm_load__1 = le.get ___a64_pm_load__1 := by
  obtain ⟨n1,r1⟩ := enter e le memory k slots
  obtain ⟨n2,a,r2,aOff,aWidth,aSlots,aHi,aT0,aV0,aV1,aLoad⟩ :=
    addr_run e (le.set ___a64_pm_t1__1 (.Vint 0)) memory (.Kseq afterAddr (loopCont k))
  have aHi8 : a.get ___a64_pm_hi__1 = some (.Vint 8) := by
    rw [aHi,CC.PTree.gso _ _ _ _ (by decide +kernel)]; exact hi
  have aWidth8 : a.get ___a64_l_width__6 = some (.Vint 8) := by
    rw [aWidth,CC.PTree.gso _ _ _ _ (by decide +kernel)]; exact width
  obtain ⟨n3,r3⟩ := off_run e a memory (.Kseq afterOff (loopCont k)) aOff aHi8
  obtain ⟨n4,r4⟩ := Arm64CiliumCallerConfigLdpMrtSecond.tag_run e (a.set ___a64_mrt_off__5 (.Vlong (8#64))) memory table cell
    (.Kseq afterTag (loopCont k)) tableBinding slot tag
  have widthT : (tagEnv (a.set ___a64_mrt_off__5 (.Vlong (8#64))) cell).get ___a64_l_width__6 = some (.Vint 8) := by
    simp (disch := decide +kernel) only [tagEnv,CC.PTree.gss,CC.PTree.gso]
    exact aWidth8
  obtain ⟨n5,r5⟩ := Arm64CiliumCallerConfigLdpMrtSecond.src_run e (tagEnv (a.set ___a64_mrt_off__5 (.Vlong (8#64))) cell) memory
    (.Kseq afterSrc (loopCont k)) widthT (CC.PTree.gss _ _ _)
  have srcSet : (srcEnv (tagEnv (a.set ___a64_mrt_off__5 (.Vlong (8#64))) cell)).get ___a64_mrt_src__5 = some (.Vint 1) :=
    CC.PTree.gss _ _ _
  have srcOff : (srcEnv (tagEnv (a.set ___a64_mrt_off__5 (.Vlong (8#64))) cell)).get ___a64_mrt_off__5 = some (.Vlong (8#64)) := by
    simp (disch := decide +kernel) only [tagEnv,srcEnv,CC.PTree.gss,CC.PTree.gso]
  obtain ⟨n6,r6⟩ := sw_enter e (srcEnv (tagEnv (a.set ___a64_mrt_off__5 (.Vlong (8#64))) cell)) memory
    (.Kseq setTag (loopCont k)) abiB abiBinding abiRead srcSet

  obtain ⟨n7,c,r7,ctxOff,cOff,cSlots,cHi,cWidth,cT0,cV0,cV1,cLoad⟩ := context_run e
    (((srcEnv (tagEnv (a.set ___a64_mrt_off__5 (.Vlong (8#64))) cell)).set _t'13212 (.Vint 0)).set ___a64_mrt_context_off__5 (.Vlong (0#64)))
    memory (.Kseq abi (.Kseq .Sbreak (.Kseq restSeq (.Kswitch (.Kseq setTag (loopCont k))))))
    xdpB cellsTable regCell ctx hb ofs xdpBinding xdpRead cellsBinding cellsSlot stored helperBinding helperRead
  have offC : c.get ___a64_mrt_off__5 = some (.Vlong (8#64)) := by
    rw [cOff,CC.PTree.gso _ _ _ _ (by decide +kernel),CC.PTree.gso _ _ _ _ (by decide +kernel)]
    exact srcOff
  obtain ⟨n8,d,r8,dTag,dSlots,dHi,dWidth,dT0,dV0,dV1,dLoad⟩ := abi_run e c memory
    (.Kseq .Sbreak (.Kseq restSeq (.Kswitch (.Kseq setTag (loopCont k))))) abiB abiBinding abiRead ctxOff offC
  obtain ⟨n9,r9⟩ := set_run e d memory (loopCont k) dTag
  obtain ⟨n10,r10⟩ := loopExit k e (d.set ___a64_pm_t1__1 (.Vint 3)) memory
  refine ⟨n1 + n2 + 1 + 1 + n3 + 1 + 1 + n4 + 1 + 1 + n5 + 1 + 1 + n6 + n7 + 1 + n8 + 1 + 1 + 1 + 1 + n9 + n10,
    d.set ___a64_pm_t1__1 (.Vint 3), ?_, CC.PTree.gss _ _ _, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · have c1 := r1.trans r2
    have c2 := c1.trans (skipSeq afterAddr _ e a memory)
    have c3 := c2.trans (enterSeq offAdd afterOff _ e _ memory) |>.trans r3
    have c4 := (c3.trans (skipSeq afterOff _ e _ memory)).trans (enterSeq tagLoop afterTag _ e _ memory)
    have c5 := (c4.trans r4).trans (skipSeq afterTag _ e _ memory)
    have c6 := (c5.trans (enterSeq srcLoop afterSrc _ e _ memory)).trans r5
    have c7 := (c6.trans (skipSeq afterSrc _ e _ memory)).trans (enterSeq switch setTag _ e _ memory)
    have c8 := ((c7.trans r6).trans r7).trans (skipSeq abi _ e c memory)
    have c9 := ((c8.trans r8).trans (skipSeq .Sbreak _ e d memory)).trans (breakSeq restSeq _ e d memory)
    have c10 := ((c9.trans (breakSwitch _ e d memory)).trans (skipSeq setTag _ e d memory)).trans r9
    exact c10.trans r10
  · simp (disch := decide +kernel) only [CC.PTree.gso,dSlots,cSlots,CC.PTree.gss,tagEnv,srcEnv,aSlots]
  · simp (disch := decide +kernel) only [CC.PTree.gso,dHi,cHi,CC.PTree.gss,tagEnv,srcEnv,aHi]
  · simp (disch := decide +kernel) only [CC.PTree.gso,dWidth,cWidth,CC.PTree.gss,tagEnv,srcEnv,aWidth]
  · simp (disch := decide +kernel) only [CC.PTree.gso,dT0,cT0,CC.PTree.gss,tagEnv,srcEnv,aT0]
  · simp (disch := decide +kernel) only [CC.PTree.gso,dV0,cV0,CC.PTree.gss,tagEnv,srcEnv,aV0]
  · simp (disch := decide +kernel) only [CC.PTree.gso,dV1,cV1,CC.PTree.gss,tagEnv,srcEnv,aV1]
  · simp (disch := decide +kernel) only [CC.PTree.gso,dLoad,cLoad,CC.PTree.gss,tagEnv,srcEnv,aLoad]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpMrtSecondDone
