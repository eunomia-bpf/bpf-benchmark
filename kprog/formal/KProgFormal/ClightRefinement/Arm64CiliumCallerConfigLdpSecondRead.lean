import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSecondXdpCall

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSecondRead
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpComponent
open Arm64CiliumCallerConfigLdpReadHead (rest)
open Arm64CiliumCallerConfigLdpSecondHead (xdp setV0 afterSecond loopCont headEnv)
open Arm64CiliumCallerConfigLdpSecondXdpCall (resultEnv)

/-- Leaving the second MEM_READ_INTO loop: the value read is copied to the second
value slot, the loop breaks, and the statements after the second read follow. -/
theorem done (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (value : CC.Val) (k : CC.Cont)
    (read : le.get ___a64_memory_value__5 = some value) :
    ∃ n, InternalRun ge n
      (.State procedure .Sskip (.Kloop1 xdp .Sbreak (.Kseq setV0 (loopCont k))) e le memory)
      (.State procedure afterSecond k e (le.set ___a64_pm_v1__1 value) memory) := by
  ldp_walk [] [] [read]

private theorem headEnv_off (reached : CC.TempEnv) (cell : CC.Block) :
    (headEnv reached cell).get ___a64_memory_off__5 = some (.Vlong (8#64)) := by
  simp (disch := decide +kernel) only [Arm64CiliumCallerConfigLdpSecondHead.headEnv,Arm64CiliumCallerConfigLdpSecondHead.routeEnv,
    Arm64CiliumCallerConfigLdpSecondHead.srcEnv,Arm64CiliumCallerConfigLdpSecondHead.tagEnv,CC.PTree.gss,CC.PTree.gso]

private theorem headEnv_width (reached : CC.TempEnv) (cell : CC.Block)
    (width : reached.get ___a64_l_width__6 = some (.Vint (8#32))) :
    (headEnv reached cell).get ___a64_l_width__6 = some (.Vint (8#32)) := by
  simp (disch := decide +kernel) only [Arm64CiliumCallerConfigLdpSecondHead.headEnv,Arm64CiliumCallerConfigLdpSecondHead.routeEnv,
    Arm64CiliumCallerConfigLdpSecondHead.srcEnv,Arm64CiliumCallerConfigLdpSecondHead.tagEnv,CC.PTree.gso]
  exact width

/-- The temporaries after the second read of the pair load. -/
noncomputable def secondEnv (reached : CC.TempEnv) (tagCell regCell ctx result : CC.Block)
    (ofs resultOfs : CC.Integers.Ptrofs) : CC.TempEnv :=
  (resultEnv (headEnv reached tagCell) regCell ctx ofs result resultOfs).set ___a64_pm_v1__1 (.Vptr result resultOfs)

/-- From the second-read statement with two slots, high offset 8 and width 8:
address offset 8, the tag-1 read of register 19, the ABI-context source, the XDP
route and the context access of the second read (data_end, same dynamic adapter
outcome and trace), up to the statements after the second read. -/
theorem second_read (e : CC.Env) (le : CC.TempEnv) (memory supplied : CC.Mem)
    (tagTable tagCell xdpBlock cellsTable regCell ctx hb result : CC.Block)
    (ofs resultOfs : CC.Integers.Ptrofs) (k : CC.Cont) (trace : CC.Trace)
    (tagBinding : e.get ___a64_tag_cells = some (tagTable,CC.tarray (CC.tptr CC.tuchar) 31))
    (tagSlot : CC.Mem.load .Mint64 memory tagTable 152 = some (.Vptr tagCell 0))
    (tag : CC.Mem.load .Mint8unsigned memory tagCell 0 = some (.Vint 1))
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdpBlock,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned memory xdpBlock 0 = some (.Vint 1))
    (cellsBinding : e.get ___a64_cells = some (cellsTable,CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (cellsSlot : CC.Mem.load .Mint64 memory cellsTable 152 = some (.Vptr regCell 0))
    (stored : CC.Mem.load .Mint64 memory regCell 0 = some (.Vptr ctx ofs))
    (helperBinding : e.get ___a64_sim_helper_ctx = some (hb,CC.tptr CC.tvoid))
    (helperRead : CC.Mem.load .Mint64 memory hb 0 = some (.Vptr ctx ofs))
    (unshadowed : e.get _kprog_c_context_pointer = none)
    (slots : le.get ___a64_pm_slots__1 = some (.Vint 2))
    (hi : le.get ___a64_pm_hi__1 = some (.Vint 8))
    (width : le.get ___a64_l_width__6 = some (.Vint 8))
    (outcome : CC.externalCall Arm64CiliumCallerContext.effect ge.genv_genv.toSenv
      [.Vptr ctx ofs,.Vint (0#32),.Vint (CC.Integers.Int.repr 4)] memory trace (.Vptr result resultOfs) supplied) :
    ∃ reached, CC.Star (CC.Step2 ge) (.State procedure rest k e le memory) trace
      (.State procedure afterSecond k e (secondEnv reached tagCell regCell ctx result ofs resultOfs) supplied) ∧
      reached.get ___a64_pm_v0__1 = le.get ___a64_pm_v0__1 ∧ reached.get ___a64_l_width__6 = some (.Vint 8) ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧ reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 := by
  obtain ⟨n1,reached,r1,fw,fv0,fs,fh⟩ := Arm64CiliumCallerConfigLdpSecondHead.head e le memory tagTable tagCell xdpBlock k
    tagBinding tagSlot tag xdpBinding xdpRead slots hi width
  have run := Arm64CiliumCallerConfigLdpSecondXdpCall.execute e (headEnv reached tagCell) memory supplied cellsTable regCell ctx hb result
    ofs resultOfs (.Kloop1 xdp .Sbreak (.Kseq setV0 (loopCont k))) trace cellsBinding cellsSlot stored
    helperBinding helperRead (headEnv_off reached tagCell) (headEnv_width reached tagCell fw) unshadowed outcome
  obtain ⟨n3,r3⟩ := done e (resultEnv (headEnv reached tagCell) regCell ctx ofs result resultOfs) supplied (.Vptr result resultOfs) k
    (CC.PTree.gss _ _ _)
  refine ⟨reached,?_,fv0,fw,fs,fh⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil,secondEnv] using
    star_trans r1.sound (star_trans run r3.sound)

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSecondRead
