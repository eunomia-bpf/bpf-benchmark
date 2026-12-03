import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVHeaderTailValues
import KProgFormal.ClightRefinement.Arm64CiliumCallerHeaderTailSource

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVHeaderTail
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header headerType)
open Arm64CiliumCallerHeaderTailSource (site lhs rhs row chunk offset pointerOffset after)
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerMOVHeaderTailValues (prevalue value)

private noncomputable def composite : CC.Composite := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerHeaderTailSource.layout
    let lookup := info.type.getAppArgs[0]!
    unless lookup.isAppOfArity ``Eq 3 do throwError "original tail header lookup changed"
    let rhs := lookup.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "original tail header composite absent"
    Lean.Elab.Tactic.closeMainGoal `current_header_tail_composite rhs.getAppArgs[1]!

theorem layout :
    ge.genv_cenv.get _kprog_arm64_entry = some composite ∧
    CC.sizeof ge.genv_cenv headerType = 728 ∧
    (∀ i : Fin 16,
      CC.fieldOffset ge.genv_cenv (site i).field composite.co_members = .OK (offset i,.Full) ∧
      CC.accessMode (site i).ty = .By_value (chunk i) ∧
      CC.sizeof ge.genv_cenv (site i).ty = CC.sizeChunk (chunk i)) := by decide +kernel

theorem allocation_range {m : CC.Mem} (header : Header m) :
    CC.Mem.rangePerm (allocation m).2 header.block 608 728 .Cur .Writable = true := by
  have owned := (Arm64CiliumCallerMOVAllocation.storage m).1 _ _ header.binding
  apply CC.Mem.rangePerm_intro
  intro o lower upper
  have lo : (0 : Int) ≤ o := by omega
  have hi : o < CC.sizeof ge.genv_cenv headerType := by
    rw [layout.2.1]
    exact upper
  exact CC.Mem.perm_implies
    (CC.Mem.rangePerm_perm _ _ _ _ _ _ owned.2.2 o lo hi)
    (by decide : CC.permOrder .Freeable .Writable = true)

private theorem target_locations_bound (e : CC.Env) (block : CC.Block)
    (bound : e.get ___a64_entry = some (block,.Tstruct _kprog_arm64_entry CC.noattr))
    (le : CC.TempEnv) (before : CC.Mem) (i : Fin 16) :
    CC.doEvalLvalue ge e le before (lhs i) = some (block,pointerOffset i,.Full) := by
  simp [lhs,headerType,CC.doEvalLvalue,CC.doEvalExpr,CC.lvalOfVar,bound,
    CC.doDerefLoc,CC.accessMode,CC.typeof,CC.lvalOfField,layout.1,(layout.2.2 i).1,pointerOffset]

theorem target_locations {m : CC.Mem} (header : Header m) (le : CC.TempEnv) (before : CC.Mem) :
    ∀ i : Fin 16,CC.doEvalLvalue ge (allocation m).1 le before (lhs i) =
      some (header.block,pointerOffset i,.Full) :=
  fun i => target_locations_bound (allocation m).1 header.block header.binding le before i

private theorem bounds : ∀ i : Fin 16,
    608 ≤ offset i ∧ offset i+CC.sizeChunk (chunk i) ≤ 728 ∧
    offset i % CC.alignChunk (chunk i) = 0 := by decide +kernel
private theorem disjoint : ∀ i j : Fin 16,j ≠ i →
    offset j+CC.sizeChunk (chunk j) ≤ offset i ∨
      offset i+CC.sizeChunk (chunk i) ≤ offset j := by decide +kernel
private theorem old_disjoint : ∀ (i : Fin 16) (j : Fin 76),
    8*(j.val : Int)+8 ≤ offset i := by decide +kernel

structure Store {m : CC.Mem} (header : Header m) (resource : Storage m)
    (supplied : CC.Mem) (i : Fin 16) where
  after : CC.Mem
  stored : CC.Mem.store (chunk i) supplied header.block (offset i) (value resource i) = some after
  read : CC.Mem.load (chunk i) after header.block (offset i) = some (value resource i)
  otherFields : ∀ j : Fin 16,j ≠ i →
    CC.Mem.load (chunk j) after header.block (offset j) =
      CC.Mem.load (chunk j) supplied header.block (offset j)
  oldFields : ∀ j : Fin 76,
    CC.Mem.load .Mint64 after header.block (8*(j.val : Int)) =
      CC.Mem.load .Mint64 supplied header.block (8*(j.val : Int))
  otherBlocks : ∀ b,b ≠ header.block → ∀ c o,
    CC.Mem.load c after b o = CC.Mem.load c supplied b o
  frame : FrameBelow m.nextblock supplied after
  access : after.access = supplied.access
  frontier : after.nextblock = supplied.nextblock

theorem store {m supplied : CC.Mem} (header : Header m) (resource : Storage m) (i : Fin 16)
    (writable : CC.Mem.validAccess supplied (chunk i) header.block (offset i) .Writable = true) :
    Nonempty (Store header resource supplied i) := by
  obtain ⟨after,stored⟩ : ∃ after,CC.Mem.store (chunk i) supplied header.block
      (offset i) (value resource i) = some after := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  have read := CC.Mem.load_store_same stored
  rw [(Arm64CiliumCallerMOVHeaderTailValues.casts resource supplied i).2] at read
  exact ⟨⟨after,stored,read,
    (fun j different => CC.Mem.load_store_other stored (chunk j) header.block (offset j)
      (.inr (disjoint i j different))),
    (fun j => CC.Mem.load_store_other stored .Mint64 header.block (8*(j.val : Int))
      (.inr (.inl (old_disjoint i j)))),
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store header.fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩⟩

theorem visit {m before : CC.Mem} (header : Header m) (resource : Storage m) (i : Fin 16)
    (writable : CC.Mem.validAccess before (chunk i) header.block (offset i) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) :
    ∃ writes : Store header resource before i,
      InternalRun ge 3 (.State procedure (.Ssequence (row i) rest) k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le writes.after) := by
  obtain ⟨writes⟩ := store header resource i writable
  have assigned : CC.doAssignLoc ge.genv_cenv (site i).ty before
      header.block (pointerOffset i) .Full (value resource i) = some writes.after := by
    simpa only [CC.doAssignLoc,(layout.2.2 i).2.1,
      CC.Mem.storev,Arm64CiliumCallerHeaderTailSource.offsets] using writes.stored
  have step : CC.Step2 ge (.State procedure (row i) (.Kseq rest k) (allocation m).1 le before) CC.E0
      (.State procedure .Sskip (.Kseq rest k) (allocation m).1 le writes.after) := by
    apply CC.Step.assign
    · exact CC.doEvalLvalue_sound _ _ _ _ _ _ _ _
        (target_locations header le before i)
    · exact CC.doEvalExpr_sound _ _ _ _ _ _
        (Arm64CiliumCallerMOVHeaderTailValues.source_values resource le before i)
    · exact (Arm64CiliumCallerMOVHeaderTailValues.casts resource before i).1
    · exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ assigned
  have internal : InternalState (.State procedure (row i) (.Kseq rest k) (allocation m).1 le before) := by
    unfold row;trivial
  refine ⟨writes,?_⟩
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step internal step (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))

/-- This view embeds current values, including CURRENT payload-global blocks. -/
def Initialized {m : CC.Mem} (header : Header m) (resource : Storage m) (heap : CC.Mem) (count : Nat) : Prop :=
  ∀ i : Fin 16,i.val < count → CC.Mem.load (chunk i) heap header.block (offset i) = some (value resource i)

/-- Actual mixed stores transport remaining rights and preserve all76preceding fields. -/
theorem run_rows {m before : CC.Mem} (header : Header m) (resource : Storage m) (rows : List (Fin 16))
    (rights : ∀ i : Fin 16,CC.Mem.validAccess before (chunk i) header.block (offset i) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) :
    ∃ finalMem,InternalRun ge (3*rows.length)
        (.State procedure (rows.foldr (fun i next => .Ssequence (row i) next) rest) k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le finalMem) ∧
      (∀ i ∈ rows,CC.Mem.load (chunk i) finalMem header.block (offset i) = some (value resource i)) ∧
      (∀ i ∉ rows,CC.Mem.load (chunk i) finalMem header.block (offset i) = CC.Mem.load (chunk i) before header.block (offset i)) ∧
      (∀ j : Fin 76,CC.Mem.load .Mint64 finalMem header.block (8*(j.val : Int)) =
        CC.Mem.load .Mint64 before header.block (8*(j.val : Int))) ∧
      (∀ b,b ≠ header.block → ∀ c o,CC.Mem.load c finalMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧ finalMem.nextblock = before.nextblock := by
  induction rows generalizing before with
  | nil =>
    refine ⟨before,.refl _,?_,?_,?_,?_,FrameBelow.refl _ _,rfl,rfl⟩
    · intro i member;cases member
    · intro i _;rfl
    · intro j;rfl
    · intro b _ c o;rfl
  | cons head tail ih =>
    obtain ⟨writes,headRun⟩ := visit header resource head (rights head) le k
      (tail.foldr (fun i next => .Ssequence (row i) next) rest)
    obtain ⟨finalMem,tailRun,tailReads,tailOther,tailOld,tailBlocks,tailFrame,tailAccess,tailNext⟩ :=
      ih (fun i => (CC.Mem.validAccess_store_eq writes.stored (chunk i) header.block (offset i) .Writable).trans (rights i))
    refine ⟨finalMem,?_,?_,?_,?_,?_,writes.frame.trans tailFrame,tailAccess.trans writes.access,tailNext.trans writes.frontier⟩
    · simpa only [List.foldr_cons,List.length_cons,Nat.mul_add,Nat.mul_one,Nat.add_comm] using headRun.trans tailRun
    · intro i member
      by_cases later : i ∈ tail
      · exact tailReads i later
      · have same : i = head := (List.mem_cons.mp member).resolve_right later
        subst i
        exact (tailOther head later).trans writes.read
    · intro i absent
      have notHead : i ≠ head := by intro same;apply absent;simp [same]
      have notTail : i ∉ tail := fun member => absent (List.mem_cons_of_mem _ member)
      exact (tailOther i notTail).trans (writes.otherFields i notHead)
    · intro j
      exact (tailOld j).trans (writes.oldFields j)
    · intro b different c o
      exact (tailBlocks b different c o).trans (writes.otherBlocks b different c o)

theorem execute {m before : CC.Mem} (header : Header m) (resource : Storage m)
    (rights : ∀ i : Fin 16,CC.Mem.validAccess before (chunk i) header.block (offset i) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ finalMem,InternalRun ge 48
        (.State procedure Arm64CiliumCallerHeaderVectorNullSource.after k (allocation m).1 le before)
        (.State procedure after k (allocation m).1 le finalMem) ∧
      Initialized header resource finalMem 16 ∧
      (∀ j : Fin 76,CC.Mem.load .Mint64 finalMem header.block (8*(j.val : Int)) =
        CC.Mem.load .Mint64 before header.block (8*(j.val : Int))) ∧
      (∀ b,b ≠ header.block → ∀ c o,CC.Mem.load c finalMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧ finalMem.nextblock = before.nextblock := by
  obtain ⟨finalMem,run,reads,_,old,blocks,frame,access,frontier⟩ :=
    run_rows header resource (List.finRange 16) rights le k after
  refine ⟨finalMem,?_,(fun i _ => reads i (List.mem_finRange i)),old,blocks,frame,access,frontier⟩
  have mapped : List.ofFn row = (List.finRange 16).map row := by
    simp only [List.finRange,List.map_ofFn,Function.comp_def]
  rw [Arm64CiliumCallerHeaderTailSource.source]
  simpa only [List.length_finRange,mapped,List.foldr_map] using run

/-- Continue the SAME64real NULL stores with16current-value tail assignments. -/
theorem from_null {m before : CC.Mem} (header : Header m) (resource : Storage m)
    (nullRights : ∀ i : Fin 64,CC.Mem.validAccess before .Mint64 header.block
      (Arm64CiliumCallerHeaderVectorNullSource.offset i) .Writable = true)
    (rights : ∀ i : Fin 16,CC.Mem.validAccess before (chunk i) header.block (offset i) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ finalMem,InternalRun ge 240
        (.State procedure Arm64CiliumCallerHeaderSource.after k (allocation m).1 le before)
        (.State procedure after k (allocation m).1 le finalMem) ∧
      Initialized header resource finalMem 16 ∧
      Arm64CiliumCallerHeaderVectorNullSequence.Initialized header finalMem 64 ∧
      (∀ j : Fin 12,CC.Mem.load .Mint64 finalMem header.block (8*(j.val : Int)) =
        CC.Mem.load .Mint64 before header.block (8*(j.val : Int))) ∧
      (∀ b,b ≠ header.block → ∀ c o,CC.Mem.load c finalMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧ finalMem.nextblock = before.nextblock := by
  obtain ⟨middle,nullRun,nullReads,nullFixed,nullBlocks,nullFrame,nullAccess,nullNext⟩ :=
    Arm64CiliumCallerMOVHeaderVectorNull.execute header nullRights le k
  have currentRights : ∀ i : Fin 16,CC.Mem.validAccess middle (chunk i) header.block (offset i) .Writable = true := by
    intro i
    unfold CC.Mem.validAccess
    have range : CC.Mem.rangePerm middle header.block (offset i) (offset i+CC.sizeChunk (chunk i)) .Cur .Writable =
        CC.Mem.rangePerm before header.block (offset i) (offset i+CC.sizeChunk (chunk i)) .Cur .Writable :=
      CC.Mem.rangePerm_congr (fun position => by simp only [CC.Mem.perm,nullAccess])
    rw [range]
    exact rights i
  obtain ⟨finalMem,run,initialized,old,blocks,frame,access,frontier⟩ := execute header resource currentRights le k
  refine ⟨finalMem,nullRun.trans run,initialized,?_,?_,
    (fun b different c o => (blocks b different c o).trans (nullBlocks b different c o)),
    nullFrame.trans frame,access.trans nullAccess,frontier.trans nullNext⟩
  · intro i below
    let slot : Fin 76 := ⟨i.val+12,by have := i.isLt;omega⟩
    have equalOffset : 8*(slot.val : Int) = Arm64CiliumCallerHeaderVectorNullSource.offset i := by
      dsimp [slot,Arm64CiliumCallerHeaderVectorNullSource.offset]
      omega
    have kept := old slot
    rw [equalOffset] at kept
    exact kept.trans (nullReads i below)
  · intro j
    let slot : Fin 76 := ⟨j.val,by have := j.isLt;omega⟩
    exact (old slot).trans (nullFixed j)

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVHeaderTail
