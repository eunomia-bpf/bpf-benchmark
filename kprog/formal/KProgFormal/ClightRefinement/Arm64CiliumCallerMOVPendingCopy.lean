import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVADRPPair
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVRegisters

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVPendingCopy
open Arm64CiliumCallerMOVWrite (Resources Effect)
open Arm64CiliumCallerMOVContext (TableBinding)
open Arm64CiliumCallerMOVGPRFrame (Cells)
open Arm64CiliumCallerMOVRegisters (Extra)
open Arm64CiliumCallerMOVADRPPending (Pending)
open Arm64CiliumCallerNativeContextMOV (after)

/-- R0's own clause and actual pointer/tag1 walk derive the current operand.
The complete incoming relation is not assumed while X8 is pending. -/
theorem incoming {labels addresses origins memory entry s configAddress gotPage}
    (h : Pending labels addresses origins memory (.Vptr entry 0) s configAddress gotPage)
    (table r0Cell tags r0Tag ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (reads : Arm64CiliumCallerMOVReaders.Reads memory entry table r0Cell tags r0Tag ctx ofs) :
    Arm64Registers.ValueRep addresses (.Vptr ctx ofs) (Reference.AArch64.gpr s 0) := by
  obtain ⟨value,raw,tag,read,bits,coordinate⟩ := h.gpr 0 (by decide +kernel)
  have observed := Arm64CiliumCallerMOVReaders.observation memory entry table r0Cell tags r0Tag ctx ofs reads
  have same := Option.some.inj (read.symm.trans observed)
  have valueEq : value = .Vptr ctx ofs := congrArg Prod.fst same
  have tagEq := CC.Val.Vint.inj (congrArg Prod.snd same)
  have exactTag : tag = 1 := by
    simpa using congrArg (fun bits : BitVec 32 => bits.setWidth 8) tagEq
  rw [valueEq] at bits
  rw [exactTag] at coordinate
  have rawValue : Reference.AArch64.gpr s 0 = raw := by
    simpa [Arm64CodeRegisters.Coordinate,Reference.Provenance.AArch64.materialize] using coordinate
  rw [rawValue]
  exact bits

private theorem native_other : ∀ i : Fin 31,i ≠ 19 →
    StateField.GPR (BitVec.ofNat 5 i.val) ≠ .GPR (19#5) := by decide +kernel

/-- Reuse the original MOV's SAME actual store effect and memory frames.
The source symbol pointer and native GOT page remain separate through MOV. -/
theorem copy {initial memory final : CC.Mem} {e : CC.Env}
    {entry sp table word tags tagCell ctx r0Cell r0Tag vectors : CC.Block}
    {oldSP : CC.Val} {ofs : CC.Integers.Ptrofs} {flagCells : Fin 4 → CC.Block}
    (resources : Resources e memory entry sp table word tags tagCell oldSP)
    (tableBinding : TableBinding e table) (extra : Extra e memory entry sp vectors flagCells)
    (effect : Effect initial memory final e word tagCell ctx ofs)
    (blocks : Bool → Fin 31 → CC.Block) (cells : Cells e memory table tags blocks)
    (reads : Arm64CiliumCallerMOVReaders.Reads memory entry table r0Cell tags r0Tag ctx ofs)
    {labels addresses origins} (s : Reference.AArch64.State) (configAddress gotPage : BitVec 64)
    (h : Pending labels addresses origins memory (.Vptr entry 0) s configAddress gotPage) :
    Pending labels addresses origins final (.Vptr entry 0) (after s) configAddress gotPage := by
  rcases Arm64CiliumCallerNativeContextMOV.frame s with ⟨_,_,_,fields,_,_,_,program,_,_,_⟩
  have unchanged (i : Fin 31) (different : i ≠ 19) : Reference.AArch64.gpr (after s) i =
      Reference.AArch64.gpr s i := fields (.GPR (BitVec.ofNat 5 i.val))
        (by intro impossible;cases impossible) (native_other i different)
  have stack : Reference.AArch64.sp (after s) = Reference.AArch64.sp s :=
    fields (.GPR (31#5)) (by decide +kernel) (by decide +kernel)
  have vector (i : Fin 32) : Reference.AArch64.readVector (after s) i = Reference.AArch64.readVector s i :=
    fields (.SFP (BitVec.ofNat 5 i.val)) (by intro impossible;cases impossible) (by intro impossible;cases impossible)
  have bits (flag : PFlag) : read_flag flag (after s).machine = read_flag flag s.machine := by
    change r (.FLAG flag) (after s).machine = r (.FLAG flag) s.machine
    exact fields (.FLAG flag) (by intro impossible;cases impossible) (by intro impossible;cases impossible)
  refine ⟨?_,?_,?_,?_,?_,h.symbol,?_⟩
  · intro i not8
    by_cases selected : i = 19
    · subst i
      exact Arm64CiliumCallerMOVContext.register resources tableBinding effect addresses origins labels s
        (incoming h table r0Cell tags r0Tag ctx ofs reads)
    · obtain ⟨value,raw,tag,read,valueRep,coordinate⟩ := h.gpr i not8
      refine ⟨value,raw,tag,?_,valueRep,?_⟩
      · exact (Arm64CiliumCallerMOVGPRFrame.other_gpr resources tableBinding effect blocks cells i selected).trans read
      · rw [unchanged i selected]
        exact Arm64CodeRegisters.coordinate_transport program coordinate
  · obtain ⟨offset,read,coordinate⟩ := h.sp
    exact ⟨offset,(Arm64CiliumCallerMOVRegisters.sp_frame resources extra effect).trans read,stack.trans coordinate⟩
  · intro i
    rw [Arm64CiliumCallerMOVRegisters.vectors_frame resources extra effect i,vector i]
    exact h.vectors i
  · change Arm64EntryMemory.flags final.nextblock final (.Vptr entry 0) = _
    rw [Arm64CiliumCallerMOVRegisters.flags_frame resources extra effect]
    simpa only [Arm64Nop.FlagsRepresent,bits] using h.flags
  · exact (Arm64CiliumCallerMOVGPRFrame.other_gpr resources tableBinding effect blocks cells 8 (by decide +kernel)).trans h.source8
  · exact (unchanged 8 (by decide +kernel)).trans h.native8

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVPendingCopy
