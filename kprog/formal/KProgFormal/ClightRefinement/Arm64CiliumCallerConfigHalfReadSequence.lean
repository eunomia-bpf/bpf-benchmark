import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfDataRead

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfReadSequence
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)
open Arm64CiliumCallerConfigHalfPre

variable (world : CC.CGenv)

private noncomputable def loopCont (k : CC.Cont) : CC.Cont :=
  .Kloop1 Arm64CiliumCallerConfigHalfReadHead.body .Sbreak
    (.Kseq Arm64CiliumCallerConfigHalfReadHead.rest k)
private noncomputable def afterTag : CC.Stmt :=
  .Ssequence Arm64CiliumCallerConfigHalfReadHead.srcLoop Arm64CiliumCallerConfigHalfDataSelect.readTail
private noncomputable def afterOff : CC.Stmt :=
  .Ssequence Arm64CiliumCallerConfigHalfReadHead.tagLoop afterTag
private noncomputable def afterMbo : CC.Stmt :=
  .Ssequence Arm64CiliumCallerConfigHalfReadHead.setOff afterOff

noncomputable def prefixEnv (le : CC.TempEnv) (tagCell : CC.Block) : CC.TempEnv :=
  Arm64CiliumCallerConfigHalfReadHead.srcEnv (Arm64CiliumCallerConfigHalfReadHead.tagEnv
    ((Arm64CiliumCallerConfigHalfReadHead.mboEnv (Arm64CiliumCallerConfigHalfPre.resultEnv le)).set
      ___a64_memory_off__6 (.Vlong 12)) tagCell)
noncomputable def resultEnv (le : CC.TempEnv) (tagCell cell src : CC.Block) (xdp abi lo hi : CC.Byte) : CC.TempEnv :=
  Arm64CiliumCallerConfigHalfDataRead.resultEnv (Arm64CiliumCallerConfigHalfDataPointer.resultEnv
    (Arm64CiliumCallerConfigHalfDataSelect.resultEnv (prefixEnv le tagCell) xdp abi) cell src) lo hi

private theorem enterSeq (a b : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun world 1 (.State procedure (.Ssequence a b) k e le memory)
      (.State procedure a (.Kseq b k) e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem skipSeq (a : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun world 1 (.State procedure .Sskip (.Kseq a k) e le memory)
      (.State procedure a k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

/-- From the original zero-fault instruction tail, execute the pre-access
tests, address/tag/source setup and the complete real packet read. The same
source bytes and storebytes effect reach the original result-tag loop. -/
theorem execute (cell_lookup : world.genv_cenv.get _arm64_sim_gpr =
      some Arm64CiliumCallerConfigHalfDataPointer.cellComposite)
    (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (xdpBlock abiBlock tagTable tagCell words cell src dst : CC.Block) (xdp abi lo hi : CC.Byte)
    (clear : le.get ___a64_load_fault__2 = some (.Vint 0))
    (width : le.get ___a64_l_width__9 = some (.Vint 2))
    (tagBinding : e.get ___a64_tag_cells = some (tagTable,CC.tarray (CC.tptr CC.tuchar) 31))
    (tagSlot : CC.Mem.load .Mint64 memory tagTable 72 = some (.Vptr tagCell 0))
    (tag : CC.Mem.load .Mint8unsigned memory tagCell 0 = some (.Vint 2))
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdpBlock,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned memory xdpBlock 0 = some (.Vint (xdp.setWidth 32)))
    (abiBinding : e.get ___a64_sim_abi_kind = some (abiBlock,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned memory abiBlock 0 = some (.Vint (abi.setWidth 32)))
    (binding : e.get ___a64_cells = some (words,CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (slot : CC.Mem.load .Mint64 memory words 72 = some (.Vptr cell 0))
    (stored : CC.Mem.load .Mint64 memory cell 0 = some (.Vptr src 0))
    (read : CC.Mem.loadbytes memory src 12 2 = some [.Byte lo,.Byte hi])
    (right : CC.Mem.validAccess memory .Mint16unsigned dst 0 .Writable = true)
    (localBinding : e.get ___kprog_c_load_value__89 = some (dst,CC.tushort)) :
    ∃ effect : Arm64CiliumCallerConfigHalfCopy.Stores memory src dst,
      effect.lo = .Byte lo ∧ effect.hi = .Byte hi ∧
      CC.Star (CC.Step2 world) (.State procedure s_trusted_arm64_arm64_sim_xdp_1505 k e le memory) CC.E0
        (.State procedure Arm64CiliumCallerConfigHalfReadHead.rest k e
          (resultEnv le tagCell cell src xdp abi lo hi) effect.after) := by
  let ready := Arm64CiliumCallerConfigHalfPre.resultEnv le
  let addressed := Arm64CiliumCallerConfigHalfReadHead.mboEnv ready
  let offsetEnv := addressed.set ___a64_memory_off__6 (.Vlong 12)
  let tagged := Arm64CiliumCallerConfigHalfReadHead.tagEnv offsetEnv tagCell
  let selected := Arm64CiliumCallerConfigHalfReadHead.srcEnv tagged
  obtain ⟨np,pre⟩ := Arm64CiliumCallerConfigHalfPre.execute world e le memory k clear
  have enter : InternalRun world 3
      (.State procedure Arm64CiliumCallerConfigHalfPre.access k e ready memory)
      (.State procedure Arm64CiliumCallerConfigHalfReadHead.mbo (.Kseq afterMbo (loopCont k)) e ready memory) := by
    half_walk [] [] []
  obtain ⟨nm,mbo⟩ := Arm64CiliumCallerConfigHalfReadHead.mbo_run world e ready memory (.Kseq afterMbo (loopCont k))
  obtain ⟨no,writeOffset⟩ := Arm64CiliumCallerConfigHalfReadHead.setOff_run world e addressed memory
    (.Kseq afterOff (loopCont k)) (Arm64CiliumCallerConfigHalfReadHead.mbo_value ready)
  have off := (skipSeq world afterMbo (loopCont k) e addressed memory).trans
    ((enterSeq world Arm64CiliumCallerConfigHalfReadHead.setOff afterOff (loopCont k) e addressed memory).trans
      (writeOffset.trans ((skipSeq world afterOff (loopCont k) e offsetEnv memory).trans
        (enterSeq world Arm64CiliumCallerConfigHalfReadHead.tagLoop afterTag (loopCont k) e offsetEnv memory))))
  obtain ⟨nt,tags⟩ := Arm64CiliumCallerConfigHalfReadHead.tag_run world e offsetEnv memory tagTable tagCell
    (.Kseq afterTag (loopCont k)) tagBinding tagSlot tag
  have toSource := (skipSeq world afterTag (loopCont k) e tagged memory).trans
    (enterSeq world Arm64CiliumCallerConfigHalfReadHead.srcLoop
      Arm64CiliumCallerConfigHalfDataSelect.readTail (loopCont k) e tagged memory)
  have tagRead : tagged.get ___a64_memory_tag__6 = some (.Vint 2) := by
    simp only [tagged,Arm64CiliumCallerConfigHalfReadHead.tagEnv,CC.PTree.gss]
  obtain ⟨ns,source⟩ := Arm64CiliumCallerConfigHalfReadHead.src_run world e tagged memory
    (.Kseq Arm64CiliumCallerConfigHalfDataSelect.readTail (loopCont k)) tagRead
  have toRead : InternalRun world 1
      (.State procedure .Sskip (.Kseq Arm64CiliumCallerConfigHalfDataSelect.readTail (loopCont k)) e selected memory)
      (.State procedure Arm64CiliumCallerConfigHalfDataSelect.readTail (loopCont k) e selected memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have actualWidth : selected.get ___a64_l_width__9 = some (.Vint 2) := by
    simp (disch := decide +kernel) only [selected,tagged,offsetEnv,addressed,ready,
      Arm64CiliumCallerConfigHalfReadHead.srcEnv,Arm64CiliumCallerConfigHalfReadHead.tagEnv,
      CC.PTree.gso,Arm64CiliumCallerConfigHalfReadHead.mbo_width,Arm64CiliumCallerConfigHalfPre.width_frame]
    exact width
  have actualOffset : selected.get ___a64_memory_off__6 = some (.Vlong 12) := by
    simp (disch := decide +kernel) only [selected,tagged,offsetEnv,
      Arm64CiliumCallerConfigHalfReadHead.srcEnv,Arm64CiliumCallerConfigHalfReadHead.tagEnv,CC.PTree.gso,CC.PTree.gss]
  have actualTag : selected.get ___a64_memory_tag__6 = some (.Vint 2) := by
    simp (disch := decide +kernel) only [selected,Arm64CiliumCallerConfigHalfReadHead.srcEnv,CC.PTree.gso]
    exact tagRead
  have actualSource : selected.get ___a64_memory_source__6 = some (.Vint 3) := CC.PTree.gss _ _ _
  obtain ⟨effect,low,high,data⟩ := Arm64CiliumCallerConfigHalfDataRead.execute world cell_lookup e selected memory
    (loopCont k) xdpBlock abiBlock words cell src dst xdp abi lo hi xdpBinding xdpRead abiBinding abiRead
    actualTag actualSource binding slot stored actualWidth actualOffset read right localBinding
  have leave : InternalRun world 3
      (.State procedure .Sskip (loopCont k) e (resultEnv le tagCell cell src xdp abi lo hi) effect.after)
      (.State procedure Arm64CiliumCallerConfigHalfReadHead.rest k e
        (resultEnv le tagCell cell src xdp abi lo hi) effect.after) := by
    half_walk [] [] []
  refine ⟨effect,low,high,?_⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using
    star_trans (pre.trans (enter.trans (mbo.trans (off.trans (tags.trans (toSource.trans (source.trans toRead))))))).sound
      (star_trans data leave.sound)

/-- The same composed packet read exposes its actual loaded scalar. -/
theorem value (le : CC.TempEnv) (tagCell cell src : CC.Block) (xdp abi lo hi : CC.Byte) :
    (resultEnv le tagCell cell src xdp abi lo hi).get ___a64_load_value__2 =
      some (.Vlong (Arm64CiliumCallerConfigHalfCopyRead.widened lo hi)) := by
  simp only [resultEnv,Arm64CiliumCallerConfigHalfDataRead.resultEnv,CC.PTree.gss]

/-- All original packet-read temporaries preserve the instruction width. -/
theorem width (le : CC.TempEnv) (tagCell cell src : CC.Block) (xdp abi lo hi : CC.Byte) :
    (resultEnv le tagCell cell src xdp abi lo hi).get ___a64_l_width__9 =
      le.get ___a64_l_width__9 := by
  simp (disch := decide +kernel) only [resultEnv,prefixEnv,
    Arm64CiliumCallerConfigHalfDataRead.resultEnv,Arm64CiliumCallerConfigHalfDataRead.pointer_env,
    Arm64CiliumCallerConfigHalfDataRead.select_env,Arm64CiliumCallerConfigHalfCopyRead.resultEnv,
    Arm64CiliumCallerConfigHalfReadHead.srcEnv,Arm64CiliumCallerConfigHalfReadHead.tagEnv,
    Arm64CiliumCallerConfigHalfReadHead.mboEnv,Arm64CiliumCallerConfigHalfPre.resultEnv,
    CC.PTree.gso]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfReadSequence
