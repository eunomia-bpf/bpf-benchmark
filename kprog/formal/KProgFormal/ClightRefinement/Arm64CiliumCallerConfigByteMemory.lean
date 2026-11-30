import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteReadWrite
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeMemory
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigByte

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteMemory

/-- The mature native memory view, with its actual current profile and bytes. -/
def view (s : Reference.AArch64.State) (profile : MemoryProfile) : Reference.Memory :=
  {value := s.machine.mem,readable := profile.readable,writable := profile.writable,initialized := profile.initialized}
theorem native_view (s : Reference.AArch64.State) (profile : MemoryProfile)
    (current : read_memory_profile s.machine = some profile) :
    Reference.AArch64.memory s = .ok (view s profile) := by
  simp [Reference.AArch64.memory,Reference.AArch64.profile,current,view]
  rfl

/-- The actual raw source loadbytes justifies the typed defined-byte load. -/
theorem source_read {before : CC.Mem} {src : CC.Block} (byte : BitVec 8)
    (read : CC.Mem.loadbytes before src 0 1 = some [.Byte byte]) :
    CC.Mem.load .Mint8unsigned before src 0 = some (.Vint (byte.setWidth 32)) := by
  have readable : CC.Mem.rangePerm before src 0 1 .Cur .Readable = true := by
    by_cases yes : CC.Mem.rangePerm before src 0 1 .Cur .Readable = true
    · exact yes
    · simp [CC.Mem.loadbytes,yes] at read
  have bytes : CC.Mem.getN 1 0 (CC.PMap.get src before.contents) = [.Byte byte] := by
    have actual := read
    simp only [CC.Mem.loadbytes,Int.zero_add,readable,ite_true] at actual
    exact Option.some.inj actual
  have valid : CC.Mem.validAccess before .Mint8unsigned src 0 .Readable = true := by
    change (CC.Mem.rangePerm before src 0 1 .Cur .Readable && true) = true
    rw [readable]
    rfl
  simp only [CC.Mem.load,valid,ite_true]
  change some (CC.decodeVal .Mint8unsigned (CC.Mem.getN 1 0 (CC.PMap.get src before.contents))) = _
  rw [bytes,Arm64CiliumCallerConfigByteCopyRead.decode_byte byte]

private theorem one_byte (s : Reference.AArch64.State) (address : BitVec 64) :
    read_mem_bytes 1 address s.machine = read_mem address s.machine := by
  simp only [read_mem_bytes]
  apply BitVec.eq_of_toNat_eq
  simpa only [BitVec.toNat_cast] using congrArg BitVec.toNat
    (BitVec.empty_bitvector_append_left (read_mem address s.machine) (by decide))

/-- The existing invocation Region plus actual source bytes derives native
permission, initialization and the actual checked-read value. Neither native
byte agreement nor read success is stipulated separately. -/
theorem observed {before : CC.Mem} {src : CC.Block}
    (s : Reference.AArch64.State) (profile : MemoryProfile) (address : BitVec 64) (byte : BitVec 8)
    (region : Arm64CiliumCallerNativeMemory.Region before (view s profile) src 0 address 1)
    (read : CC.Mem.loadbytes before src 0 1 = some [.Byte byte]) :
    MemoryMode.permitted profile.readable address 1 = true ∧
    profile.initialized address = true ∧ read_mem_bytes 1 address s.machine = byte := by
  have loaded := source_read byte read
  have valid : CC.Mem.validAccess before .Mint8unsigned src 0 .Readable = true := by
    by_cases yes : CC.Mem.validAccess before .Mint8unsigned src 0 .Readable = true
    · exact yes
    · simp [CC.Mem.load,yes] at loaded
  have rights := valid
  simp only [CC.Mem.validAccess,Bool.and_eq_true] at rights
  have readable : profile.readable address = true := by
    have binding := region.readable (0 : Fin 1)
    change profile.readable (address+0#64) = CC.Mem.perm before src (0+0) .Cur .Readable at binding
    rw [BitVec.add_zero] at binding
    rw [binding]
    exact CC.Mem.rangePerm_perm before src 0 (0+CC.sizeChunk .Mint8unsigned) .Cur .Readable rights.1
      0 (by decide) (by decide)
  have current := region.bytes (⟨0,by decide⟩ : Fin 1) (by
    change profile.readable (address+0#64) = true
    simpa only [BitVec.add_zero] using readable)
  change CC.Mem.load .Mint8unsigned before src (0+0) = some
    (if profile.initialized (address+0#64) then
      .Vint ((read_mem (address+0#64) s.machine).setWidth 32) else .Vundef) at current
  simp only [Int.zero_add,BitVec.add_zero] at current
  have same := current.symm.trans loaded
  have initialized : profile.initialized address = true := by
    cases actual : profile.initialized address with
    | false => simp [actual] at same
    | true => rfl
  have widened : (read_mem address s.machine).setWidth 32 = byte.setWidth 32 := by
    simpa only [initialized,ite_true,Option.some.injEq,CC.Val.Vint.injEq] using same
  have narrow := congrArg (fun word : BitVec 32 => word.setWidth 8) widened
  have actualByte : read_mem address s.machine = byte := by
    simpa only [BitVec.setWidth_setWidth_of_le _ (by decide : 8 ≤ 32),BitVec.setWidth_eq] using narrow
  refine ⟨?_,initialized,(one_byte s address).trans actualByte⟩
  simp [MemoryMode.permitted,readable]

/-- The original first LDRB uses the derived permission and actual byte. Its
ordered one-byte read event and initialization are consequences of that read;
the original site must really be reached with its fetched code and X8 address. -/
theorem step {before : CC.Mem} {src : CC.Block}
    (origin : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (address : BitVec 64) (byte : BitVec 8)
    (region : Arm64CiliumCallerNativeMemory.Region before (view s profile) src 0 address 1)
    (read : CC.Mem.loadbytes before src 0 1 = some [.Byte byte])
    (pc : Reference.AArch64.pc s = origin+20#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (base : Reference.AArch64.gpr s 8 = address)
    (profileRead : read_memory_profile s.machine = some profile)
    (noError : read_err s.machine = .None) :
    Reference.AArch64.step s = ⟨Arm64CiliumCallerNativeConfigByte.after s 0 profile address,
      [.memory .read address [byte] true],none⟩ := by
  obtain ⟨readable,initialized,value⟩ := observed s profile address byte region read
  have actualByte : read_mem address s.machine = byte := (one_byte s address).symm.trans value
  have actual := Arm64CiliumCallerNativeConfigByte.at_site origin s 0 profile address pc code base profileRead readable noError
  have event : Arm64CiliumCallerNativeConfigByte.observation s profile address =
      .memory .read address [byte] true := by
    simp [Arm64CiliumCallerNativeConfigByte.observation,MemoryMode.permitted,initialized,actualByte]
  simpa only [event] using actual

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteMemory
