import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddLink
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpLabel24
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpResult

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSequence
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

/-- After the last statement of label 20 the original program continues with `goto arm64_l_24`,
which resolves to the label 24 statement. -/
theorem to_label24 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (K : CC.Cont) :
    ∃ n K', InternalRun ge n
      (.State procedure .Sskip (Arm64CiliumCallerConfigByteSecondLabel20.landing K) e le memory)
      (.State procedure Arm64CiliumCallerConfigLdpLabel24.landed (Arm64CiliumCallerConfigLdpLabel24.landing K') e le memory) := by
  have step : ∃ C, InternalRun ge 2
      (.State procedure .Sskip (Arm64CiliumCallerConfigByteSecondLabel20.landing K) e le memory)
      (.State procedure (.Sgoto _arm64_l_24) C e le memory) :=
    ⟨_,.step trivial (CC.doStep_sound _ _ _ _ rfl) (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))⟩
  obtain ⟨C,step⟩ := step
  exact ⟨_,CC.callCont C,step.trans (Arm64CiliumCallerConfigLdpLabel24.goto e le memory C)⟩

open Arm64CiliumCallerConfigLdpWrite (Stores)
open Arm64CiliumCallerConfigLdpBody (Facts)

/-- Labels 20 and 24 in sequence (`ldp x9, x8, [x19]` then `add x12, x9, #14`): the whole Clight run of
the pair load with numeric provider results (X9 = result1 with tag 2, X8 = result2 with tag 3), the
`goto` of the original program, and the whole run of the add on the numeric X9. The final memory holds
the register 12 cells (result1 + 14, tag 2), and the entry readers return that value for register 12. -/
theorem labels_20_24 {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    (le : CC.TempEnv) (memory supplied1 supplied2 : CC.Mem) (K : CC.Cont)
    (tagTable tagCell xdpBlock abiB cellsTable regCell hb ctx : CC.Block)
    (result1 result2 : CC.Integers.Int64) (ofs : CC.Integers.Ptrofs) (trace1 trace2 : CC.Trace)
    (tagBinding : e.get ___a64_tag_cells = some (tagTable,CC.tarray (CC.tptr CC.tuchar) 31))
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdpBlock,CC.tuchar))
    (abiBinding : e.get ___a64_sim_abi_kind = some (abiB,CC.tuchar))
    (cellsBinding : e.get ___a64_cells = some (cellsTable,CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (helperBinding : e.get ___a64_sim_helper_ctx = some (hb,CC.tptr CC.tvoid))
    (unshadowed : e.get _kprog_c_context_pointer = none)
    (f0 : Facts memory tagTable tagCell xdpBlock abiB cellsTable regCell hb ctx ofs)
    (f1 : Facts supplied1 tagTable tagCell xdpBlock abiB cellsTable regCell hb ctx ofs)
    (f2 : Facts supplied2 tagTable tagCell xdpBlock abiB cellsTable regCell hb ctx ofs)
    (outcome1 : CC.externalCall Arm64CiliumCallerContext.effect ge.genv_genv.toSenv
      [.Vptr ctx ofs,.Vint (0#32),.Vint (0#32)] memory trace1 (.Vlong result1) supplied1)
    (outcome2 : CC.externalCall Arm64CiliumCallerContext.effect ge.genv_genv.toSenv
      [.Vptr ctx ofs,.Vint (0#32),.Vint (CC.Integers.Int.repr 4)] supplied1 trace2 (.Vlong result2) supplied2)
    (entry sp wordTable tagTable' wc9 tc9 wc8 tc8 wc12 tc12 : CC.Block) (oldSP : CC.Val)
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (free : e.get _kprog_arm64_program_write_pointer = none)
    (freeRead : e.get _kprog_arm64_program_read = none)
    (freeSource : e.get _kprog_arm64_alu_source = none)
    (freeTag : e.get _kprog_arm64_program_tag = none)
    (freePointer : e.get _kprog_arm64_program_pointer = none)
    (spPointer : CC.Mem.load .Mint64 supplied2 entry 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 supplied2 sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 supplied2 entry 0 = some (.Vptr wordTable 0))
    (tagRoot : CC.Mem.load .Mint64 supplied2 entry 8 = some (.Vptr tagTable' 0))
    (wordSlot9 : CC.Mem.load .Mint64 supplied2 wordTable 72 = some (.Vptr wc9 0))
    (tagSlot9 : CC.Mem.load .Mint64 supplied2 tagTable' 72 = some (.Vptr tc9 0))
    (wordSlot8 : CC.Mem.load .Mint64 supplied2 wordTable 64 = some (.Vptr wc8 0))
    (tagSlot8 : CC.Mem.load .Mint64 supplied2 tagTable' 64 = some (.Vptr tc8 0))
    (wordSlot12 : CC.Mem.load .Mint64 supplied2 wordTable 96 = some (.Vptr wc12 0))
    (tagSlot12 : CC.Mem.load .Mint64 supplied2 tagTable' 96 = some (.Vptr tc12 0))
    (wr9 : CC.Mem.validAccess supplied2 .Mint64 wc9 0 .Writable = true)
    (tr9 : CC.Mem.validAccess supplied2 .Mint8unsigned tc9 0 .Writable = true)
    (wr8 : CC.Mem.validAccess supplied2 .Mint64 wc8 0 .Writable = true)
    (tr8 : CC.Mem.validAccess supplied2 .Mint8unsigned tc8 0 .Writable = true)
    (wr12 : CC.Mem.validAccess supplied2 .Mint64 wc12 0 .Writable = true)
    (tr12 : CC.Mem.validAccess supplied2 .Mint8unsigned tc12 0 .Writable = true)
    (entry9w : entry ≠ wc9) (entry9t : entry ≠ tc9) (entry8w : entry ≠ wc8) (entry8t : entry ≠ tc8)
    (entry12w : entry ≠ wc12) (entry12t : entry ≠ tc12)
    (sp9w : sp ≠ wc9) (sp9t : sp ≠ tc9) (sp8w : sp ≠ wc8) (sp8t : sp ≠ tc8)
    (wt9w : wordTable ≠ wc9) (wt9t : wordTable ≠ tc9) (wt8w : wordTable ≠ wc8) (wt8t : wordTable ≠ tc8)
    (wt12w : wordTable ≠ wc12) (wt12t : wordTable ≠ tc12)
    (tt9w : tagTable' ≠ wc9) (tt9t : tagTable' ≠ tc9) (tt8w : tagTable' ≠ wc8) (tt8t : tagTable' ≠ tc8)
    (tt12w : tagTable' ≠ wc12) (tt12t : tagTable' ≠ tc12)
    (w9t9 : wc9 ≠ tc9) (w9w8 : wc9 ≠ wc8) (w9t8 : wc9 ≠ tc8) (t9w8 : tc9 ≠ wc8) (t9t8 : tc9 ≠ tc8)
    (w8t8 : wc8 ≠ tc8) (w12t12 : wc12 ≠ tc12) :
    ∃ effect1 : Stores supplied2 wc9 tc9 (.Vlong result1) 2,
    ∃ effect2 : Stores effect1.after wc8 tc8 (.Vlong result2) 3,
    ∃ effect12 : Stores effect2.after wc12 tc12 (.Vlong (result1+14)) 2,
    ∃ reached K', CC.Star (CC.Step2 ge)
      (.State procedure Arm64CiliumCallerConfigByteSecondLabel20.landed
        (Arm64CiliumCallerConfigByteSecondLabel20.landing K) e le memory)
      (CC.Eapp trace1 trace2)
      (.State procedure .Sskip (Arm64CiliumCallerConfigLdpLabel24.landing K') e reached effect12.after) ∧
    Arm64EntryMemory.gpr effect12.after.nextblock effect12.after (.Vptr entry 0) 12 =
      some (.Vlong (result1+14),.Vint 2) := by
  obtain ⟨effect1,effect2,reached,run20⟩ := Arm64CiliumCallerConfigLdpLink.instruction_run entered le memory supplied1 supplied2
    (Arm64CiliumCallerConfigByteSecondLabel20.landing K) tagTable tagCell xdpBlock abiB cellsTable regCell hb ctx result1 result2 ofs
    trace1 trace2 tagBinding xdpBinding abiBinding cellsBinding helperBinding unshadowed f0 f1 f2 outcome1 outcome2
    entry sp wordTable tagTable' wc9 tc9 wc8 tc8 oldSP entryBinding free spPointer spRead wordRoot tagRoot
    wordSlot9 tagSlot9 wordSlot8 tagSlot8 wr9 tr9 wr8 tr8 entry9w tt9w entry8w tt8w entry9t sp9w sp9t wt9w wt9t tt9t
  obtain ⟨gpr9,_⟩ := Arm64CiliumCallerConfigLdpResult.post_gpr effect1 effect2 wordRoot tagRoot wordSlot9 tagSlot9
    wordSlot8 tagSlot8 entry9w entry9t entry8w entry8t wt9w wt9t wt8w wt8t tt9w tt9t tt8w tt8t w9t9 w9w8 w9t8 t9w8 t9t8 w8t8
  have lift : ∀ b chunk o, b ≠ wc9 → b ≠ tc9 → b ≠ wc8 → b ≠ tc8 →
      CC.Mem.load chunk effect2.after b o = CC.Mem.load chunk supplied2 b o :=
    fun b chunk o h1 h2 h3 h4 =>
      (Arm64CiliumCallerConfigLdpResult.frame effect2 b h3 h4 chunk o).trans
        (Arm64CiliumCallerConfigLdpResult.frame effect1 b h1 h2 chunk o)
  have spPointer' : CC.Mem.load .Mint64 effect2.after entry 40 = some (.Vptr sp 0) :=
    (lift entry .Mint64 40 entry9w entry9t entry8w entry8t).trans spPointer
  have spRead' : CC.Mem.load .Mint64 effect2.after sp 0 = some oldSP :=
    (lift sp .Mint64 0 sp9w sp9t sp8w sp8t).trans spRead
  have wordRoot' : CC.Mem.load .Mint64 effect2.after entry 0 = some (.Vptr wordTable 0) :=
    (lift entry .Mint64 0 entry9w entry9t entry8w entry8t).trans wordRoot
  have tagRoot' : CC.Mem.load .Mint64 effect2.after entry 8 = some (.Vptr tagTable' 0) :=
    (lift entry .Mint64 8 entry9w entry9t entry8w entry8t).trans tagRoot
  have wordSlot' : CC.Mem.load .Mint64 effect2.after wordTable 96 = some (.Vptr wc12 0) :=
    (lift wordTable .Mint64 96 wt9w wt9t wt8w wt8t).trans wordSlot12
  have tagSlot' : CC.Mem.load .Mint64 effect2.after tagTable' 96 = some (.Vptr tc12 0) :=
    (lift tagTable' .Mint64 96 tt9w tt9t tt8w tt8t).trans tagSlot12
  have wordRight : CC.Mem.validAccess effect2.after .Mint64 wc12 0 .Writable = true :=
    ((Arm64CiliumCallerConfigLdpDone.valid effect2 .Mint64 wc12 0 .Writable).trans
      (Arm64CiliumCallerConfigLdpDone.valid effect1 .Mint64 wc12 0 .Writable)).trans wr12
  have tagRight : CC.Mem.validAccess effect2.after .Mint8unsigned tc12 0 .Writable = true :=
    ((Arm64CiliumCallerConfigLdpDone.valid effect2 .Mint8unsigned tc12 0 .Writable).trans
      (Arm64CiliumCallerConfigLdpDone.valid effect1 .Mint8unsigned tc12 0 .Writable)).trans tr12
  obtain ⟨n1,K',goto24⟩ := to_label24 e reached effect2.after K
  obtain ⟨effect12,reached2,run24⟩ := Arm64CiliumCallerConfigLdpAddLink.instruction_run entered reached effect2.after (Arm64CiliumCallerConfigLdpLabel24.landing K')
    entry sp wordTable tagTable' wc12 tc12 result1 oldSP entryBinding freeRead freeSource freeTag freePointer free
    gpr9 spPointer' spRead' wordRoot' wordSlot' tagRoot' tagSlot' wordRight tagRight entry12w tt12w
  refine ⟨effect1,effect2,effect12,reached2,K',?_,?_⟩
  · have all := star_trans run20 (star_trans goto24.sound run24)
    simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using all
  · exact Arm64CiliumCallerConfigLdpAddLink.post_gpr12 effect12 wordRoot' tagRoot' wordSlot' tagSlot'
      entry12w entry12t wt12w wt12t tt12w tt12t w12t12

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSequence
