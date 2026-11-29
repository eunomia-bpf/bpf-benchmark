import KProgFormal.ClightRefinement.Arm64CiliumCallerFirstSTRRegisters

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerOutsideMemory
open Arm64CiliumCallerNativeFirstSTR (address after afterProfile)
open Arm64CiliumCallerNativeSTRBytes (view)
open Arm64CiliumCallerNativeMemory (Region)
open Arm64CiliumCallerStoreFrames (Stores)

/-- Actual native byte attributes transport an INITIAL byte binding outside
the wrapping write. No final native/source Region is supplied. -/
theorem native_region (source : CC.Mem) (block : CC.Block) (offset : Int)
    (origin : BitVec 64) (size : Nat) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (outside : ∀ i : Fin size,8 ≤ (origin+BitVec.ofNat 64 i.val-address s).toNat)
    (prior : Region source (view s.machine profile) block offset origin size) :
    Region source (view (after s profile).machine (afterProfile s profile)) block offset origin size := by
  refine ⟨?_,?_,?_⟩
  · intro i
    have same := Arm64CiliumCallerNativeSTRBytes.view_outside s profile
      (origin+BitVec.ofNat 64 i.val) (outside i)
    rw [same.1]
    exact prior.readable i
  · intro i
    have same := Arm64CiliumCallerNativeSTRBytes.view_outside s profile
      (origin+BitVec.ofNat 64 i.val) (outside i)
    rw [same.2.1]
    exact prior.writable i
  · intro i readable
    have same := Arm64CiliumCallerNativeSTRBytes.view_outside s profile
      (origin+BitVec.ofNat 64 i.val) (outside i)
    have oldReadable := same.1.symm.trans readable
    rw [same.2.2.1,same.2.2.2]
    exact prior.bytes i oldReadable

private theorem word_from_bytes (first last : ArmState) (physical : BitVec 64)
    (bytes : ∀ i : Fin 8,read_mem (physical+BitVec.ofNat 64 i.val) last =
      read_mem (physical+BitVec.ofNat 64 i.val) first) :
    read_mem_bytes 8 physical last = read_mem_bytes 8 physical first := by
  simp only [Memory.State.read_mem_bytes_eq_mem_read_bytes]
  apply BitVec.eq_of_getLsbD_eq
  intro bit bound
  rw [Memory.getLsbD_read_bytes (n := 8) (i := bit) (addr := physical) (m := last.mem) (by decide),
    Memory.getLsbD_read_bytes (n := 8) (i := bit) (addr := physical) (m := first.mem) (by decide)]
  have point := bytes ⟨bit/8,by omega⟩
  dsimp only [read_mem,read_store] at point
  rw [point]

/-- Imported bit-level read semantics lift the exact byte frame to a word,
without implementing another native memory reader. -/
theorem native_word (s : Reference.AArch64.State) (profile : MemoryProfile) (physical : BitVec 64)
    (outside : ∀ i : Fin 8,8 ≤ (physical+BitVec.ofNat 64 i.val-address s).toNat) :
    read_mem_bytes 8 physical (after s profile).machine = read_mem_bytes 8 physical s.machine :=
  word_from_bytes s.machine (after s profile).machine physical
    (fun i => Arm64CiliumCallerNativeSTRBytes.outside s profile _ (outside i))

variable {m supplied : CC.Mem} {locals : Arm64CiliumCallerDefaults.Locals m}
  {storage : Arm64CiliumCallerHeaderTailValues.Storage m} {base original : BitVec 64}

/-- The SAME five concrete source writes and actual native STR preserve any
admitted old caller byte region physically outside the write. The source frame
starts at CURRENT supplied memory, including pointer fragments and both access
maps. Physical separation is an INITIAL mapping condition, not a final oracle. -/
theorem caller_region (stores : Stores (supplied := supplied) locals storage base original)
    (block : CC.Block) (live : block.toNat < m.nextblock.toNat) (offset : Int)
    (origin : BitVec 64) (size : Nat) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (outside : ∀ i : Fin size,8 ≤ (origin+BitVec.ofNat 64 i.val-address s).toNat)
    (prior : Region supplied (view s.machine profile) block offset origin size) :
    Region stores.tags.after (view (after s profile).machine (afterProfile s profile))
      block offset origin size := by
  have sourceFrame := Arm64CiliumCallerNativeMemory.frame
    (Arm64CiliumCallerStoreFrames.caller stores) (view s.machine profile) block live offset origin size prior
  exact native_region stores.tags.after block offset origin size s profile outside sourceFrame

/-- Preserve a defined scalar OR pointer-valued imported word and its
existing physical ValueRep. Pointer fragments stay fragments in the source;
no unsigned-byte-undef/native-uninitialized equivalence is assumed. Both the
location and stored pointer origins are current INITIAL bindings. -/
theorem word_binding (stores : Stores (supplied := supplied) locals storage base original)
    (block : CC.Block) (live : block.toNat < m.nextblock.toNat) (offset : CC.Integers.Ptrofs)
    (addresses : Arm64Registers.PointerOrigins) (physical : BitVec 64) (value : CC.Val) (bits : BitVec 64)
    (s : Reference.AArch64.State) (profile : MemoryProfile)
    (location : Arm64Registers.ValueRep addresses (.Vptr block offset) physical)
    (read : CC.Mem.loadv .Mint64 supplied (.Vptr block offset) = some value)
    (represented : Arm64Registers.ValueRep addresses value bits)
    (native : read_mem_bytes 8 physical s.machine = bits)
    (outside : ∀ i : Fin 8,8 ≤ (physical+BitVec.ofNat 64 i.val-address s).toNat) :
    CC.Mem.loadv .Mint64 stores.tags.after (.Vptr block offset) = some value ∧
    Arm64Registers.ValueRep addresses (.Vptr block offset) physical ∧
    Arm64Registers.ValueRep addresses value bits ∧
    read_mem_bytes 8 physical (after s profile).machine = bits := by
  refine ⟨?_,location,represented,(native_word s profile physical outside).trans native⟩
  change CC.Mem.load .Mint64 stores.tags.after block (CC.Integers.Ptrofs.unsigned offset) = some value
  exact (FrameBelow.load (Arm64CiliumCallerStoreFrames.caller stores) .Mint64 block _ live).trans read

/-- The actual checked STR and the SAME cache/word/payload/tag results give
the stack Region plus preservation for EVERY admitted old caller region outside
the write. Coverage of a concrete complete guest mapping remains separate. -/
theorem paired (stores : Stores (supplied := supplied) locals storage base original)
    (s : Reference.AArch64.State) (profile : MemoryProfile)
    (binding : base = Reference.AArch64.gpr s 30)
    (stack : Region supplied (view s.machine profile) (storage.block 0) 0 (address s) 32)
    (profileRead : read_memory_profile s.machine = some profile)
    (writable : MemoryMode.permitted profile.writable (address s) 8 = true)
    (aligned : MemoryMode.spAligned .checked s.machine) (noError : read_err s.machine = .None)
    (origin : BitVec 64) (pc : Reference.AArch64.pc s = origin)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine) :
    Reference.AArch64.step s = ⟨after s profile,[Arm64CiliumCallerNativeFirstSTR.observation s],none⟩ ∧
    Region stores.tags.after (view (after s profile).machine (afterProfile s profile))
      (storage.block 0) 0 (address s) 32 ∧
    (∀ (block : CC.Block),block.toNat < m.nextblock.toNat →
      ∀ (offset : Int) (baseAddress : BitVec 64) (size : Nat),
      (∀ i : Fin size,8 ≤ (baseAddress+BitVec.ofNat 64 i.val-address s).toNat) →
      Region supplied (view s.machine profile) block offset baseAddress size →
      Region stores.tags.after (view (after s profile).machine (afterProfile s profile))
        block offset baseAddress size) ∧
    ∀ (block : CC.Block),block.toNat < m.nextblock.toNat →
      ∀ (offset : CC.Integers.Ptrofs) (addresses : Arm64Registers.PointerOrigins)
        (physical : BitVec 64) (value : CC.Val) (bits : BitVec 64),
      Arm64Registers.ValueRep addresses (.Vptr block offset) physical →
      CC.Mem.loadv .Mint64 supplied (.Vptr block offset) = some value →
      Arm64Registers.ValueRep addresses value bits →
      read_mem_bytes 8 physical s.machine = bits →
      (∀ i : Fin 8,8 ≤ (physical+BitVec.ofNat 64 i.val-address s).toNat) →
      CC.Mem.loadv .Mint64 stores.tags.after (.Vptr block offset) = some value ∧
      Arm64Registers.ValueRep addresses (.Vptr block offset) physical ∧
      Arm64Registers.ValueRep addresses value bits ∧
      read_mem_bytes 8 physical (after s profile).machine = bits := by
  obtain ⟨native,region⟩ := Arm64CiliumCallerStackBytes.refines stores.cache storage stores.word
    stores.payload stores.tags s profile binding stack profileRead writable aligned noError
    (Arm64CiliumCallerNativeFirstSTR.fetched origin s pc code)
  exact ⟨native,region,(fun block live offset baseAddress size outside prior =>
    caller_region stores block live offset baseAddress size s profile outside prior),
    fun block live offset addresses physical value bits location read represented word outside =>
      word_binding stores block live offset addresses physical value bits s profile
        location read represented word outside⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerOutsideMemory
