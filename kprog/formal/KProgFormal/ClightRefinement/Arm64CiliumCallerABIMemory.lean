import KProgFormal.ClightRefinement.Arm64CiliumCallerOutsideMemory

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerABIMemory
open Arm64CiliumCallerStoreFrames (Stores Unwritten)
open Arm64CiliumCallerContext (ABI offset)
open Arm64CiliumCallerNativeFirstSTR (address after)

variable {m supplied : CC.Mem} {locals : Arm64CiliumCallerDefaults.Locals m}
  {storage : Arm64CiliumCallerHeaderTailValues.Storage m} {base original : BitVec 64}

/-- Allocator-derived separation covers the fresh ABI object. No old-caller
frontier or provider-purity assumption is used. All current load results,
including failures and pointer fragments, are preserved. -/
theorem abi_frame (stores : Stores (supplied := supplied) locals storage base original)
    (abi : ABI m) (c : CC.Chunk) (o : Int) :
    CC.Mem.load c stores.tags.after abi.block o = CC.Mem.load c supplied abi.block o :=
  Arm64CiliumCallerStoreFrames.bound_frame stores abi.binding
    (by decide +kernel : Unwritten Arm64CiliumCallerUnit.___a64_sim_abi) c o

/-- The same source frontier test, including refusal, survives these stores. -/
theorem abi_checked (stores : Stores (supplied := supplied) locals storage base original)
    (abi : ABI m) (c : CC.Chunk) (o : CC.Integers.Ptrofs) :
    Arm64EntryMemory.load stores.tags.after.nextblock c stores.tags.after (.Vptr abi.block o) =
      Arm64EntryMemory.load supplied.nextblock c supplied (.Vptr abi.block o) :=
  Arm64CiliumCallerStoreFrames.checked_bound stores abi.binding
    (by decide +kernel : Unwritten Arm64CiliumCallerUnit.___a64_sim_abi) c o

/-- BOTH real ABI pointer slots retain their CURRENT supplied results.
Their earlier initialization is not transported across an arbitrary provider. -/
theorem abi_reads (stores : Stores (supplied := supplied) locals storage base original)
    (abi : ABI m) (results : Bool → CC.Block) (resultOffsets : Bool → CC.Integers.Ptrofs)
    (read : ∀ which,CC.Mem.load .Mint64 supplied abi.block (offset which) =
      some (.Vptr (results which) (resultOffsets which))) :
    ∀ which,CC.Mem.load .Mint64 stores.tags.after abi.block (offset which) =
      some (.Vptr (results which) (resultOffsets which)) :=
  fun which => (abi_frame stores abi .Mint64 (offset which)).trans (read which)

/-- Preserve a word of an actual unwritten allocated object with existing
location/value origins and native contents. This also covers fresh locals,
using actual allocator injectivity rather than an assumed physical alias rule. -/
theorem bound_word (stores : Stores (supplied := supplied) locals storage base original)
    {id : CC.Ident} {ty : CC.Ty} {block : CC.Block}
    (binding : (Arm64CiliumCallerLink.allocation m).1.get id = some (block,ty))
    (unwritten : Unwritten id) (o : CC.Integers.Ptrofs)
    (addresses : Arm64Registers.PointerOrigins) (physical : BitVec 64)
    (value : CC.Val) (bits : BitVec 64) (s : Reference.AArch64.State) (profile : MemoryProfile)
    (location : Arm64Registers.ValueRep addresses (.Vptr block o) physical)
    (read : CC.Mem.loadv .Mint64 supplied (.Vptr block o) = some value)
    (represented : Arm64Registers.ValueRep addresses value bits)
    (native : read_mem_bytes 8 physical s.machine = bits)
    (outside : ∀ i : Fin 8,8 ≤ (physical+BitVec.ofNat 64 i.val-address s).toNat) :
    CC.Mem.loadv .Mint64 stores.tags.after (.Vptr block o) = some value ∧
    Arm64Registers.ValueRep addresses (.Vptr block o) physical ∧
    Arm64Registers.ValueRep addresses value bits ∧
    read_mem_bytes 8 physical (after s profile).machine = bits := by
  refine ⟨?_,location,represented,
    (Arm64CiliumCallerOutsideMemory.native_word s profile physical outside).trans native⟩
  change CC.Mem.load .Mint64 stores.tags.after block (CC.Integers.Ptrofs.unsigned o) = some value
  exact (Arm64CiliumCallerStoreFrames.bound_frame stores binding unwritten .Mint64 _).trans read

/-- Inventory the two actual source ABI slots with their INITIAL location
and pointer-value bindings. Physical slots must be established by an actual
mapping; source ABI offsets0/8 are not equated to context input offsets0/4. -/
theorem abi_words (stores : Stores (supplied := supplied) locals storage base original)
    (abi : ABI m) (results : Bool → CC.Block) (resultOffsets : Bool → CC.Integers.Ptrofs)
    (addresses : Arm64Registers.PointerOrigins) (physical bits : Bool → BitVec 64)
    (s : Reference.AArch64.State) (profile : MemoryProfile)
    (location : ∀ which,Arm64Registers.ValueRep addresses
      (.Vptr abi.block (CC.Integers.Ptrofs.repr (offset which))) (physical which))
    (read : ∀ which,CC.Mem.load .Mint64 supplied abi.block (offset which) =
      some (.Vptr (results which) (resultOffsets which)))
    (represented : ∀ which,Arm64Registers.ValueRep addresses
      (.Vptr (results which) (resultOffsets which)) (bits which))
    (native : ∀ which,read_mem_bytes 8 (physical which) s.machine = bits which)
    (outside : ∀ which (i : Fin 8),
      8 ≤ (physical which+BitVec.ofNat 64 i.val-address s).toNat) :
    (∀ c o,CC.Mem.load c stores.tags.after abi.block o = CC.Mem.load c supplied abi.block o) ∧
    ∀ which,
      CC.Mem.load .Mint64 stores.tags.after abi.block (offset which) =
        some (.Vptr (results which) (resultOffsets which)) ∧
      Arm64Registers.ValueRep addresses
        (.Vptr abi.block (CC.Integers.Ptrofs.repr (offset which))) (physical which) ∧
      Arm64Registers.ValueRep addresses (.Vptr (results which) (resultOffsets which)) (bits which) ∧
      read_mem_bytes 8 (physical which) (after s profile).machine = bits which := by
  refine ⟨abi_frame stores abi,?_⟩
  intro which
  have slot : CC.Integers.Ptrofs.unsigned (CC.Integers.Ptrofs.repr (offset which)) = offset which := by
    cases which <;> decide +kernel
  have initial : CC.Mem.loadv .Mint64 supplied
      (.Vptr abi.block (CC.Integers.Ptrofs.repr (offset which))) =
      some (.Vptr (results which) (resultOffsets which)) := by
    change CC.Mem.load .Mint64 supplied abi.block _ = _
    rw [slot];exact read which
  obtain ⟨loaded,located,value,word⟩ := bound_word stores abi.binding
    (by decide +kernel : Unwritten Arm64CiliumCallerUnit.___a64_sim_abi)
    (CC.Integers.Ptrofs.repr (offset which)) addresses (physical which)
    (.Vptr (results which) (resultOffsets which)) (bits which) s profile
    (location which) initial (represented which) (native which) (outside which)
  refine ⟨?_,located,value,word⟩
  change CC.Mem.load .Mint64 stores.tags.after abi.block _ = _ at loaded
  rw [slot] at loaded
  exact loaded

end KProgFormal.ClightRefinement.Arm64CiliumCallerABIMemory
