import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteAddress
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteRegisters

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigBytePair
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

/-- Pair the ORIGINAL reached data read/metadata/scalar-write path with the
actual fetched first LDRB, its ordered defined-byte event and complete native
register relation. Source-byte/native value and read permission follow from
the EXISTING current invocation Region; physical X8 follows from the original
borrowed pointer/tag loads and input relation. The local copy and both writer
stores are executed and retained as actual effects, not supplied Runs. -/
theorem execute {m before : CC.Mem} {args : List CC.Val} {initial heap : CC.Mem} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial (allocation m).1 temps heap)
    (entry : Header m) (sources : Sources m) (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (headerReads : Arm64CiliumCallerHeaderSequence.Initialized entry sources before 12)
    (wordSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0))
    (vectors : Arm64CiliumCallerVectorSource.Storage m)
    (vectorPointers : Arm64CiliumCallerVectorPointerLoopSequence.Initialized entry vectors before 32)
    (tag8 : CC.Mem.load .Mint8unsigned before (tagCells.block 8) 0 = some (.Vint 6))
    (oldSP : CC.Val) (spRead : CC.Mem.load .Mint64 before (sources.block 5) 0 = some oldSP)
    (wordRight : CC.Mem.validAccess before .Mint64 (wordCells.block 9) 0 .Writable = true)
    (tagRight : CC.Mem.validAccess before .Mint8unsigned (tagCells.block 9) 0 .Writable = true)
    (xdpBlock abiBlock src dst : CC.Block) (xdp abi byte : BitVec 8)
    (xdpBinding : (allocation m).1.get ___a64_sim_is_xdp = some (xdpBlock,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned before xdpBlock 0 = some (.Vint (xdp.setWidth 32)))
    (abiBinding : (allocation m).1.get ___a64_sim_abi_kind = some (abiBlock,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned before abiBlock 0 = some (.Vint (abi.setWidth 32)))
    (stored : CC.Mem.load .Mint64 before (wordCells.block 8) 0 = some (.Vptr src 0))
    (read : CC.Mem.loadbytes before src 0 1 = some [.Byte byte])
    (right : CC.Mem.validAccess before .Mint8unsigned dst 0 .Writable = true)
    (localBinding : (allocation m).1.get ___kprog_c_load_value__38 = some (dst,CC.tuchar))
    (le : CC.TempEnv) (k : CC.Cont)
    (tag : le.get ___a64_memory_tag__2 = some (.Vint 6))
    (selected : le.get ___a64_memory_source__2 = some (.Vint 3))
    (width : le.get ___a64_l_width__4 = some (.Vint (1#32)))
    (offset : le.get ___a64_memory_off__2 = some (.Vlong 0))
    {labels addresses origins} (origin : BitVec 64) (s : Reference.AArch64.State)
    (profile : MemoryProfile) (address : BitVec 64)
    (input : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
      before.nextblock before (.Vptr entry.block 0) s)
    (addressBinding : addresses src = some address)
    (region : Arm64CiliumCallerNativeMemory.Region before (Arm64CiliumCallerConfigByteMemory.view s profile) src 0 address 1)
    (pc : Reference.AArch64.pc s = origin+20#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (profileRead : read_memory_profile s.machine = some profile)
    (noError : read_err s.machine = .None) :
    ∃ copied : Arm64CiliumCallerConfigByteCopy.Stores before src dst,
      ∃ written : Arm64CiliumCallerConfigByteWrite.Stores copied.after wordCells tagCells byte,
      ∃ reached : CC.TempEnv,
      copied.value = .Byte byte ∧
      CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerConfigByteDataTag.rest
          (Arm64CiliumCallerConfigByteDataTag.continuation
            (Arm64CiliumCallerConfigByteTagPrefix.afterRead (Arm64CiliumCallerConfigByteFaultExit.continuation k)))
          (allocation m).1 le before) CC.E0
        (.State procedure Arm64CiliumCallerConfigByteWriterCall.post (Arm64CiliumCallerConfigByteWriterCall.tail k) (allocation m).1
          (Arm64CiliumCallerConfigByteWriterCall.resultEnv
            (Arm64CiliumCallerConfigByteResultTag.resultEnv reached (tagCells.block 8))) written.after) ∧
      Reference.AArch64.step s = ⟨Arm64CiliumCallerNativeConfigByte.after s 0 profile address,
        [.memory .read address [byte] true],none⟩ ∧
      Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val)
        written.after.nextblock written.after (.Vptr entry.block 0)
        (Arm64CiliumCallerNativeConfigByte.after s 0 profile address) ∧
      (Arm64CiliumCallerNativeConfigByte.after s 0 profile address).machine.mem = s.machine.mem ∧
      (Arm64CiliumCallerNativeConfigByte.after s 0 profile address).machine.memoryProfile = s.machine.memoryProfile ∧
      (Arm64CiliumCallerNativeConfigByte.after s 0 profile address).machine.program = s.machine.program := by
  obtain ⟨copied,written,reached,actualByte,run⟩ := Arm64CiliumCallerConfigByteReadWrite.execute entered
    entry sources words tags wordCells tagCells headerReads wordSlots tagSlots tag8 oldSP spRead wordRight tagRight
    xdpBlock abiBlock src dst xdp abi byte xdpBinding xdpRead abiBinding abiRead stored read right localBinding
    le k tag selected width offset
  have copiedInput := Arm64CiliumCallerConfigByteCopyFrames.represents copied localBinding entry sources words tags
    headerReads wordSlots tagSlots vectors vectorPointers s input
  have headers := Arm64CiliumCallerConfigByteCopyFrames.header copied localBinding entry sources headerReads
  have wordReads := Arm64CiliumCallerConfigByteCopyFrames.table_slots copied localBinding false words wordCells wordSlots
  have tagReads := Arm64CiliumCallerConfigByteCopyFrames.table_slots copied localBinding true tags tagCells tagSlots
  have pointers := Arm64CiliumCallerConfigByteCopyFrames.pointers copied localBinding entry vectors vectorPointers
  obtain ⟨readable,initialized,nativeByte⟩ := Arm64CiliumCallerConfigByteMemory.observed s profile address byte region read
  let nativeStores : Arm64CiliumCallerConfigByteWrite.Stores copied.after wordCells tagCells
      (read_mem_bytes 1 address s.machine) := {
    middle := written.middle
    after := written.after
    word := by simpa only [nativeByte] using written.word
    tag := written.tag }
  have related := Arm64CiliumCallerConfigByteRegisters.represents s profile address nativeStores entry sources words tags
    headers wordReads tagReads vectors pointers copiedInput profileRead readable
  have base := Arm64CiliumCallerConfigByteAddress.base entry sources words tags wordCells tagCells
    headerReads wordSlots tagSlots src address stored tag8 s input addressBinding
  have native := Arm64CiliumCallerConfigByteMemory.step origin s profile address byte region read pc code base profileRead noError
  rcases Arm64CiliumCallerNativeConfigByte.frame s 0 profile address profileRead readable with
    ⟨_,_,_,_,memory,profileSame,_,program,_,_,_⟩
  exact ⟨copied,written,reached,actualByte,run,native,related,memory,profileSame,program⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigBytePair
