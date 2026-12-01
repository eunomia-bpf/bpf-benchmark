import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpXdpCall

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpFirstRead
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpComponent
open Arm64CiliumCallerConfigLdpReadHead (xdp setV0 rest loopCont headEnv)
open Arm64CiliumCallerConfigLdpXdpCall (resultEnv)

/-- Leaving the first MEM_READ_INTO loop: the value read is copied to the first
value slot, the loop breaks, and the second-read statement `rest` follows. -/
theorem done (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (value : CC.Val) (k : CC.Cont)
    (read : le.get ___a64_memory_value__4 = some value) :
    ∃ n, InternalRun ge n
      (.State procedure .Sskip (.Kloop1 xdp .Sbreak (.Kseq setV0 (loopCont k))) e le memory)
      (.State procedure rest (.Kseq Arm64CiliumCallerConfigLdpPre.post k) e (le.set ___a64_pm_v0__1 value) memory) := by
  ldp_walk [] [] [read]

private theorem headEnv_off (reached : CC.TempEnv) (cell : CC.Block) :
    (headEnv reached cell).get ___a64_memory_off__4 = some (.Vlong (0#64)) := by
  simp (disch := decide +kernel) only [Arm64CiliumCallerConfigLdpReadHead.headEnv,Arm64CiliumCallerConfigLdpReadHead.routeEnv,
    Arm64CiliumCallerConfigLdpReadHead.srcEnv,Arm64CiliumCallerConfigLdpReadHead.tagEnv,CC.PTree.gss,CC.PTree.gso]

private theorem headEnv_width (reached : CC.TempEnv) (cell : CC.Block)
    (width : reached.get ___a64_l_width__6 = some (.Vint (8#32))) :
    (headEnv reached cell).get ___a64_l_width__6 = some (.Vint (8#32)) := by
  simp (disch := decide +kernel) only [Arm64CiliumCallerConfigLdpReadHead.headEnv,Arm64CiliumCallerConfigLdpReadHead.routeEnv,
    Arm64CiliumCallerConfigLdpReadHead.srcEnv,Arm64CiliumCallerConfigLdpReadHead.tagEnv,CC.PTree.gso]
  exact width

/-- The temporaries after the first read of the pair load. -/
noncomputable def firstEnv (reached : CC.TempEnv) (tagCell regCell ctx result : CC.Block)
    (ofs resultOfs : CC.Integers.Ptrofs) : CC.TempEnv :=
  (resultEnv (headEnv reached tagCell) regCell ctx ofs result resultOfs).set ___a64_pm_v0__1 (.Vptr result resultOfs)

/-- From the access dispatch with pm_load = 1 through the first MEM_READ_INTO:
address offset 0, the tag-1 read of register 19, the ABI-context source, the XDP
route and the context access (same dynamic adapter outcome and trace), up to the
second-read statement. -/
theorem first_read (e : CC.Env) (le : CC.TempEnv) (memory supplied : CC.Mem)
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
    (load : le.get ___a64_pm_load__1 = some (.Vint 1))
    (width : le.get ___a64_l_width__6 = some (.Vint 8))
    (outcome : CC.externalCall Arm64CiliumCallerContext.effect ge.genv_genv.toSenv
      [.Vptr ctx ofs,.Vint (0#32),.Vint (0#32)] memory trace (.Vptr result resultOfs) supplied) :
    ∃ reached, CC.Star (CC.Step2 ge)
      (.State procedure Arm64CiliumCallerConfigLdpPre.access (.Kseq Arm64CiliumCallerConfigLdpPre.post k) e le memory) trace
      (.State procedure rest (.Kseq Arm64CiliumCallerConfigLdpPre.post k) e
        (firstEnv reached tagCell regCell ctx result ofs resultOfs) supplied) ∧
      reached.get ___a64_l_width__6 = some (.Vint 8) ∧ reached.get ___a64_pm_load__1 = some (.Vint 1) ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 := by
  obtain ⟨n1,reached,r1,fw,fl,fs,fh⟩ := Arm64CiliumCallerConfigLdpReadHead.head e le memory tagTable tagCell xdpBlock k
    tagBinding tagSlot tag xdpBinding xdpRead load width
  have run := Arm64CiliumCallerConfigLdpXdpCall.execute e (headEnv reached tagCell) memory supplied cellsTable regCell ctx hb result
    ofs resultOfs (loopCont k |> fun c => .Kseq setV0 c |> fun c => CC.Cont.Kloop1 xdp .Sbreak c) trace cellsBinding cellsSlot stored
    helperBinding helperRead (headEnv_off reached tagCell) (headEnv_width reached tagCell fw) unshadowed outcome
  obtain ⟨n3,r3⟩ := done e (resultEnv (headEnv reached tagCell) regCell ctx ofs result resultOfs) supplied (.Vptr result resultOfs) k
    (CC.PTree.gss _ _ _)
  refine ⟨reached,?_,fw,fl,fs,fh⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil,firstEnv] using
    star_trans r1.sound (star_trans run r3.sound)

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpFirstRead
