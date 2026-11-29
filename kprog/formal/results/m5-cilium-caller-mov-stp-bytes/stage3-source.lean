import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPOperands

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPBytes
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerNativeMemory (Region)
open Arm64CiliumCallerNativeSTRBytes (view)
open Arm64CiliumCallerNativeSTP (address after finalProfile)

private theorem distances : ∀ i : Fin 32,
    (i.val < 16 → 16 ≤ (BitVec.ofNat 64 i.val - (16#64)).toNat) ∧
    (16 ≤ i.val → (BitVec.ofNat 64 i.val - (16#64)).toNat = i.val-16) := by decide +kernel

private theorem distance (origin : BitVec 64) (i : Fin 32) :
    (origin+BitVec.ofNat 64 i.val-(origin+16#64)).toNat =
      (BitVec.ofNat 64 i.val-(16#64)).toNat := by
  congr 1
  bv_omega

/-- Pure byte transport for the same four store results. Operand coordinates
are discharged by the actual incoming register relation in region below. -/
private theorem word_region {m before : CC.Mem} {header : Storage m} {low high original : BitVec 64}
    (firstWord : Arm64CiliumCallerMOVSTPWriterWord20.Store (before := before) header low)
    (firstTag : Arm64CiliumCallerMOVSTPWriterTag20.Store (before := firstWord.after) header original)
    (secondWord : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := firstTag.after) header high)
    (secondTag : Arm64CiliumCallerMOVSTPWriterTag19.Store (before := secondWord.after) header
      (Arm64CiliumCallerMOVSTPWriterTag20.updated original))
    (s : Reference.AArch64.State) (profile : MemoryProfile)
    (lowBits : low = Arm64CiliumCallerNativeSTP.low s)
    (highBits : high = Arm64CiliumCallerNativeSTP.high s)
    (prior : Region before (view s.machine profile) (header.block 0) 0 (Reference.AArch64.sp s) 32) :
    Region secondTag.after (view (after s profile (address s)).machine (finalProfile profile (address s)))
      (header.block 0) 0 (Reference.AArch64.sp s) 32 := by
  have access := Arm64CiliumCallerMOVSTPWordBytes.access firstWord firstTag secondWord secondTag
  have rights := Arm64CiliumCallerNativeSTP.permissions profile (address s)
  refine ⟨?_,?_,?_⟩
  · intro i
    simpa only [view,rights.1,CC.Mem.perm,access] using prior.readable i
  · intro i
    simpa only [view,rights.2.1,CC.Mem.perm,access] using prior.writable i
  · intro i readable
    simp only [Int.zero_add]
    have oldReadable : (view s.machine profile).readable (Reference.AArch64.sp s+BitVec.ofNat 64 i.val) = true := by
      simpa only [view,rights.1] using readable
    by_cases small : i.val < 16
    · have far : 16 ≤ (Reference.AArch64.sp s+BitVec.ofNat 64 i.val-address s).toNat := by
        rw [address,distance]
        exact (distances i).1 small
      have frame := Arm64CiliumCallerMOVSTPNativeBytes.view_outside s profile (address s)
        (Reference.AArch64.sp s+BitVec.ofNat 64 i.val) far
      have sourceFrame := Arm64CiliumCallerMOVSTPWordBytes.outside firstWord firstTag secondWord secondTag
        ⟨i.val,small⟩
      change CC.Mem.load .Mint8unsigned secondTag.after (header.block 0) (i.val : Int) =
        some (if (view (after s profile (address s)).machine (finalProfile profile (address s))).initialized
          (Reference.AArch64.sp s+BitVec.ofNat 64 i.val)
          then .Vint (((view (after s profile (address s)).machine (finalProfile profile (address s))).value
            (Reference.AArch64.sp s+BitVec.ofNat 64 i.val)).setWidth 32) else .Vundef)
      rw [sourceFrame,frame.2.2.1,frame.2.2.2]
      simpa only [Int.zero_add] using prior.bytes i oldReadable
    · have lower : 16 ≤ i.val := by omega
      have initialized : (finalProfile profile (address s)).initialized
          (Reference.AArch64.sp s+BitVec.ofNat 64 i.val) = true := by
        rw [Arm64CiliumCallerMOVSTPNativeBytes.initialized,address,distance,(distances i).2 lower]
        exact ite_eq_left (by have := i.isLt;omega)
      change CC.Mem.load .Mint8unsigned secondTag.after (header.block 0) (i.val : Int) =
        some (if (finalProfile profile (address s)).initialized (Reference.AArch64.sp s+BitVec.ofNat 64 i.val)
          then .Vint ((read_mem (Reference.AArch64.sp s+BitVec.ofNat 64 i.val)
            (after s profile (address s)).machine).setWidth 32) else .Vundef)
      rw [initialized,if_pos rfl]
      by_cases lowPart : i.val < 24
      · let j : Fin 8 := ⟨i.val-16,by omega⟩
        have index : i.val = 16+j.val := by dsimp only [j];omega
        have coordinate : address s+BitVec.ofNat 64 j.val =
            Reference.AArch64.sp s+BitVec.ofNat 64 i.val := by
          rw [index,BitVec.ofNat_add,address,BitVec.add_assoc]
        have native := Arm64CiliumCallerMOVSTPNativeBytes.low_byte s profile (address s) j
        rw [coordinate] at native
        rw [native,← lowBits]
        have offset : (i.val : Int) = 16+(j.val : Int) := by dsimp only [j];omega
        rw [offset]
        exact (Arm64CiliumCallerMOVSTPWordBytes.bytes firstWord firstTag secondWord secondTag j).1
      · let j : Fin 8 := ⟨i.val-24,by have := i.isLt;omega⟩
        have index : i.val = 24+j.val := by dsimp only [j];omega
        have coordinate : (address s+8#64)+BitVec.ofNat 64 j.val =
            Reference.AArch64.sp s+BitVec.ofNat 64 i.val := by
          rw [index,BitVec.ofNat_add,address,BitVec.add_assoc,
            show (16#64)+(8#64) = (24#64) by decide +kernel,BitVec.add_assoc]
        have native := Arm64CiliumCallerMOVSTPNativeBytes.high_byte s profile (address s) j
        rw [coordinate] at native
        rw [native,← highBits]
        have offset : (i.val : Int) = 24+(j.val : Int) := by dsimp only [j];omega
        rw [offset]
        exact (Arm64CiliumCallerMOVSTPWordBytes.bytes firstWord firstTag secondWord secondTag j).2

/-- The actual borrowed current cell reads and complete incoming relation
derive both operands. The same four source stores establish all32 final byte,
permission and initialization observations in either native pair mode. -/
theorem region {m before : CC.Mem} {header : Storage m} {low high original : BitVec 64}
    (firstWord : Arm64CiliumCallerMOVSTPWriterWord20.Store (before := before) header low)
    (firstTag : Arm64CiliumCallerMOVSTPWriterTag20.Store (before := firstWord.after) header original)
    (secondWord : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := firstTag.after) header high)
    (secondTag : Arm64CiliumCallerMOVSTPWriterTag19.Store (before := secondWord.after) header
      (Arm64CiliumCallerMOVSTPWriterTag20.updated original))
    (entry : Arm64CiliumCallerHeaderSource.Header m) (sources : Arm64CiliumCallerHeaderSource.Sources m)
    (words : Arm64CiliumCallerTables.Table false m) (tags : Arm64CiliumCallerTables.Table true m)
    (wordCells : Arm64CiliumCallerInitializers.Cells false m) (tagCells : Arm64CiliumCallerInitializers.Cells true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) =
      some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) =
      some (.Vptr (tagCells.block i) 0))
    {labels : Arm64CodeRegisters.Labels} {addresses : Arm64Registers.PointerOrigins}
    {origins : Reference.Provenance.AArch64.Origins} (s : Reference.AArch64.State) (profile : MemoryProfile)
    (rep : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      before.nextblock before (.Vptr entry.block 0) s)
    (word20 : CC.Mem.load .Mint64 before (wordCells.block 20) 0 = some (.Vlong low))
    (tag20 : CC.Mem.load .Mint8unsigned before (tagCells.block 20) 0 = some (.Vint (0#32)))
    (word19 : CC.Mem.load .Mint64 before (wordCells.block 19) 0 = some (.Vlong high))
    (tag19 : CC.Mem.load .Mint8unsigned before (tagCells.block 19) 0 = some (.Vint (0#32)))
    (prior : Region before (view s.machine profile) (header.block 0) 0 (Reference.AArch64.sp s) 32) :
    Region secondTag.after (view (after s profile (address s)).machine (finalProfile profile (address s)))
      (header.block 0) 0 (Reference.AArch64.sp s) 32 := by
  have bits := Arm64CiliumCallerMOVSTPOperands.operands entry sources words tags wordCells tagCells
    headerReads wordSlots tagSlots rep low high word20 tag20 word19 tag19
  exact word_region firstWord firstTag secondWord secondTag s profile bits.1 bits.2 prior

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPBytes
