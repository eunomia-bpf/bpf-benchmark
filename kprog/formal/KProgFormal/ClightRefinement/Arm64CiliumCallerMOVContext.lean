import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVWrite
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeContextMOV
import KProgFormal.ClightRefinement.Arm64CodeRegisters

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContext
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerMOVWrite (Resources Effect)

/-- The original word table has its OWN actual caller allocation binding.
This is not a dense-array identification with its borrowed cell pointers. -/
def TableBinding (e : CC.Env) (table : CC.Block) : Prop :=
  e.get ___a64_cells = some (table,CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31)

/-- Follow the reached header and both real slot19 pointers after the SAME
two stores. Successful imported loads supply every checked-reader bound. -/
theorem observation {initial m after : CC.Mem} {e : CC.Env}
    {entry sp table word tags tagCell ctx : CC.Block} {oldSP : CC.Val} {ofs : CC.Integers.Ptrofs}
    (resources : Resources e m entry sp table word tags tagCell oldSP)
    (tableBinding : TableBinding e table) (effect : Effect initial m after e word tagCell ctx ofs) :
    Arm64EntryMemory.gpr after.nextblock after (.Vptr entry 0) 19 = some (.Vptr ctx ofs,.Vint 1) := by
  have headerFrame := effect.other _ _ _ resources.header (by decide) (by decide)
  have tableFrame := effect.other _ _ _ tableBinding (by decide) (by decide)
  have tagsFrame := effect.other _ _ _ resources.tagTable (by decide) (by decide)
  have headerWord := (headerFrame .Mint64 0).trans resources.wordRoot
  have headerTag := (headerFrame .Mint64 8).trans resources.tagRoot
  have slotWord := (tableFrame .Mint64 152).trans resources.wordSlot
  have slotTag := (tagsFrame .Mint64 152).trans resources.tagSlot
  have cells : Arm64EntryMemory.field after.nextblock CC.Mptr after (.Vptr entry 0) Arm64Program._cells =
      some (.Vptr table 0) := Arm64ProducerEntryView.header_field_readback after entry 0 _ headerWord
  have tagged : Arm64EntryMemory.field after.nextblock CC.Mptr after (.Vptr entry 0) Arm64Program._tag_cells =
      some (.Vptr tags 0) := Arm64ProducerEntryView.header_field_readback after entry 1 _ headerTag
  have wordSlot : Arm64EntryMemory.load after.nextblock CC.Mptr after (.Vptr table 152) =
      some (.Vptr word 0) := Arm64ProducerEntryView.checked_load _ after table 152 _ slotWord
  have tagSlot : Arm64EntryMemory.load after.nextblock CC.Mptr after (.Vptr tags 152) =
      some (.Vptr tagCell 0) := Arm64ProducerEntryView.checked_load _ after tags 152 _ slotTag
  have valueRead : Arm64EntryMemory.load after.nextblock .Mint64 after (.Vptr word 0) =
      some (.Vptr ctx ofs) := Arm64ProducerEntryView.checked_load _ after word 0 _ effect.word
  have kindRead : Arm64EntryMemory.load after.nextblock .Mint8unsigned after (.Vptr tagCell 0) =
      some (.Vint 1) := Arm64ProducerEntryView.checked_load _ after tagCell 0 _ effect.tag
  simp only [Arm64EntryMemory.gpr,cells,tagged,bind,pure,Option.bind_some]
  change (do
    let c ← Arm64EntryMemory.load after.nextblock CC.Mptr after (.Vptr table 152)
    let t ← Arm64EntryMemory.load after.nextblock CC.Mptr after (.Vptr tags 152)
    let value ← Arm64EntryMemory.load after.nextblock .Mint64 after c
    let kind ← Arm64EntryMemory.load after.nextblock .Mint8unsigned after t
    pure (value,kind)) = _
  rw [wordSlot,tagSlot]
  change (do
    let value ← Arm64EntryMemory.load after.nextblock .Mint64 after (.Vptr word 0)
    let kind ← Arm64EntryMemory.load after.nextblock .Mint8unsigned after (.Vptr tagCell 0)
    pure (value,kind)) = _
  rw [valueRead,kindRead]
  rfl

/-- Establish the existing code-aware register clause FOR R19 from its
actual consumer observation and CURRENT native X0 binding. Labels and
origins are arbitrary; no final register relation is assumed. -/
theorem register {initial m after : CC.Mem} {e : CC.Env}
    {entry sp table word tags tagCell ctx : CC.Block} {oldSP : CC.Val} {ofs : CC.Integers.Ptrofs}
    (resources : Resources e m entry sp table word tags tagCell oldSP)
    (tableBinding : TableBinding e table) (effect : Effect initial m after e word tagCell ctx ofs)
    (addresses : Arm64Registers.PointerOrigins) (origins : Reference.Provenance.AArch64.Origins)
    (labels : Arm64CodeRegisters.Labels) (s : Reference.AArch64.State)
    (input : Arm64Registers.ValueRep addresses (.Vptr ctx ofs) (Reference.AArch64.gpr s 0)) :
    ∃ value raw tag,
      Arm64EntryMemory.gpr after.nextblock after (.Vptr entry 0) 19 = some (value,.Vint (tag.setWidth 32)) ∧
      Arm64Registers.ValueRep addresses value raw ∧
      Arm64CodeRegisters.Coordinate labels origins (Arm64CiliumCallerNativeContextMOV.after s) raw tag
        (Reference.AArch64.gpr (Arm64CiliumCallerNativeContextMOV.after s) 19) := by
  refine ⟨.Vptr ctx ofs,Reference.AArch64.gpr s 0,1,observation resources tableBinding effect,input,?_⟩
  simp only [Arm64CodeRegisters.Coordinate,Reference.Provenance.AArch64.materialize,
    show (1#8) ≠ 9#8 by decide,show (1#8) ≠ 4#8 by decide,show (1#8) ≠ 10#8 by decide,ite_false]
  exact (Arm64CiliumCallerNativeContextMOV.frame s).2.1

/-- Pair the SAME original166-step MOV execution with the retained native
MOV X19,X0 at its actual fetch site. Keep its two-store effect and derive
the R19 consumer/coordinate, without supplying a post-register oracle. -/
theorem paired {args : List CC.Val} {initial heap m : CC.Mem} {e : CC.Env} {entryTemps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e entryTemps heap)
    (access : m.access = heap.access) (entry sp table word tags tagCell ctx r0Cell r0Tag : CC.Block)
    (oldSP : CC.Val) (ofs : CC.Integers.Ptrofs)
    (resources : Resources e m entry sp table word tags tagCell oldSP) (tableBinding : TableBinding e table)
    (reads : Arm64CiliumCallerMOVReaders.Reads m entry table r0Cell tags r0Tag ctx ofs)
    (addresses : Arm64Registers.PointerOrigins) (origins : Reference.Provenance.AArch64.Origins)
    (labels : Arm64CodeRegisters.Labels) (s : Reference.AArch64.State)
    (input : Arm64Registers.ValueRep addresses (.Vptr ctx ofs) (Reference.AArch64.gpr s 0))
    (origin : BitVec 64) (pc : Reference.AArch64.pc s = origin+12#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (noError : read_err s.machine = .None) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ after, Effect initial m after e word tagCell ctx ofs ∧
      InternalRun ge 166 (.State procedure Arm64CiliumCallerMOVPrefix.loop k e le m)
        (.State procedure .Sskip k e (Arm64CiliumCallerMOVReaders.temps le ctx ofs) after) ∧
      Arm64EntryMemory.gpr after.nextblock after (.Vptr entry 0) 19 = some (.Vptr ctx ofs,.Vint 1) ∧
      Reference.AArch64.step s = ⟨Arm64CiliumCallerNativeContextMOV.after s,[],none⟩ ∧
      (∃ value raw tag,
        Arm64EntryMemory.gpr after.nextblock after (.Vptr entry 0) 19 = some (value,.Vint (tag.setWidth 32)) ∧
        Arm64Registers.ValueRep addresses value raw ∧
        Arm64CodeRegisters.Coordinate labels origins (Arm64CiliumCallerNativeContextMOV.after s) raw tag
          (Reference.AArch64.gpr (Arm64CiliumCallerNativeContextMOV.after s) 19)) := by
  obtain ⟨after,effect,run⟩ := Arm64CiliumCallerMOVWrite.execute entered access
    entry sp table word tags tagCell ctx r0Cell r0Tag oldSP ofs resources reads addresses
    (Reference.AArch64.gpr s 0) input le k
  exact ⟨after,effect,run,observation resources tableBinding effect,
    Arm64CiliumCallerNativeContextMOV.at_site origin s pc code noError,
    register resources tableBinding effect addresses origins labels s input⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContext
