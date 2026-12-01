import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddWrite
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeConfigAdd
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddStuck

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddLink
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigLdpWrite (Stores)
open Arm64CiliumCallerConfigLdpResult (gpr_of_loads frame)

/-- After the register 12 write of the ADD the entry readers return (x + 14, tag 2) for register 12. -/
theorem post_gpr12 {m : CC.Mem} {entry wordTable tagTable wc tc : CC.Block} {y : BitVec 64}
    (effect : Stores m wc tc (.Vlong y) 2)
    (wordRoot : CC.Mem.load .Mint64 m entry 0 = some (.Vptr wordTable 0))
    (tagRoot : CC.Mem.load .Mint64 m entry 8 = some (.Vptr tagTable 0))
    (wordSlot : CC.Mem.load .Mint64 m wordTable 96 = some (.Vptr wc 0))
    (tagSlot : CC.Mem.load .Mint64 m tagTable 96 = some (.Vptr tc 0))
    (entryW : entry ≠ wc) (entryT : entry ≠ tc) (wtW : wordTable ≠ wc) (wtT : wordTable ≠ tc)
    (ttW : tagTable ≠ wc) (ttT : tagTable ≠ tc) (different : wc ≠ tc) :
    Arm64EntryMemory.gpr effect.after.nextblock effect.after (.Vptr entry 0) 12 = some (.Vlong y,.Vint 2) := by
  have word : CC.Mem.load .Mint64 effect.after wc 0 = some (.Vlong y) :=
    (CC.Mem.load_store_other effect.tag .Mint64 wc 0 (.inl different)).trans (CC.Mem.load_store_same effect.word)
  have kind : CC.Mem.load .Mint8unsigned effect.after tc 0 = some (.Vint 2) := CC.Mem.load_store_same effect.tag
  exact gpr_of_loads (by decide)
    ((frame effect entry entryW entryT .Mint64 0).trans wordRoot) ((frame effect entry entryW entryT .Mint64 8).trans tagRoot)
    (by simpa using (frame effect wordTable wtW wtT .Mint64 96).trans wordSlot)
    (by simpa using (frame effect tagTable ttW ttT .Mint64 96).trans tagSlot) word kind

/-- Register clause of X12 for the post state of the native ADD X12,X9,#14: the Clight cells hold
(x + 14, tag 2) and the native X9 is the number x, so the physical X12 is x + 14. -/
theorem register12 {memory : CC.Mem} {entry : CC.Val} {frontier : CC.Block}
    (labels : Arm64CodeRegisters.Labels) (addresses : Arm64Registers.PointerOrigins)
    (origins : Reference.Provenance.AArch64.Origins) (s : Reference.AArch64.State) (x : BitVec 64)
    (gpr12 : Arm64EntryMemory.gpr frontier memory entry 12 = some (.Vlong (x+14),.Vint 2))
    (native9 : Reference.AArch64.gpr s 9 = x) :
    ∃ value raw tag, Arm64EntryMemory.gpr frontier memory entry 12 = some (value,.Vint (tag.setWidth 32)) ∧
      Arm64Registers.ValueRep addresses value raw ∧
      Arm64CodeRegisters.Coordinate labels origins (Arm64CiliumCallerNativeConfigAdd.after s) raw tag
        (Reference.AArch64.gpr (Arm64CiliumCallerNativeConfigAdd.after s) 12) := by
  refine ⟨_,x+14,2,gpr12,rfl,?_⟩
  have physical := (Arm64CiliumCallerNativeConfigAdd.gprs s 12).trans (if_pos rfl)
  simp only [Arm64CodeRegisters.Coordinate,Reference.Provenance.AArch64.materialize]
  rw [physical,native9]
  have h9 : ¬ ((2#8) = 9#8) := by decide
  have h4 : ¬ ((2#8) = 4#8) := by decide
  have h10 : ¬ ((2#8) = 10#8) := by decide
  simp [h9,h4,h10]

/-- The native X9 is the number `x` of the Clight register 9 (value `x`, tag 2) under the
complete input relation; tag 2 materializes unchanged. -/
theorem native9 {labels addresses origins frontier memory entry} (s : Reference.AArch64.State)
    (h : Arm64CodeRegisters.Represents labels addresses origins (fun i => i.val) frontier memory entry s)
    (x : BitVec 64)
    (read9 : Arm64EntryMemory.gpr frontier memory entry 9 = some (.Vlong x,.Vint 2)) :
    Reference.AArch64.gpr s 9 = x := by
  obtain ⟨value,raw,tag,read,bits,coordinate⟩ := h.gpr 9
  have same : (CC.Val.Vlong x,CC.Val.Vint 2) = (value,.Vint (tag.setWidth 32)) :=
    Option.some.inj (read9.symm.trans read)
  have valueEq : CC.Val.Vlong x = value := congrArg Prod.fst same
  have tagEq := CC.Val.Vint.inj (congrArg Prod.snd same)
  subst value
  have actualTag : tag = 2#8 := by
    have e := (congrArg (fun word : BitVec 32 => word.setWidth 8) tagEq).symm
    simp only [BitVec.setWidth_setWidth_of_le _ (by decide : 8 ≤ 32),BitVec.setWidth_eq] at e
    exact e.trans (by decide)
  have actualRaw : raw = x := bits
  rw [actualTag,actualRaw] at coordinate
  simpa [Arm64CodeRegisters.Coordinate,Reference.Provenance.AArch64.materialize] using coordinate

open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpAddCalls (aluLoop tests body seq_run)
open Arm64CiliumCallerConfigLdpAddResult (alu_run gates_run gatesEnv ptrCall writeCall)

/-- The whole label24 `add x12, x9, #0xe` of the Cilium caller for a numeric register 9
(value `x`, tag 2): from the goto-resolved label through the width call, the operand reads, the
result switch, the gate chain and the pointer writer, back to the continuation of the label,
with the register 12 cells as the final memory. -/
theorem instruction_run {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (entry sp wordTable tagTable wordCell tagCell : CC.Block)
    (x : BitVec 64) (oldSP : CC.Val)
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (freeRead : e.get _kprog_arm64_program_read = none)
    (freeSource : e.get _kprog_arm64_alu_source = none)
    (freeTag : e.get _kprog_arm64_program_tag = none)
    (freePointer : e.get _kprog_arm64_program_pointer = none)
    (freeWrite : e.get _kprog_arm64_program_write_pointer = none)
    (observed : Arm64EntryMemory.gpr memory.nextblock memory (.Vptr entry 0) 9 = some (.Vlong x,.Vint 2))
    (spPointer : CC.Mem.load .Mint64 memory entry 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 memory sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 memory entry 0 = some (.Vptr wordTable 0))
    (wordSlot : CC.Mem.load .Mint64 memory wordTable 96 = some (.Vptr wordCell 0))
    (tagRoot : CC.Mem.load .Mint64 memory entry 8 = some (.Vptr tagTable 0))
    (tagSlot : CC.Mem.load .Mint64 memory tagTable 96 = some (.Vptr tagCell 0))
    (wordRight : CC.Mem.validAccess memory .Mint64 wordCell 0 .Writable = true)
    (tagRight : CC.Mem.validAccess memory .Mint8unsigned tagCell 0 .Writable = true)
    (wordHeader : entry ≠ wordCell) (wordTableOther : tagTable ≠ wordCell) :
    ∃ effect : Stores memory wordCell tagCell (.Vlong (x+14)) 2, ∃ reached,
      CC.Star (CC.Step2 ge) (.State procedure Arm64CiliumCallerConfigLdpLabel24.landed k e le memory) CC.E0
        (.State procedure .Sskip k e reached effect.after) := by
  obtain ⟨effect⟩ := Arm64CiliumCallerConfigLdpWrite.stores (value := .Vlong (x+14)) (tag := 2) wordRight tagRight
  let lenv := Arm64CiliumCallerConfigLdpWidth24.resultEnv le
  let K1 : CC.Cont := .Kloop1 Arm64CiliumCallerConfigLdpWidth24.body .Sbreak k
  let K0 : CC.Cont := .Kloop1 body .Sbreak K1
  have enter := Arm64CiliumCallerConfigLdpWidth24.enter e le memory k
  have exec := Arm64CiliumCallerConfigLdpWidth24.execute entered le memory k
  obtain ⟨n1,ops⟩ := Arm64CiliumCallerConfigLdpAddOperands.operands_run (frontier := memory.nextblock) e lenv memory K1 entry
    (.Vlong x) (fun _ => none) x (Arm64CiliumCallerConfigLdpWidth24.value le) entryBinding freeRead freeSource freeTag observed rfl
  let le5 := ((((((((lenv.set ___a64_alu_width (.Vint 8)).set _t'1272 (.Vlong x)).set ___a64_alu_lhs (.Vlong x)).set _t'1278 (.Vint 1)).set
          ___a64_alu_rhs (.Vlong 14)).set ___a64_alu_op (.Vint 0)).set _t'1279 (.Vint 2)).set ___a64_alu_src_tag (.Vint 2))
  have op5 : le5.get ___a64_alu_op = some (.Vint 0) := by
    simp (disch := decide +kernel) only [le5,CC.PTree.gss,CC.PTree.gso]
  have lhs5 : le5.get ___a64_alu_lhs = some (.Vlong x) := by
    simp (disch := decide +kernel) only [le5,CC.PTree.gss,CC.PTree.gso]
  have rhs5 : le5.get ___a64_alu_rhs = some (.Vlong 14) := by
    simp (disch := decide +kernel) only [le5,CC.PTree.gss,CC.PTree.gso]
  obtain ⟨n2,alu⟩ := alu_run e le5 memory (.Kseq tests K0) x op5 lhs5 rhs5
  let le6 := ((le5.set ___kprog_alu64_res (.Vlong 0)).set ___kprog_alu64_res (.Vlong (x+14))).set ___a64_alu_result (.Vlong (x+14))
  have width6 : le6.get ___a64_alu_width = some (.Vint 8) := by
    simp (disch := decide +kernel) only [le6,le5,CC.PTree.gss,CC.PTree.gso]
  have op6 : le6.get ___a64_alu_op = some (.Vint 0) := by
    simp (disch := decide +kernel) only [le6,le5,CC.PTree.gss,CC.PTree.gso]
  have tag6 : le6.get ___a64_alu_src_tag = some (.Vint 2) := by
    simp (disch := decide +kernel) only [le6,le5,CC.PTree.gss,CC.PTree.gso]
  obtain ⟨n3,gates⟩ := gates_run e le6 memory K0 width6 op6 tag6
  have rhs7 : (gatesEnv le6).get ___a64_alu_rhs = some (.Vlong 14) := by
    simp (disch := decide +kernel) only [gatesEnv,le6,le5,CC.PTree.gss,CC.PTree.gso]
  have tag7 : (gatesEnv le6).get ___a64_alu_src_tag = some (.Vint 2) := by
    simp (disch := decide +kernel) only [gatesEnv,le6,le5,CC.PTree.gss,CC.PTree.gso]
  obtain ⟨n4,write⟩ := Arm64CiliumCallerConfigLdpAddWrite.pointer_write_run (frontier := memory.nextblock) e (gatesEnv le6) memory K0 x
    (fun _ => none) entry sp wordTable tagTable wordCell tagCell oldSP entryBinding freePointer freeWrite rhs7 tag7 observed effect
    spPointer spRead wordRoot wordSlot tagRoot tagSlot wordHeader wordTableOther
  refine ⟨effect,(gatesEnv le6).set _t'1285 (.Vlong x),?_⟩
  have exit1 := Arm64CiliumCallerConfigLdpAddOperands.loopExit body K1 e ((gatesEnv le6).set _t'1285 (.Vlong x)) effect.after
  have exit2 := Arm64CiliumCallerConfigLdpAddOperands.loopExit Arm64CiliumCallerConfigLdpWidth24.body k e
    ((gatesEnv le6).set _t'1285 (.Vlong x)) effect.after
  have all := star_trans enter.sound (star_trans exec.sound (star_trans ops.sound (star_trans (seq_run alu).sound
    (star_trans gates.sound (star_trans write.sound (star_trans exit1.sound exit2.sound))))))
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using all

