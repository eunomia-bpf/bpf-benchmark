import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVVectorSequence
import KProgFormal.ClightRefinement.Arm64CiliumCallerStackTags

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVStackTags
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerStackTags (StackTagLocal stackTagType stackTagAssignment stackTagOffset stack_tag_offsets afterStackTags)

/-- Derive the actual8B stack-tag resource from the current795-local allocator. -/
theorem resources (m : CC.Mem) : Nonempty (StackTagLocal m) := by
  have names : CC.listNorepet (CC.varNames procedure.fn_vars) := by
    cases Arm64CiliumCallerMOVAllocation.entry_valid m .Vundef with
    | intro hn _ _ _ _ => exact hn
  have declared : (Arm64CiliumCallerUnit.___a64_stack_tag,stackTagType) ∈ procedure.fn_vars := by decide +kernel
  obtain ⟨block,binding⟩ := allocated_local_binding (Arm64CiliumCallerMOVAllocation.allocated m) names declared
  have owned := (Arm64CiliumCallerMOVAllocation.storage m).1 _ _ binding
  have size : CC.sizeof ge.genv_cenv stackTagType = 8 := rfl
  have range : CC.Mem.rangePerm (allocation m).2 block 0 8 .Cur .Freeable = true := by
    simpa only [size] using owned.2.2
  exact ⟨⟨block,binding,owned.1,CC.Mem.rangePerm_implies range
    (by decide : CC.permOrder .Freeable .Writable = true)⟩⟩

/-- Only the actual selected-byte right derives this original zero assignment. -/
theorem store_row {m before : CC.Mem} (tags : StackTagLocal m) (i : Fin 8)
    (writable : CC.Mem.validAccess before .Mint8unsigned tags.block (i.val : Int) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) :
    ∃ after, InternalRun ge 3
        (.State procedure (.Ssequence (stackTagAssignment i) rest) k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le after) ∧
      CC.Mem.store .Mint8unsigned before tags.block (i.val : Int) (.Vint (0#32)) = some after ∧
      CC.Mem.load .Mint8unsigned after tags.block (i.val : Int) = some (.Vint (0#32)) ∧
      (∀ j : Fin 8,j ≠ i → CC.Mem.load .Mint8unsigned after tags.block (j.val : Int) =
        CC.Mem.load .Mint8unsigned before tags.block (j.val : Int)) ∧
      (∀ b,b ≠ tags.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧ after.nextblock = before.nextblock := by
  obtain ⟨after,stored⟩ : ∃ after,CC.Mem.store .Mint8unsigned before tags.block (i.val : Int)
      (.Vint (0#32)) = some after := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  have storev : CC.Mem.storev .Mint8unsigned before (.Vptr tags.block (stackTagOffset i))
      (.Vint (0#32)) = some after := by
    simpa only [CC.Mem.storev,stack_tag_offsets] using stored
  have exec : steps ge 3
      (.State procedure (.Ssequence (stackTagAssignment i) rest) k (allocation m).1 le before) =
      some (CC.E0,.State procedure rest k (allocation m).1 le after) ∧
      InternalPath ge 3
        (.State procedure (.Ssequence (stackTagAssignment i) rest) k (allocation m).1 le before) := by
    simp +decide [steps,InternalPath,InternalState,stackTagAssignment,stackTagType,
      CC.doStep,CC.doEvalLvalue,CC.doEvalExpr,CC.lvalOfVar,CC.doDerefLoc,
      CC.doAssignLoc,CC.accessMode,CC.typeof,CC.Cop.semBinaryOperation,
      CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semAddPtrInt,CC.Cop.ptrofsOfInt,
      CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,CC.typeconv,
      CC.removeAttributes,CC.tattr,CC.sizeof,CC.tarray,CC.tptr,CC.tint,CC.tuchar,
      CC.Integers.Int.repr,CC.Integers.MI.repr,CC.Integers.Int.zero_ext,
      CC.Integers.MI.zero_ext,stackTagOffset,tags.binding,CC.E0,CC.Eapp] at storev ⊢
    simp [storev,CC.doStep,CC.E0,CC.Eapp,InternalState,InternalPath,steps]
  refine ⟨after,internalRun_of_steps exec.2 exec.1,stored,?_,?_,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store tags.fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩
  · simpa [CC.Val.loadResult,CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext] using
      CC.Mem.load_store_same stored
  · intro j different
    have ne : j.val ≠ i.val := fun h => different (Fin.ext h)
    have separate : (j.val : Int)+1 ≤ (i.val : Int) ∨ (i.val : Int)+1 ≤ (j.val : Int) := by omega
    exact CC.Mem.load_store_other stored .Mint8unsigned tags.block (j.val : Int) (.inr separate)

/-- Real stores transport the remaining local rights; no initial access equality is needed. -/
theorem run_rows {m before : CC.Mem} (tags : StackTagLocal m) (rows : List (Fin 8))
    (rights : ∀ i : Fin 8,CC.Mem.validAccess before .Mint8unsigned tags.block (i.val : Int) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) :
    ∃ after,InternalRun ge (3*rows.length)
        (.State procedure (rows.foldr (fun i next => .Ssequence (stackTagAssignment i) next) rest)
          k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le after) ∧
      (∀ i ∈ rows,CC.Mem.load .Mint8unsigned after tags.block (i.val : Int) = some (.Vint (0#32))) ∧
      (∀ i ∉ rows,CC.Mem.load .Mint8unsigned after tags.block (i.val : Int) =
        CC.Mem.load .Mint8unsigned before tags.block (i.val : Int)) ∧
      (∀ b,b ≠ tags.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧ after.nextblock = before.nextblock := by
  induction rows generalizing before with
  | nil =>
    refine ⟨before,.refl _,?_,?_,?_,FrameBelow.refl _ _,rfl,rfl⟩
    · intro i member;cases member
    · intro i _;rfl
    · intro b _ c o;rfl
  | cons head tail ih =>
    obtain ⟨middle,headRun,stored,headRead,headOther,headBlocks,headFrame,headAccess,headNext⟩ :=
      store_row tags head (rights head) le k
        (tail.foldr (fun i next => .Ssequence (stackTagAssignment i) next) rest)
    obtain ⟨after,tailRun,tailRead,tailOther,tailBlocks,tailFrame,tailAccess,tailNext⟩ :=
      ih (fun i => (CC.Mem.validAccess_store_eq stored .Mint8unsigned tags.block (i.val : Int) .Writable).trans (rights i))
    refine ⟨after,?_,?_,?_,?_,headFrame.trans tailFrame,tailAccess.trans headAccess,tailNext.trans headNext⟩
    · simpa only [List.foldr_cons,List.length_cons,Nat.mul_add,Nat.mul_one,Nat.add_comm] using headRun.trans tailRun
    · intro i member
      by_cases later : i ∈ tail
      · exact tailRead i later
      · have same : i = head := (List.mem_cons.mp member).resolve_right later
        subst i
        exact (tailOther head later).trans headRead
    · intro i absent
      have notHead : i ≠ head := by intro same;apply absent;simp [same]
      have notTail : i ∉ tail := fun member => absent (List.mem_cons_of_mem _ member)
      exact (tailOther i notTail).trans (headOther i notHead)
    · intro b different c o
      exact (tailBlocks b different c o).trans (headBlocks b different c o)

/-- Execute the original8zero stores and reach the untouched SP/is_xdp declarations. -/
theorem execute {m before : CC.Mem} (tags : StackTagLocal m)
    (rights : ∀ i : Fin 8,CC.Mem.validAccess before .Mint8unsigned tags.block (i.val : Int) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ after,InternalRun ge 24
        (.State procedure Arm64CiliumCallerVectorSource.after k (allocation m).1 le before)
        (.State procedure afterStackTags k (allocation m).1 le after) ∧
      (∀ i : Fin 8,CC.Mem.load .Mint8unsigned after tags.block (i.val : Int) = some (.Vint (0#32))) ∧
      (∀ b,b ≠ tags.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧ after.nextblock = before.nextblock := by
  obtain ⟨after,run,reads,_,blocks,frame,access,frontier⟩ := run_rows tags (List.finRange 8) rights le k afterStackTags
  refine ⟨after,?_,(fun i => reads i (List.mem_finRange i)),blocks,frame,access,frontier⟩
  have mapped : List.ofFn stackTagAssignment = (List.finRange 8).map stackTagAssignment := by
    simp only [List.finRange,List.map_ofFn,Function.comp_def]
  rw [Arm64CiliumCallerStackTags.stack_tags_source]
  simpa only [List.length_finRange,mapped,List.foldr_map] using run

/-- Continue the SAME actual64vector output and retain its vector reads only when observed. -/
theorem from_vectors {m before beforeTags : CC.Mem} {storage : Arm64CiliumCallerVectorSource.Storage m}
    {inputs : Fin 64 → BitVec 64} {trace : CC.Trace}
    (vectors : Arm64CiliumCallerMOVVectorSequence.Chain m storage inputs 0 64 before trace beforeTags)
    (tags : StackTagLocal m)
    (rights : ∀ i : Fin 8,CC.Mem.validAccess beforeTags .Mint8unsigned tags.block (i.val : Int) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ after,CC.Star (CC.Step2 ge) (.State procedure Arm64CiliumCallerFlags.vectorStart k (allocation m).1 le before) trace
        (.State procedure afterStackTags k (allocation m).1
          (Arm64CiliumCallerVectorSequence.finalTemps inputs 0 64 le) after) ∧
      (∀ i : Fin 8,CC.Mem.load .Mint8unsigned after tags.block (i.val : Int) = some (.Vint (0#32))) ∧
      (vectors.Observed → Arm64CiliumCallerVectorSequence.Initialized storage after inputs 64) ∧
      (∀ b,b ≠ tags.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c beforeTags b o) ∧
      FrameBelow m.nextblock beforeTags after ∧ after.access = beforeTags.access ∧ after.nextblock = beforeTags.nextblock := by
  obtain ⟨after,run,reads,blocks,frame,access,frontier⟩ := execute tags rights
    (Arm64CiliumCallerVectorSequence.finalTemps inputs 0 64 le) k
  have names : Arm64Entry.___a64_vectors ≠ Arm64CiliumCallerUnit.___a64_stack_tag := by decide +kernel
  have separate := (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _ storage.binding tags.binding names
  refine ⟨after,?_,reads,?_,blocks,frame,access,frontier⟩
  · simpa only [CC.E0,CC.Eapp,List.append_nil] using
      star_trans (Arm64CiliumCallerMOVVectorSequence.whole vectors le k) run.sound
  · intro observed
    have empty : Arm64CiliumCallerVectorSequence.Initialized storage before inputs 0 := by intro i below;omega
    have initialized := Arm64CiliumCallerMOVVectorSequence.chain_initialized vectors empty observed
    intro i below
    exact (blocks storage.block separate .Mint64 _).trans (initialized i below)

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVStackTags
