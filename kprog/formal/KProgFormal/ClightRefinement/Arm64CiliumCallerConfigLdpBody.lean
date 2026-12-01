import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpPrefix

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpBody
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

/-- The facts one memory holds for the pair access: the tag table slot of register
19 and its tag 1, the XDP flag, the ABI kind 0, the register cell of register 19 with
its context pointer, and the helper context. -/
structure Facts (m : CC.Mem) (tagTable tagCell xdpBlock abiB cellsTable regCell hb ctx : CC.Block)
    (ofs : CC.Integers.Ptrofs) : Prop where
  tagSlot : CC.Mem.load .Mint64 m tagTable 152 = some (.Vptr tagCell 0)
  tag : CC.Mem.load .Mint8unsigned m tagCell 0 = some (.Vint 1)
  xdpRead : CC.Mem.load .Mint8unsigned m xdpBlock 0 = some (.Vint 1)
  abiRead : CC.Mem.load .Mint8unsigned m abiB 0 = some (.Vint 0)
  cellsSlot : CC.Mem.load .Mint64 m cellsTable 152 = some (.Vptr regCell 0)
  stored : CC.Mem.load .Mint64 m regCell 0 = some (.Vptr ctx ofs)
  helperRead : CC.Mem.load .Mint64 m hb 0 = some (.Vptr ctx ofs)

open Arm64CiliumCallerConfigLdpFirstRead (firstEnv)
open Arm64CiliumCallerConfigLdpSecondRead (secondEnv)

theorem firstEnv_facts (reached : CC.TempEnv) (tagCell regCell ctx result : CC.Block) (ofs resultOfs : CC.Integers.Ptrofs) :
    (firstEnv reached tagCell regCell ctx result ofs resultOfs).get ___a64_pm_slots__1 = reached.get ___a64_pm_slots__1 ∧
    (firstEnv reached tagCell regCell ctx result ofs resultOfs).get ___a64_pm_hi__1 = reached.get ___a64_pm_hi__1 ∧
    (firstEnv reached tagCell regCell ctx result ofs resultOfs).get ___a64_l_width__6 = reached.get ___a64_l_width__6 ∧
    (firstEnv reached tagCell regCell ctx result ofs resultOfs).get ___a64_pm_v0__1 = some (.Vptr result resultOfs) := by
  refine ⟨?_,?_,?_,?_⟩ <;>
  simp (disch := decide +kernel) only [firstEnv,Arm64CiliumCallerConfigLdpXdpCall.resultEnv,Arm64CiliumCallerConfigLdpXdpCall.callEnv,
    Arm64CiliumCallerConfigLdpXdpPointer.pointerEnv,Arm64CiliumCallerConfigLdpReadHead.headEnv,Arm64CiliumCallerConfigLdpReadHead.routeEnv,
    Arm64CiliumCallerConfigLdpReadHead.srcEnv,Arm64CiliumCallerConfigLdpReadHead.tagEnv,CC.PTree.gss,CC.PTree.gso]

theorem secondEnv_facts (reached : CC.TempEnv) (tagCell regCell ctx result : CC.Block) (ofs resultOfs : CC.Integers.Ptrofs) :
    (secondEnv reached tagCell regCell ctx result ofs resultOfs).get ___a64_pm_slots__1 = reached.get ___a64_pm_slots__1 ∧
    (secondEnv reached tagCell regCell ctx result ofs resultOfs).get ___a64_pm_hi__1 = reached.get ___a64_pm_hi__1 ∧
    (secondEnv reached tagCell regCell ctx result ofs resultOfs).get ___a64_l_width__6 = reached.get ___a64_l_width__6 ∧
    (secondEnv reached tagCell regCell ctx result ofs resultOfs).get ___a64_pm_v0__1 = reached.get ___a64_pm_v0__1 ∧
    (secondEnv reached tagCell regCell ctx result ofs resultOfs).get ___a64_pm_v1__1 = some (.Vptr result resultOfs) := by
  refine ⟨?_,?_,?_,?_,?_⟩ <;>
  simp (disch := decide +kernel) only [secondEnv,Arm64CiliumCallerConfigLdpSecondXdpCall.resultEnv,Arm64CiliumCallerConfigLdpSecondXdpCall.callEnv,
    Arm64CiliumCallerConfigLdpSecondXdpPointer.pointerEnv,Arm64CiliumCallerConfigLdpSecondHead.headEnv,Arm64CiliumCallerConfigLdpSecondHead.routeEnv,
    Arm64CiliumCallerConfigLdpSecondHead.srcEnv,Arm64CiliumCallerConfigLdpSecondHead.tagEnv,CC.PTree.gss,CC.PTree.gso]

theorem mrtHeadEnv_facts (reached : CC.TempEnv) (cell : CC.Block) :
    (Arm64CiliumCallerConfigLdpMrtHead.headEnv reached cell).get ___a64_pm_slots__1 = reached.get ___a64_pm_slots__1 ∧
    (Arm64CiliumCallerConfigLdpMrtHead.headEnv reached cell).get ___a64_pm_hi__1 = reached.get ___a64_pm_hi__1 ∧
    (Arm64CiliumCallerConfigLdpMrtHead.headEnv reached cell).get ___a64_l_width__6 = reached.get ___a64_l_width__6 ∧
    (Arm64CiliumCallerConfigLdpMrtHead.headEnv reached cell).get ___a64_pm_v0__1 = reached.get ___a64_pm_v0__1 ∧
    (Arm64CiliumCallerConfigLdpMrtHead.headEnv reached cell).get ___a64_pm_v1__1 = reached.get ___a64_pm_v1__1 ∧
    (Arm64CiliumCallerConfigLdpMrtHead.headEnv reached cell).get ___a64_mrt_src__4 = some (.Vint 1) ∧
    (Arm64CiliumCallerConfigLdpMrtHead.headEnv reached cell).get ___a64_mrt_off__4 = some (.Vlong (0#64)) := by
  refine ⟨?_,?_,?_,?_,?_,?_,?_⟩ <;>
  simp (disch := decide +kernel) only [Arm64CiliumCallerConfigLdpMrtHead.headEnv,Arm64CiliumCallerConfigLdpMrtHead.srcEnv,
    Arm64CiliumCallerConfigLdpMrtHead.tagEnv,CC.PTree.gss,CC.PTree.gso]

open Arm64CiliumCallerConfigLdpPre (access post)
open Arm64CiliumCallerConfigLdpMrtRoute (afterPayload1)

/-- From the access dispatch of the pair load to the register writes: both context
reads, both value tags, the route and the payloads. The values read are the two
context-pointer results, the tags are the packet-data tag 2 and the packet-end tag 3,
the route mask is 3. -/
theorem body_run (e : CC.Env) (le : CC.TempEnv) (memory supplied1 supplied2 : CC.Mem) (k : CC.Cont)
    (tagTable tagCell xdpBlock abiB cellsTable regCell hb ctx result1 result2 : CC.Block)
    (ofs resultOfs1 resultOfs2 : CC.Integers.Ptrofs) (trace1 trace2 : CC.Trace)
    (tagBinding : e.get ___a64_tag_cells = some (tagTable,CC.tarray (CC.tptr CC.tuchar) 31))
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdpBlock,CC.tuchar))
    (abiBinding : e.get ___a64_sim_abi_kind = some (abiB,CC.tuchar))
    (cellsBinding : e.get ___a64_cells = some (cellsTable,CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (helperBinding : e.get ___a64_sim_helper_ctx = some (hb,CC.tptr CC.tvoid))
    (unshadowed : e.get _kprog_c_context_pointer = none)
    (f0 : Facts memory tagTable tagCell xdpBlock abiB cellsTable regCell hb ctx ofs)
    (f1 : Facts supplied1 tagTable tagCell xdpBlock abiB cellsTable regCell hb ctx ofs)
    (f2 : Facts supplied2 tagTable tagCell xdpBlock abiB cellsTable regCell hb ctx ofs)
    (load : le.get ___a64_pm_load__1 = some (.Vint 1))
    (slots : le.get ___a64_pm_slots__1 = some (.Vint 2))
    (hi : le.get ___a64_pm_hi__1 = some (.Vint 8))
    (width : le.get ___a64_l_width__6 = some (.Vint 8))
    (outcome1 : CC.externalCall Arm64CiliumCallerContext.effect ge.genv_genv.toSenv
      [.Vptr ctx ofs,.Vint (0#32),.Vint (0#32)] memory trace1 (.Vptr result1 resultOfs1) supplied1)
    (outcome2 : CC.externalCall Arm64CiliumCallerContext.effect ge.genv_genv.toSenv
      [.Vptr ctx ofs,.Vint (0#32),.Vint (CC.Integers.Int.repr 4)] supplied1 trace2 (.Vptr result2 resultOfs2) supplied2) :
    ∃ reached, CC.Star (CC.Step2 ge) (.State procedure access (.Kseq post k) e le memory) (CC.Eapp trace1 trace2)
      (.State procedure afterPayload1 (.Kseq post k) e reached supplied2) ∧
      reached.get ___a64_pm_v0__1 = some (.Vptr result1 resultOfs1) ∧
      reached.get ___a64_pm_v1__1 = some (.Vptr result2 resultOfs2) ∧
      reached.get ___a64_pm_mask__1 = some (.Vlong (3#64)) ∧
      reached.get ___a64_pm_t0__1 = some (.Vint 2) ∧
      reached.get ___a64_pm_t1__1 = some (.Vint 3) ∧
      reached.get ___a64_l_width__6 = some (.Vint 8) := by
  obtain ⟨reached1,s1,w1,l1,sl1,h1⟩ := Arm64CiliumCallerConfigLdpFirstRead.first_read e le memory supplied1
    tagTable tagCell xdpBlock cellsTable regCell ctx hb result1 ofs resultOfs1 k trace1 tagBinding f0.tagSlot f0.tag
    xdpBinding f0.xdpRead cellsBinding f0.cellsSlot f0.stored helperBinding f0.helperRead unshadowed load width outcome1
  obtain ⟨hs1,hh1,hw1,hv1⟩ := firstEnv_facts reached1 tagCell regCell ctx result1 ofs resultOfs1
  obtain ⟨reached2,s2,v0r,w2,sl2,h2⟩ := Arm64CiliumCallerConfigLdpSecondRead.second_read e
    (firstEnv reached1 tagCell regCell ctx result1 ofs resultOfs1) supplied1 supplied2
    tagTable tagCell xdpBlock cellsTable regCell ctx hb result2 ofs resultOfs2 (.Kseq post k) trace2 tagBinding f1.tagSlot f1.tag
    xdpBinding f1.xdpRead cellsBinding f1.cellsSlot f1.stored helperBinding f1.helperRead unshadowed
    (hs1.trans (sl1.trans slots)) (hh1.trans (h1.trans hi)) (hw1.trans w1) outcome2
  obtain ⟨c0s,c0h,c0w,c0v0,c0v1⟩ := secondEnv_facts reached2 tagCell regCell ctx result2 ofs resultOfs2
  let E2 := secondEnv reached2 tagCell regCell ctx result2 ofs resultOfs2
  have widthE2 : E2.get ___a64_l_width__6 = some (.Vint 8) := c0w.trans w2
  obtain ⟨n3,reached3,r3,w3,sl3,hi3,v03,v13⟩ := Arm64CiliumCallerConfigLdpMrtHead.head e E2 supplied2 tagTable tagCell
    (.Kseq post k) tagBinding f2.tagSlot f2.tag widthE2
  obtain ⟨m0s,m0h,m0w,m0v0,m0v1,msrc,moff⟩ := mrtHeadEnv_facts reached3 tagCell
  obtain ⟨n4,reached4,r4,t0,q4s,q4h,q4w,q4v0,q4v1⟩ := Arm64CiliumCallerConfigLdpMrtTag.first_tag e
    (Arm64CiliumCallerConfigLdpMrtHead.headEnv reached3 tagCell) supplied2 (.Kseq post k)
    abiB xdpBlock cellsTable regCell ctx hb ofs abiBinding f2.abiRead xdpBinding f2.xdpRead cellsBinding f2.cellsSlot
    f2.stored helperBinding f2.helperRead msrc moff
  have slots4 : reached4.get ___a64_pm_slots__1 = some (.Vint 2) :=
    q4s.trans (m0s.trans (sl3.trans (c0s.trans (sl2.trans (hs1.trans (sl1.trans slots))))))
  have hi4 : reached4.get ___a64_pm_hi__1 = some (.Vint 8) :=
    q4h.trans (m0h.trans (hi3.trans (c0h.trans (h2.trans (hh1.trans (h1.trans hi))))))
  have width4 : reached4.get ___a64_l_width__6 = some (.Vint 8) := q4w.trans (m0w.trans w3)
  have v04 : reached4.get ___a64_pm_v0__1 = some (.Vptr result1 resultOfs1) :=
    q4v0.trans (m0v0.trans (v03.trans (c0v0.trans (v0r.trans hv1))))
  have v14 : reached4.get ___a64_pm_v1__1 = some (.Vptr result2 resultOfs2) :=
    q4v1.trans (m0v1.trans (v13.trans c0v1))
  obtain ⟨n5,reached5,r5,t1,q5s,q5h,q5w,q5t0,q5v0,q5v1,q5l⟩ := Arm64CiliumCallerConfigLdpMrtSecondDone.second_tag e reached4
    supplied2 (.Kseq post k) tagTable tagCell abiB xdpBlock cellsTable regCell ctx hb ofs tagBinding f2.tagSlot f2.tag
    abiBinding f2.abiRead xdpBinding f2.xdpRead cellsBinding f2.cellsSlot f2.stored helperBinding f2.helperRead
    slots4 width4 hi4
  have width5 : reached5.get ___a64_l_width__6 = some (.Vint 8) := q5w.trans width4
  have t05 : reached5.get ___a64_pm_t0__1 = some (.Vint 2) := q5t0.trans t0
  obtain ⟨n6,reached6,r6,mask,p6t0,p6t1,p6v0,p6v1,p6w,p6s,p6h,p6l⟩ := Arm64CiliumCallerConfigLdpMrtRoute.route_run e reached5
    supplied2 (.Kseq post k) width5 t05 t1
  have t06 : reached6.get ___a64_pm_t0__1 = some (.Vint 2) := p6t0.trans t05
  have t16 : reached6.get ___a64_pm_t1__1 = some (.Vint 3) := p6t1.trans t1
  have v06 : reached6.get ___a64_pm_v0__1 = some (.Vptr result1 resultOfs1) :=
    p6v0.trans (q5v0.trans v04)
  have v16 : reached6.get ___a64_pm_v1__1 = some (.Vptr result2 resultOfs2) :=
    p6v1.trans (q5v1.trans v14)
  obtain ⟨n7,reached7,r7,o7v0,o7v1,o7mask,o7t0,o7t1,o7w,o7s,o7h,o7l⟩ := Arm64CiliumCallerConfigLdpPayload.payload_run e reached6
    supplied2 (.Kseq post k) _ _ t06 t16 v06 v16
  refine ⟨reached7,?_,o7v0,o7v1,o7mask.trans mask,o7t0,o7t1,o7w.trans (p6w.trans width5)⟩
  have all := star_trans s1 (star_trans s2 (star_trans r3.sound (star_trans r4.sound (star_trans r5.sound
    (star_trans r6.sound r7.sound)))))
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using all

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpBody
