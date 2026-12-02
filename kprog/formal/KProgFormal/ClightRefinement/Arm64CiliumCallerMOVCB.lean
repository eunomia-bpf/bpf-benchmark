import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContextPrefix
import KProgFormal.ClightRefinement.Arm64CiliumCallerCB

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVCB
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerContext (ABI abiType)
open Arm64CiliumCallerCB (row after arrayExpr offset row_source source)

private theorem indices : ∀ i : Fin 5,
    CC.Integers.Ptrofs.unsigned (CC.Integers.Ptrofs.repr (offset i)) = offset i ∧
    CC.Integers.Ptrofs.add (16#64) (CC.Integers.Ptrofs.mul (CC.Integers.Ptrofs.repr 4)
      (CC.Cop.ptrofsOfInt .Signed (CC.Integers.Int.repr i.val))) =
      CC.Integers.Ptrofs.repr (offset i) := by decide +kernel

private theorem array_value_at (e : CC.Env) (le : CC.TempEnv) (before : CC.Mem)
  (block : CC.Block) (binding : e.get ___a64_sim_abi = some (block,abiType)) : CC.doEvalExpr ge e le before arrayExpr = some (.Vptr block (16#64)) := by
  simp only [arrayExpr,CC.doEvalExpr,CC.lvalOfVar,binding,
    CC.doDerefLoc,abiType,CC.accessMode,CC.typeof,CC.lvalOfField,
    Arm64CiliumCallerMOVContextCall.layout.1,Arm64CiliumCallerMOVContextCall.layout.2.2.2]
  rfl

theorem store_row {m before : CC.Mem} (abi : ABI m) (i : Fin 5)
    (writable : CC.Mem.validAccess before .Mint32 abi.block (offset i) .Writable = true) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ after,
      InternalRun ge 1 (.State procedure (row i) k (allocation m).1 le before)
        (.State procedure .Sskip k (allocation m).1 le after) ∧
      CC.Mem.store .Mint32 before abi.block (offset i) (.Vint (0#32)) = some after ∧
      CC.Mem.load .Mint32 after abi.block (offset i) = some (.Vint (0#32)) ∧
      (∀ b,b ≠ abi.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c before b o) ∧
      (∀ c o,o+CC.sizeChunk c ≤ 16 →
        CC.Mem.load c after abi.block o = CC.Mem.load c before abi.block o) ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧
      after.nextblock = before.nextblock := by
  have valid := writable
  obtain ⟨after,stored⟩ : ∃ after,CC.Mem.store .Mint32 before abi.block (offset i)
      (.Vint (0#32)) = some after := by
    simp only [CC.Mem.store,valid,ite_true]
    exact ⟨_,rfl⟩
  have array := array_value_at (allocation m).1 le before abi.block abi.binding
  have add : CC.Cop.semBinaryOperation ge.genv_cenv .Oadd (.Vptr abi.block (16#64))
      (CC.tarray CC.tuint 5) (.Vint (CC.Integers.Int.repr i.val)) CC.tint before =
      some (.Vptr abi.block (CC.Integers.Ptrofs.repr (offset i))) := by
    change some (CC.Val.Vptr abi.block (CC.Integers.Ptrofs.add (16#64)
      (CC.Integers.Ptrofs.mul (CC.Integers.Ptrofs.repr 4)
        (CC.Cop.ptrofsOfInt .Signed (CC.Integers.Int.repr i.val))))) = _
    rw [(indices i).2]
  have address : CC.EvalExpr ge (allocation m).1 le before
      (.Ebinop .Oadd arrayExpr (.Econst_int (CC.Integers.Int.repr i.val) CC.tint) (CC.tptr CC.tuint))
      (.Vptr abi.block (CC.Integers.Ptrofs.repr (offset i))) :=
    .Ebinop .Oadd _ _ _ _ _ _ (CC.doEvalExpr_sound _ _ _ _ _ _ array) (.Econst_int _ _) add
  have assigned : CC.doAssignLoc ge.genv_cenv CC.tuint before abi.block
      (CC.Integers.Ptrofs.repr (offset i)) .Full (.Vint (0#32)) = some after := by
    change CC.Mem.store .Mint32 before abi.block
      (CC.Integers.Ptrofs.unsigned (CC.Integers.Ptrofs.repr (offset i))) (.Vint (0#32)) = some after
    rw [(indices i).1]
    exact stored
  have step : CC.Step2 ge (.State procedure (row i) k (allocation m).1 le before) CC.E0
      (.State procedure .Sskip k (allocation m).1 le after) := by
    rw [row_source]
    apply CC.Step.assign
    · exact .Ederef _ _ _ _ address
    · exact .Econst_int _ _
    · rfl
    · exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ assigned
  have internal : InternalState (.State procedure (row i) k (allocation m).1 le before) := by
    rw [row_source];trivial
  refine ⟨after,.step internal step (.refl _),stored,CC.Mem.load_store_same stored,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),?_,
    FrameBelow.store abi.fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩
  intro c o lower
  apply CC.Mem.load_store_other stored c abi.block o
  have beforeCell : 16 ≤ offset i := by unfold offset;omega
  have apart : o+CC.sizeChunk c ≤ offset i := Int.le_trans lower beforeCell
  exact .inr (.inl apart)

theorem run_rows {m before : CC.Mem} (abi : ABI m) (rows : List (Fin 5))
    (rights : ∀ i : Fin 5,CC.Mem.validAccess before .Mint32 abi.block (offset i) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) :
    ∃ finalMem,
      InternalRun ge (3*rows.length)
        (.State procedure (rows.foldr (fun i next => .Ssequence (row i) next) rest)
          k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le finalMem) ∧
      (∀ i ∈ rows,CC.Mem.load .Mint32 finalMem abi.block (offset i) = some (.Vint (0#32))) ∧
      (∀ i ∉ rows,CC.Mem.load .Mint32 finalMem abi.block (offset i) =
        CC.Mem.load .Mint32 before abi.block (offset i)) ∧
      (∀ b,b ≠ abi.block → ∀ c o,CC.Mem.load c finalMem b o = CC.Mem.load c before b o) ∧
      (∀ c o,o+CC.sizeChunk c ≤ 16 →
        CC.Mem.load c finalMem abi.block o = CC.Mem.load c before abi.block o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧
      finalMem.nextblock = before.nextblock := by
  induction rows generalizing before with
  | nil =>
    refine ⟨before,.refl _,?_,?_,?_,?_,FrameBelow.refl _ _,rfl,rfl⟩
    · intro i member;cases member
    · intro i absent;rfl
    · intro b different c o;rfl
    · intro c o lower;rfl
  | cons head tail ih =>
    let next := tail.foldr (fun i next => .Ssequence (row i) next) rest
    obtain ⟨middle,headRun,stored,headRead,headBlocks,headLow,headFrame,headAccess,headNext⟩ :=
      store_row abi head (rights head) le (.Kseq next k)
    have first : InternalRun ge 3
        (.State procedure (.Ssequence (row head) next) k (allocation m).1 le before)
        (.State procedure next k (allocation m).1 le middle) :=
      .step trivial (CC.doStep_sound _ _ _ _ rfl)
        (headRun.trans (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))
    obtain ⟨finalMem,tailRun,tailRead,tailOther,tailBlocks,tailLow,tailFrame,tailAccess,tailNext⟩ :=
      ih (fun i => (CC.Mem.validAccess_store_eq stored .Mint32 abi.block (offset i) .Writable).trans (rights i))
    have headOther (i : Fin 5) (different : i ≠ head) :
        CC.Mem.load .Mint32 middle abi.block (offset i) =
          CC.Mem.load .Mint32 before abi.block (offset i) := by
      have ne : i.val ≠ head.val := fun same => different (Fin.ext same)
      have separate : offset i+4 ≤ offset head ∨ offset head+4 ≤ offset i := by
        unfold offset;omega
      exact CC.Mem.load_store_other stored .Mint32 abi.block (offset i) (.inr separate)
    refine ⟨finalMem,?_,?_,?_,?_,?_,headFrame.trans tailFrame,
      tailAccess.trans headAccess,tailNext.trans headNext⟩
    · simpa only [List.foldr_cons,List.length_cons,Nat.mul_add,Nat.mul_one,Nat.add_comm,next]
        using first.trans tailRun
    · intro i member
      by_cases later : i ∈ tail
      · exact tailRead i later
      · have same : i = head := (List.mem_cons.mp member).resolve_right later
        subst i
        exact (tailOther head later).trans headRead
    · intro i absent
      have ne : i ≠ head := by intro same;apply absent;simp only [same,List.mem_cons_self]
      have notTail : i ∉ tail := fun member => absent (List.mem_cons_of_mem _ member)
      exact (tailOther i notTail).trans (headOther i ne)
    · intro b different c o
      exact (tailBlocks b different c o).trans (headBlocks b different c o)
    · intro c o lower
      exact (tailLow c o lower).trans (headLow c o lower)

/-- The five original stores execute under the current three-unit world
using only actual local rights; the two ABI pointer fields remain exact. -/
theorem execute {m before : CC.Mem} (abi : ABI m)
    (rights : ∀ i : Fin 5,CC.Mem.validAccess before .Mint32 abi.block (offset i) .Writable = true) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ finalMem,
      InternalRun ge 15
        (.State procedure (Arm64CiliumCallerContext.next true) k (allocation m).1 le before)
        (.State procedure after k (allocation m).1 le finalMem) ∧
      (∀ i,CC.Mem.load .Mint32 finalMem abi.block (offset i) = some (.Vint (0#32))) ∧
      (∀ b,b ≠ abi.block → ∀ c o,CC.Mem.load c finalMem b o = CC.Mem.load c before b o) ∧
      (∀ c o,o+CC.sizeChunk c ≤ 16 →
        CC.Mem.load c finalMem abi.block o = CC.Mem.load c before abi.block o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧
      finalMem.nextblock = before.nextblock := by
  obtain ⟨finalMem,run,reads,_,blocks,low,frame,access,next⟩ :=
    run_rows abi (List.finRange 5) rights le k after
  refine ⟨finalMem,?_,(fun i => reads i (by simp)),blocks,low,frame,access,next⟩
  rw [source,List.foldr_map]
  simpa only [List.length_finRange] using run

/-- Continue the SAME two real callbacks with the original CB stores.
ABI0 keeps its actual suppliedSecond value, while ABI8 keeps the actual
second returned pointer. No provider frame or whole-heap equality is assumed. -/
theorem from_callbacks {m supplied : CC.Mem} {abi : ABI m} {ctx : CC.Block} {ctxOfs : CC.Integers.Ptrofs}
    {result : CC.Block} {ofs : CC.Integers.Ptrofs} {trace : CC.Trace} {k : CC.Cont}
    (first : Arm64CiliumCallerMOVContextPrefix.First m abi ctx ctxOfs result ofs trace supplied k)
    {resultSecond : CC.Block} {ofsSecond : CC.Integers.Ptrofs} {traceSecond : CC.Trace} {suppliedSecond : CC.Mem}
    (outcome : Arm64CiliumCallerMOVContextPrefix.Final first resultSecond ofsSecond traceSecond suppliedSecond)
    (rights : ∀ i : Fin 5,CC.Mem.validAccess outcome.after .Mint32 abi.block (offset i) .Writable = true) :
    ∃ finalMem,
      CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m) (CC.Eapp trace traceSecond)
        (.State procedure after k (allocation m).1
          (Arm64CiliumCallerMOVContextPrefix.secondTemps ctx ctxOfs result ofs resultSecond ofsSecond) finalMem) ∧
      (∀ i,CC.Mem.load .Mint32 finalMem abi.block (offset i) = some (.Vint (0#32))) ∧
      CC.Mem.load .Mint64 finalMem abi.block 0 = CC.Mem.load .Mint64 suppliedSecond abi.block 0 ∧
      CC.Mem.load .Mint64 finalMem abi.block 8 = some (.Vptr resultSecond ofsSecond) ∧
      FrameBelow m.nextblock suppliedSecond finalMem ∧ finalMem.access = suppliedSecond.access ∧
      finalMem.nextblock = suppliedSecond.nextblock := by
  obtain ⟨finalMem,run,reads,blocks,low,frame,access,frontier⟩ := execute abi rights
    (Arm64CiliumCallerMOVContextPrefix.secondTemps ctx ctxOfs result ofs resultSecond ofsSecond) k
  have full := star_trans outcome.run run.sound
  refine ⟨finalMem,?_,reads,(low .Mint64 0 (by decide)).trans outcome.readFirst,
    (low .Mint64 8 (by decide)).trans outcome.readSecond,outcome.frame.trans frame,
    access.trans outcome.access,frontier.trans outcome.frontier⟩
  simpa only [CC.Eapp,CC.E0,List.append_nil] using full

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVCB
