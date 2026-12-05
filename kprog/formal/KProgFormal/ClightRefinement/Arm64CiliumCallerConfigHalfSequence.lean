import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfReadSequence
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfPair

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfSequence
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)

set_option maxHeartbeats 1000000 in
/-- Execute the original zero-fault load tail, actual packet copy and read,
complete result-tag loop, real word/tag writer, return and post-writeback.
The same two physical input bytes bind its reached register13 to fetched LDRH.
All stores are constructed from the original current permissions. -/
theorem execute (world : CC.CGenv) (layout : Arm64CiliumCallerConfigHalfScalarStore.Layout world)
    (e : CC.Env) (le : CC.TempEnv) (before : CC.Mem) (k : CC.Cont)
    (xdpBlock abiBlock tagTable tag9 words cell9 src dst entry sp word13 tag13 callee : CC.Block)
    (xdp abi lo hi : CC.Byte) (oldSP : CC.Val)
    (clear : le.get ___a64_load_fault__2 = some (.Vint 0))
    (width : le.get ___a64_l_width__9 = some (.Vint 2))
    (tagBinding : e.get ___a64_tag_cells = some (tagTable,CC.tarray (CC.tptr CC.tuchar) 31))
    (tag9Slot : CC.Mem.load .Mint64 before tagTable 72 = some (.Vptr tag9 0))
    (tag9Read : CC.Mem.load .Mint8unsigned before tag9 0 = some (.Vint 2))
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdpBlock,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned before xdpBlock 0 = some (.Vint (xdp.setWidth 32)))
    (abiBinding : e.get ___a64_sim_abi_kind = some (abiBlock,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned before abiBlock 0 = some (.Vint (abi.setWidth 32)))
    (wordBinding : e.get ___a64_cells = some (words,CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (word9Slot : CC.Mem.load .Mint64 before words 72 = some (.Vptr cell9 0))
    (stored : CC.Mem.load .Mint64 before cell9 0 = some (.Vptr src 0))
    (read : CC.Mem.loadbytes before src 12 2 = some [.Byte lo,.Byte hi])
    (right : CC.Mem.validAccess before .Mint16unsigned dst 0 .Writable = true)
    (localBinding : e.get ___kprog_c_load_value__89 = some (dst,CC.tushort))
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (free : e.get _kprog_arm64_program_write = none)
    (symbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_write = some callee)
    (found : CC.Genv.findFunctPtr world.genv_genv callee = some (.Internal Arm64Program.f_kprog_arm64_program_write))
    (spPointer : CC.Mem.load .Mint64 before entry 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 before sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 before entry 0 = some (.Vptr words 0))
    (word13Slot : CC.Mem.load .Mint64 before words 104 = some (.Vptr word13 0))
    (tagRoot : CC.Mem.load .Mint64 before entry 8 = some (.Vptr tagTable 0))
    (tag13Slot : CC.Mem.load .Mint64 before tagTable 104 = some (.Vptr tag13 0))
    (entryWord : entry ≠ word13) (tagsWord : tagTable ≠ word13) (separate : word13 ≠ tag13)
    (copyEntry : entry ≠ dst) (copySP : sp ≠ dst) (copyWords : words ≠ dst)
    (copyTags : tagTable ≠ dst) (copyTag9 : tag9 ≠ dst)
    (wordRight : CC.Mem.validAccess before .Mint64 word13 0 .Writable = true)
    (tagRight : CC.Mem.validAccess before .Mint8unsigned tag13 0 .Writable = true)
    (origin : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64)
    (pc : Reference.AArch64.pc s = origin+48#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (base : Reference.AArch64.gpr s 9+12#64 = address)
    (profileRead : read_memory_profile s.machine = some profile)
    (readable : MemoryMode.permitted profile.readable address 2 = true)
    (noError : read_err s.machine = .None)
    (low : read_mem address s.machine = lo) (high : read_mem (address+1#64) s.machine = hi) :
    ∃ copied : Arm64CiliumCallerConfigHalfCopy.Stores before src dst,
      ∃ written : Arm64CiliumCallerConfigHalfPair.Stores copied.after word13 tag13
        (Arm64CiliumCallerConfigHalfCopyRead.widened lo hi),
      ∃ reached, copied.lo = .Byte lo ∧ copied.hi = .Byte hi ∧
      CC.Star (CC.Step2 world)
        (.State procedure Arm64CiliumCallerConfigHalfWrite.start k e le before) CC.E0
        (.State procedure .Sskip k e reached written.after) ∧
      CC.Mem.load .Mint64 written.after word13 0 =
        some (.Vlong (Reference.AArch64.gpr (Arm64CiliumCallerNativeConfigHalf.after s profile address) 13)) ∧
      CC.Mem.load .Mint8unsigned written.after tag13 0 = some (.Vint 0) ∧
      Reference.AArch64.step s = ⟨Arm64CiliumCallerNativeConfigHalf.after s profile address,
        [Arm64CiliumCallerNativeConfigHalf.observation s profile address],none⟩ ∧
      Reference.AArch64.pc (Arm64CiliumCallerNativeConfigHalf.after s profile address) =
        Reference.AArch64.pc s+4#64 := by
  obtain ⟨copied,actualLo,actualHi,readRun⟩ := Arm64CiliumCallerConfigHalfReadSequence.execute world layout.cell
    e le before (.Kseq Arm64CiliumCallerConfigHalfWrite.tail k) xdpBlock abiBlock tagTable tag9 words cell9 src dst xdp abi lo hi
    clear width tagBinding tag9Slot tag9Read xdpBinding xdpRead abiBinding abiRead wordBinding word9Slot stored
    read right localBinding
  have enter : InternalRun world 1
      (.State procedure Arm64CiliumCallerConfigHalfWrite.start k e le before)
      (.State procedure Arm64CiliumCallerConfigHalfPre.start
        (.Kseq Arm64CiliumCallerConfigHalfWrite.tail k) e le before) :=
    by
      rw [Arm64CiliumCallerConfigHalfWrite.start_source]
      exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  let loaded := Arm64CiliumCallerConfigHalfReadSequence.resultEnv le tag9 cell9 src xdp abi lo hi
  have frame (chunk : CC.Chunk) (block : CC.Block) (offset : Int) (other : block ≠ dst) :
      CC.Mem.load chunk copied.after block offset = CC.Mem.load chunk before block offset :=
    Arm64CiliumCallerConfigHalfCopy.load_frame copied chunk block offset (.inl other)
  have wordWritable : CC.Mem.validAccess copied.after .Mint64 word13 0 .Writable = true :=
    (CC.Mem.validAccess_congr (fun o => CC.Mem.perm_storebytes copied.write word13 o .Cur .Writable)).trans wordRight
  have tagWritable : CC.Mem.validAccess copied.after .Mint8unsigned tag13 0 .Writable = true :=
    (CC.Mem.validAccess_congr (fun o => CC.Mem.perm_storebytes copied.write tag13 o .Cur .Writable)).trans tagRight
  obtain ⟨written,count,reached,tail,wordValue,tagValue,native,nextPC⟩ :=
    Arm64CiliumCallerConfigHalfPair.execute world layout e loaded copied.after k
      entry sp words word13 tagTable tag13 tagTable tag9 callee oldSP lo hi
      (Arm64CiliumCallerConfigHalfReadSequence.value le tag9 cell9 src xdp abi lo hi)
      ((Arm64CiliumCallerConfigHalfReadSequence.width le tag9 cell9 src xdp abi lo hi).trans width)
      ((Arm64CiliumCallerConfigHalfReadSequence.fault le tag9 cell9 src xdp abi lo hi).trans clear)
      tagBinding ((frame .Mint64 tagTable 72 copyTags).trans tag9Slot)
      ((frame .Mint8unsigned tag9 0 copyTag9).trans tag9Read)
      entryBinding free symbol found
      ((frame .Mint64 entry 40 copyEntry).trans spPointer)
      ((frame .Mint64 sp 0 copySP).trans spRead)
      ((frame .Mint64 entry 0 copyEntry).trans wordRoot)
      ((frame .Mint64 words 104 copyWords).trans word13Slot)
      ((frame .Mint64 entry 8 copyEntry).trans tagRoot)
      ((frame .Mint64 tagTable 104 copyTags).trans tag13Slot)
      entryWord tagsWord separate wordWritable tagWritable origin s profile address pc code base profileRead readable
      noError low high
  refine ⟨copied,written,reached,actualLo,actualHi,?_,wordValue,tagValue,native,nextPC⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using star_trans (star_trans enter.sound readRun) tail.sound

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfSequence
