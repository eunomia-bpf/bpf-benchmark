import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSequence28
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpJccFlags

set_option Elab.async false
set_option maxRecDepth 10000
set_option maxHeartbeats 800000

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSequence2c
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpWrite (Stores)
open Arm64CiliumCallerConfigLdpBody (Facts)

theorem labels_20_2c {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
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
    (entry sp wordTable tagTable' wc9 tc9 wc8 tc8 wc12 tc12 bz bn bc bv : CC.Block) (oldSP : CC.Val)
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (free : e.get _kprog_arm64_program_write_pointer = none)
    (freeRead : e.get _kprog_arm64_program_read = none)
    (freeSource : e.get _kprog_arm64_alu_source = none)
    (freeTag : e.get _kprog_arm64_program_tag = none)
    (freeModified : e.get _kprog_arm64_program_modified = none)
    (freeCondition : e.get _kprog_arm64_program_condition = none)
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
    (w8t8 : wc8 ≠ tc8) (w12t12 : wc12 ≠ tc12)
    (w8w12 : wc8 ≠ wc12) (w8t12 : wc8 ≠ tc12) (t8w12 : tc8 ≠ wc12) (t8t12 : tc8 ≠ tc12)
    (zBinding : e.get ___a64_z = some (bz,CC.tuchar)) (nBinding : e.get ___a64_n = some (bn,CC.tuchar))
    (cBinding : e.get ___a64_c = some (bc,CC.tuchar)) (vBinding : e.get ___a64_v = some (bv,CC.tuchar))
    (zn : bz ≠ bn) (zc : bz ≠ bc) (zv : bz ≠ bv) (nc : bn ≠ bc) (nv : bn ≠ bv) (cv : bc ≠ bv)
    (s0 : Reference.AArch64.State)
    (native12 : Reference.AArch64.gpr s0 12 = result1 + 14#64) (native8 : Reference.AArch64.gpr s0 8 = result2)
    (rz : CC.Mem.validAccess supplied2 .Mint8unsigned bz 0 .Writable = true)
    (rn : CC.Mem.validAccess supplied2 .Mint8unsigned bn 0 .Writable = true)
    (rc : CC.Mem.validAccess supplied2 .Mint8unsigned bc 0 .Writable = true)
    (rv : CC.Mem.validAccess supplied2 .Mint8unsigned bv 0 .Writable = true) :

    ∃ effect1 : Stores supplied2 wc9 tc9 (.Vlong result1) 2,
    ∃ effect2 : Stores effect1.after wc8 tc8 (.Vlong result2) 3,
    ∃ effect12 : Stores effect2.after wc12 tc12 (.Vlong (result1+14)) 2,
    ∃ S : Arm64CiliumCallerConfigLdpCmpStores.FlagStores effect12.after bz bn bc bv
        (Arm64Compare.Stores.value (Arm64CiliumCallerConfigLdpCmpFlags.left (result1+14))
          (Arm64CiliumCallerConfigLdpCmpFlags.right result2) (Arm64CiliumCallerConfigLdpCmpFlags.result (result1+14) result2)
          Arm64CiliumCallerConfigLdpCmpFlags.sign 0)
        (Arm64Compare.Stores.value (Arm64CiliumCallerConfigLdpCmpFlags.left (result1+14))
          (Arm64CiliumCallerConfigLdpCmpFlags.right result2) (Arm64CiliumCallerConfigLdpCmpFlags.result (result1+14) result2)
          Arm64CiliumCallerConfigLdpCmpFlags.sign 1)
        (Arm64Compare.Stores.value (Arm64CiliumCallerConfigLdpCmpFlags.left (result1+14))
          (Arm64CiliumCallerConfigLdpCmpFlags.right result2) (Arm64CiliumCallerConfigLdpCmpFlags.result (result1+14) result2)
          Arm64CiliumCallerConfigLdpCmpFlags.sign 2)
        (Arm64Compare.Stores.value (Arm64CiliumCallerConfigLdpCmpFlags.left (result1+14))
          (Arm64CiliumCallerConfigLdpCmpFlags.right result2) (Arm64CiliumCallerConfigLdpCmpFlags.result (result1+14) result2)
          Arm64CiliumCallerConfigLdpCmpFlags.sign 3),
    ∃ K',
    (ConditionHolds (8#4) (Arm64CiliumCallerNativeConfigCmp.after s0).machine = true →
      ∃ le', CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerConfigByteSecondLabel20.landed
          (Arm64CiliumCallerConfigByteSecondLabel20.landing K) e le memory)
        (CC.Eapp trace1 trace2)
        (.State procedure (.Sgoto _arm64_l_44)
          (.Kseq (.Slabel ___a64_sim_jcc_fallthrough_70_forward .Sskip)
            (.Kloop1 Arm64CiliumCallerConfigLdpJccRun.forwardBody .Sbreak
              (.Kloop1 Arm64CiliumCallerConfigLdpJccParts.body .Sbreak (Arm64CiliumCallerConfigLdpLabel2c.landing K'))))
          e le' S.after)) ∧
    (ConditionHolds (8#4) (Arm64CiliumCallerNativeConfigCmp.after s0).machine = false →
      ∃ le', CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerConfigByteSecondLabel20.landed
          (Arm64CiliumCallerConfigByteSecondLabel20.landing K) e le memory)
        (CC.Eapp trace1 trace2)
        (.State procedure .Sskip (Arm64CiliumCallerConfigLdpLabel2c.landing (CC.callCont K')) e le' S.after)) := by
  have h28 := Arm64CiliumCallerConfigLdpSequence28.labels_20_28 entered le memory
    supplied1 supplied2 K tagTable tagCell xdpBlock abiB cellsTable regCell hb ctx result1 result2 ofs trace1 trace2
    tagBinding xdpBinding abiBinding cellsBinding helperBinding unshadowed f0 f1 f2 outcome1 outcome2
    entry sp wordTable tagTable' wc9 tc9 wc8 tc8 wc12 tc12 bz bn bc bv oldSP entryBinding free freeRead freeSource freeTag freeModified
    freePointer spPointer spRead wordRoot tagRoot wordSlot9 tagSlot9 wordSlot8 tagSlot8 wordSlot12 tagSlot12
    wr9 tr9 wr8 tr8 wr12 tr12 entry9w entry9t entry8w entry8t entry12w entry12t sp9w sp9t sp8w sp8t wt9w wt9t wt8w wt8t
    wt12w wt12t tt9w tt9t tt8w tt8t tt12w tt12t w9t9 w9w8 w9t8 t9w8 t9t8 w8t8 w12t12 w8w12 w8t12 t8w12 t8t12
    zBinding nBinding cBinding vBinding rz rn rc rv
  obtain ⟨effect1,effect2,effect12,S,reached,K',run28⟩ := h28
  obtain ⟨lz,ln,lc,lv⟩ := Arm64CiliumCallerConfigLdpJccFlags.cell_loads S zn zc zv nc nv cv
  have fall := Arm64CiliumCallerConfigLdpLabel2c.fall e reached S.after K'
  have bitsN := Arm64CiliumCallerConfigLdpJccFlags.native_bits s0 1
  have bitsZ := Arm64CiliumCallerConfigLdpJccFlags.native_bits s0 0
  have bitsC := Arm64CiliumCallerConfigLdpJccFlags.native_bits s0 2
  have bitsV := Arm64CiliumCallerConfigLdpJccFlags.native_bits s0 3
  rw [native12,native8] at bitsN bitsZ bitsC bitsV
  obtain ⟨taken,skipped⟩ := Arm64CiliumCallerConfigLdpJccRun.jcc_run e reached S.after
    (Arm64CiliumCallerConfigLdpLabel2c.landing K') bn bz bc bv (Arm64CiliumCallerNativeConfigCmp.after s0)
    (Arm64Compare.FlagBytes.bits (result1+14) result2 1) (Arm64Compare.FlagBytes.bits (result1+14) result2 0)
    (Arm64Compare.FlagBytes.bits (result1+14) result2 2) (Arm64Compare.FlagBytes.bits (result1+14) result2 3)
    freeCondition nBinding zBinding cBinding vBinding ln lz lc lv bitsN bitsZ bitsC bitsV
  refine ⟨effect1,effect2,effect12,S,K',?_,?_⟩
  · intro holds
    obtain ⟨count,le',run⟩ := taken holds
    refine ⟨le',?_⟩
    have all := star_trans run28 (star_trans fall.sound run.sound)
    simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using all
  · intro fails
    obtain ⟨count,le',run⟩ := skipped fails
    refine ⟨le',?_⟩
    have finish : InternalRun ge 5
        (.State procedure (.Sgoto ___a64_sim_jcc_fallthrough_70_forward)
          (.Kseq Arm64CiliumCallerConfigLdpJccRun.forwardRest
            (.Kloop1 Arm64CiliumCallerConfigLdpJccRun.forwardBody .Sbreak
              (.Kloop1 Arm64CiliumCallerConfigLdpJccParts.body .Sbreak (Arm64CiliumCallerConfigLdpLabel2c.landing K'))))
          e le' S.after)
        (.State procedure .Sskip (Arm64CiliumCallerConfigLdpLabel2c.landing (CC.callCont K')) e le' S.after) := by
      exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
        (.step trivial (CC.doStep_sound _ _ _ _ rfl)
          (.step trivial (CC.doStep_sound _ _ _ _ rfl)
            (.step trivial (CC.doStep_sound _ _ _ _ rfl)
              (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))))
    have all := star_trans run28 (star_trans fall.sound (run.trans finish).sound)
    simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using all

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSequence2c
