import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSequence
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpLink

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSequence28
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpWrite (Stores)
open Arm64CiliumCallerConfigLdpBody (Facts)

theorem labels_20_28 {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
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
    ∃ reached K', CC.Star (CC.Step2 ge)
      (.State procedure Arm64CiliumCallerConfigByteSecondLabel20.landed
        (Arm64CiliumCallerConfigByteSecondLabel20.landing K) e le memory)
      (CC.Eapp trace1 trace2)
      (.State procedure .Sskip (Arm64CiliumCallerConfigLdpLabel28.landing K') e reached S.after) := by
  obtain ⟨effect1,effect2,effect12,reached,K',run24,gpr12⟩ := Arm64CiliumCallerConfigLdpSequence.labels_20_24 entered le memory
    supplied1 supplied2 K tagTable tagCell xdpBlock abiB cellsTable regCell hb ctx result1 result2 ofs trace1 trace2
    tagBinding xdpBinding abiBinding cellsBinding helperBinding unshadowed f0 f1 f2 outcome1 outcome2
    entry sp wordTable tagTable' wc9 tc9 wc8 tc8 wc12 tc12 oldSP entryBinding free freeRead freeSource freeTag freePointer
    spPointer spRead wordRoot tagRoot wordSlot9 tagSlot9 wordSlot8 tagSlot8 wordSlot12 tagSlot12 wr9 tr9 wr8 tr8 wr12 tr12
    entry9w entry9t entry8w entry8t entry12w entry12t sp9w sp9t sp8w sp8t wt9w wt9t wt8w wt8t wt12w wt12t
    tt9w tt9t tt8w tt8t tt12w tt12t w9t9 w9w8 w9t8 t9w8 t9t8 w8t8 w12t12
  have lift : ∀ b chunk o, b ≠ wc9 → b ≠ tc9 → b ≠ wc8 → b ≠ tc8 → b ≠ wc12 → b ≠ tc12 →
      CC.Mem.load chunk effect12.after b o = CC.Mem.load chunk supplied2 b o :=
    fun b chunk o h1 h2 h3 h4 h5 h6 =>
      (Arm64CiliumCallerConfigLdpResult.frame effect12 b h5 h6 chunk o).trans
        ((Arm64CiliumCallerConfigLdpResult.frame effect2 b h3 h4 chunk o).trans
          (Arm64CiliumCallerConfigLdpResult.frame effect1 b h1 h2 chunk o))
  have wordRoot' : CC.Mem.load .Mint64 effect12.after entry 0 = some (.Vptr wordTable 0) :=
    (lift entry .Mint64 0 entry9w entry9t entry8w entry8t entry12w entry12t).trans wordRoot
  have tagRoot' : CC.Mem.load .Mint64 effect12.after entry 8 = some (.Vptr tagTable' 0) :=
    (lift entry .Mint64 8 entry9w entry9t entry8w entry8t entry12w entry12t).trans tagRoot
  have wordSlot' : CC.Mem.load .Mint64 effect12.after wordTable 64 = some (.Vptr wc8 0) :=
    (lift wordTable .Mint64 64 wt9w wt9t wt8w wt8t wt12w wt12t).trans wordSlot8
  have tagSlot' : CC.Mem.load .Mint64 effect12.after tagTable' 64 = some (.Vptr tc8 0) :=
    (lift tagTable' .Mint64 64 tt9w tt9t tt8w tt8t tt12w tt12t).trans tagSlot8
  have read8 := Arm64CiliumCallerConfigLdpResult.readback3 effect2 w8t8
  have word8 : CC.Mem.load .Mint64 effect12.after wc8 0 = some (.Vlong result2) :=
    (Arm64CiliumCallerConfigLdpResult.frame effect12 wc8 w8w12 w8t12 .Mint64 0).trans read8.1
  have kind8 : CC.Mem.load .Mint8unsigned effect12.after tc8 0 = some (.Vint 3) :=
    (Arm64CiliumCallerConfigLdpResult.frame effect12 tc8 t8w12 t8t12 .Mint8unsigned 0).trans read8.2
  have rights : ∀ c b p, CC.Mem.validAccess effect12.after c b 0 p = CC.Mem.validAccess supplied2 c b 0 p := fun c b p =>
    ((Arm64CiliumCallerConfigLdpDone.valid effect12 c b 0 p).trans
      ((Arm64CiliumCallerConfigLdpDone.valid effect2 c b 0 p).trans
        (Arm64CiliumCallerConfigLdpDone.valid effect1 c b 0 p)))
  have fall := Arm64CiliumCallerConfigLdpLabel28.fall e reached effect12.after K'
  obtain ⟨S,reached2,run28⟩ := Arm64CiliumCallerConfigLdpCmpLink.instruction_run entered reached effect12.after (Arm64CiliumCallerConfigLdpLabel28.landing K')
    entry wordTable tagTable' wc8 tc8 bz bn bc bv (result1+14) result2 entryBinding freeRead freeModified gpr12
    wordRoot' tagRoot' wordSlot' tagSlot' word8 kind8 zBinding nBinding cBinding vBinding
    ((rights _ _ _).trans rz) ((rights _ _ _).trans rn) ((rights _ _ _).trans rc) ((rights _ _ _).trans rv)
  refine ⟨effect1,effect2,effect12,S,reached2,K',?_⟩
  have all := star_trans run24 (star_trans fall.sound run28)
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using all

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSequence28
