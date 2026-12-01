import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpDone
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddress
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigLdp

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpLink
open Arm64CiliumCallerUnit

/-- The native LDP X9,X8,[X19] step at the physical address of the context pointer
in X19: `Address.base` derives that address from the represented register X19
(context pointer, tag 1) and the context block origin, `Address.permitted` derives
the 16-byte read permission from the invocation Region and the source rights of both
8-byte reads, and `reference_step` gives the native result state and events. -/
theorem native_step {labels addresses origins frontier memory entry ctx ofs address}
    (s : Reference.AArch64.State) (profile : MemoryProfile)
    (h : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val) frontier memory entry s)
    (read19 : Arm64EntryMemory.gpr frontier memory entry 19 = some (.Vptr ctx ofs,.Vint 1))
    (binding : addresses ctx = some address)
    (region : Arm64CiliumCallerNativeMemory.Region memory (Arm64CiliumCallerConfigByteMemory.view s profile) ctx
      (CC.Integers.Ptrofs.unsigned ofs) (address + ofs.setWidth 64) 16)
    (low : CC.Mem.validAccess memory .Mint64 ctx (CC.Integers.Ptrofs.unsigned ofs) .Readable = true)
    (high : CC.Mem.validAccess memory .Mint64 ctx (CC.Integers.Ptrofs.unsigned ofs + 8) .Readable = true)
    (profileRead : read_memory_profile s.machine = some profile)
    (noError : read_err s.machine = .None)
    (fetched : fetch_inst (read_pc s.machine) s.machine =
      some (Arm64CiliumCallerNativeCode.instruction Arm64CiliumCallerNativeConfigLdp.index).encoding) :
    Reference.AArch64.step s = ⟨Arm64CiliumCallerNativeConfigLdp.after s profile (address + ofs.setWidth 64),
      Arm64CiliumCallerNativeConfigLdp.events s profile (address + ofs.setWidth 64),none⟩ :=
  Arm64CiliumCallerNativeConfigLdp.reference_step s profile profileRead (address + ofs.setWidth 64)
    (Arm64CiliumCallerConfigLdpAddress.base s h read19 binding)
    (Arm64CiliumCallerConfigLdpAddress.permitted s profile (address + ofs.setWidth 64) region low high)
    noError fetched

open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpBody (Facts)
open Arm64CiliumCallerConfigLdpPrefix (bodyCont)

/-- A statement that ends in `Sskip` leaves a loop. -/
private theorem loopExit (body : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 2 (.State procedure .Sskip (.Kloop1 body .Sbreak k) e le memory)
      (.State procedure .Sskip k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))

/-- After the post-access update both loops of the label20 body end and control
returns to the continuation of the label. -/
theorem leave (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ n, InternalRun ge n (.State procedure .Sskip (bodyCont k) e le memory)
      (.State procedure .Sskip k e le memory) :=
  ⟨2 + 2,(loopExit _ _ e le memory).trans (loopExit _ _ e le memory)⟩

open Arm64CiliumCallerConfigLdpPre (access post)

/-- The whole label20 `ldp x9, x8, [x19]` of the Cilium caller: from the goto-resolved
label through the width call, setup, overlap checks, read fault, both context reads,
both value tags, route, payloads, the X9 and X8 pointer writes and the post update,
back to the continuation of the label, with the two writer stores as the final memory. -/
theorem instruction_run {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    (le : CC.TempEnv) (memory supplied1 supplied2 : CC.Mem) (k : CC.Cont)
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
    (outcome1 : CC.externalCall Arm64CiliumCallerContext.effect ge.genv_genv.toSenv
      [.Vptr ctx ofs,.Vint (0#32),.Vint (0#32)] memory trace1 (.Vptr result1 resultOfs1) supplied1)
    (outcome2 : CC.externalCall Arm64CiliumCallerContext.effect ge.genv_genv.toSenv
      [.Vptr ctx ofs,.Vint (0#32),.Vint (CC.Integers.Int.repr 4)] supplied1 trace2 (.Vptr result2 resultOfs2) supplied2)
    (entry sp wordTable tagTable' wc9 tc9 wc8 tc8 : CC.Block) (oldSP : CC.Val)
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (free : e.get _kprog_arm64_program_write_pointer = none)
    (spPointer : CC.Mem.load .Mint64 supplied2 entry 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 supplied2 sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 supplied2 entry 0 = some (.Vptr wordTable 0))
    (tagRoot : CC.Mem.load .Mint64 supplied2 entry 8 = some (.Vptr tagTable' 0))
    (wordSlot9 : CC.Mem.load .Mint64 supplied2 wordTable 72 = some (.Vptr wc9 0))
    (tagSlot9 : CC.Mem.load .Mint64 supplied2 tagTable' 72 = some (.Vptr tc9 0))
    (wordSlot8 : CC.Mem.load .Mint64 supplied2 wordTable 64 = some (.Vptr wc8 0))
    (tagSlot8 : CC.Mem.load .Mint64 supplied2 tagTable' 64 = some (.Vptr tc8 0))
    (wr9 : CC.Mem.validAccess supplied2 .Mint64 wc9 0 .Writable = true)
    (tr9 : CC.Mem.validAccess supplied2 .Mint8unsigned tc9 0 .Writable = true)
    (wr8 : CC.Mem.validAccess supplied2 .Mint64 wc8 0 .Writable = true)
    (tr8 : CC.Mem.validAccess supplied2 .Mint8unsigned tc8 0 .Writable = true)
    (entry9w : entry ≠ wc9) (table9w : tagTable' ≠ wc9) (entry8w : entry ≠ wc8) (table8w : tagTable' ≠ wc8)
    (entry9t : entry ≠ tc9) (sp9w : sp ≠ wc9) (sp9t : sp ≠ tc9) (wt9w : wordTable ≠ wc9) (wt9t : wordTable ≠ tc9)
    (tt9t : tagTable' ≠ tc9) :
    ∃ effect1 : Arm64CiliumCallerConfigLdpWrite.Stores supplied2 wc9 tc9 (.Vptr result1 resultOfs1) 2,
    ∃ effect2 : Arm64CiliumCallerConfigLdpWrite.Stores effect1.after wc8 tc8 (.Vptr result2 resultOfs2) 3,
    ∃ reached, CC.Star (CC.Step2 ge)
      (.State procedure Arm64CiliumCallerConfigByteSecondLabel20.landed k e le memory) (CC.Eapp trace1 trace2)
      (.State procedure .Sskip k e reached effect2.after) := by
  obtain ⟨n1,reached1,r1,load,slots,hi,width⟩ := Arm64CiliumCallerConfigLdpPrefix.entry_run entered le memory k
    tagTable tagCell xdpBlock tagBinding f0.tagSlot f0.tag xdpBinding f0.xdpRead
  obtain ⟨reached2,s2,v0,v1,mask,t0,t1,w2⟩ := Arm64CiliumCallerConfigLdpBody.body_run e reached1 memory supplied1 supplied2
    (bodyCont k) tagTable tagCell xdpBlock abiB cellsTable regCell hb ctx result1 result2 ofs resultOfs1 resultOfs2 trace1 trace2
    tagBinding xdpBinding abiBinding cellsBinding helperBinding unshadowed f0 f1 f2 load slots hi width outcome1 outcome2
  obtain ⟨effect1,effect2,n3,r3⟩ := Arm64CiliumCallerConfigLdpDone.writes_run e reached2 supplied2 (.Kseq post (bodyCont k))
    entry sp wordTable tagTable' wc9 tc9 wc8 tc8 result1 result2 resultOfs1 resultOfs2 oldSP entryBinding free mask v0 v1 t0 t1
    spPointer spRead wordRoot tagRoot wordSlot9 tagSlot9 wordSlot8 tagSlot8 wr9 tr9 wr8 tr8 entry9w table9w entry8w table8w
    entry9t sp9w sp9t wt9w wt9t tt9t
  obtain ⟨n4,reached3,r4,_⟩ := Arm64CiliumCallerConfigLdpPost.post_run e reached2 effect2.after (bodyCont k)
  obtain ⟨n5,r5⟩ := leave e reached3 effect2.after k
  refine ⟨effect1,effect2,reached3,?_⟩
  have skip : InternalRun ge 1 (.State procedure .Sskip (.Kseq post (bodyCont k)) e reached2 effect2.after)
      (.State procedure post (bodyCont k) e reached2 effect2.after) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have all := star_trans r1.sound (star_trans s2 (star_trans r3.sound (star_trans skip.sound
    (star_trans r4.sound r5.sound))))
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using all

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpLink
