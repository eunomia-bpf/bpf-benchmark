import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVHeader
import KProgFormal.ClightRefinement.Arm64CiliumCallerHeaderVectorNullSequence

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVHeaderVectorNull
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources headerType)
open Arm64CiliumCallerHeaderVectorNullSource (field baseOffset lane offset arrayExpr lhs rhs row after pointerType arrayType pointerOffset)
open Arm64CiliumCallerHeaderVectorNullMemory (Store)
open Arm64CiliumCallerHeaderVectorNullSequence (Initialized)

private noncomputable def composite : CC.Composite := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerHeaderVectorNullSource.layout
    let lookup := info.type.getAppArgs[0]!
    unless lookup.isAppOfArity ``Eq 3 do throwError "original vector-null header lookup changed"
    let rhs := lookup.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "original vector-null header composite absent"
    Lean.Elab.Tactic.closeMainGoal `current_header_vector_null_composite rhs.getAppArgs[1]!

/-- Current two vector-pointer arrays start at96/352 and fit in the actual header. -/
theorem layout :
    ge.genv_cenv.get _kprog_arm64_entry = some composite ∧
    (∀ i : Fin 64,CC.fieldOffset ge.genv_cenv (field i) composite.co_members =
      .OK (baseOffset i,.Full)) ∧
    608 ≤ CC.sizeof ge.genv_cenv headerType := by decide +kernel

theorem allocation_range {m : CC.Mem} (header : Header m) :
    CC.Mem.rangePerm (allocation m).2 header.block 96 608 .Cur .Writable = true := by
  have owned := (Arm64CiliumCallerMOVAllocation.storage m).1 _ _ header.binding
  apply CC.Mem.rangePerm_intro
  intro o lower upper
  have lo : (0 : Int) ≤ o := by omega
  have hi : o < CC.sizeof ge.genv_cenv headerType := by
    have bound : (608 : Int) ≤ CC.sizeof ge.genv_cenv headerType := layout.2.2
    omega
  exact CC.Mem.perm_implies
    (CC.Mem.rangePerm_perm _ _ _ _ _ _ owned.2.2 o lo hi)
    (by decide : CC.permOrder .Freeable .Writable = true)

private theorem array_values_at (e : CC.Env) (block : CC.Block)
    (binding : e.get ___a64_entry = some (block,headerType)) (le : CC.TempEnv) (before : CC.Mem) :
    ∀ i : Fin 64,CC.doEvalExpr ge e le before (arrayExpr i) =
      some (.Vptr block
        (CC.Integers.Ptrofs.add CC.Integers.Ptrofs.zero (CC.Integers.Ptrofs.repr (baseOffset i)))) := by
  intro i
  have bound : e.get ___a64_entry =
      some (block,.Tstruct _kprog_arm64_entry CC.noattr) := binding
  simp [arrayExpr,headerType,arrayType,pointerType,CC.tarray,CC.doEvalExpr,CC.lvalOfVar,bound,
    CC.doDerefLoc,CC.accessMode,CC.typeof,CC.lvalOfField,layout.1,layout.2.1 i]

theorem array_values {m : CC.Mem} (header : Header m) (le : CC.TempEnv) (before : CC.Mem) :
    ∀ i : Fin 64,CC.doEvalExpr ge (allocation m).1 le before (arrayExpr i) =
      some (.Vptr header.block
        (CC.Integers.Ptrofs.add CC.Integers.Ptrofs.zero (CC.Integers.Ptrofs.repr (baseOffset i)))) := by
  exact array_values_at (allocation m).1 header.block header.binding le before

private theorem add_array_address (g : CC.CGenv) (env : CC.Env) (le : CC.TempEnv) (before : CC.Mem)
    (a : CC.Expr) (n : BitVec 32) (b : CC.Block) (ofs : CC.Integers.Ptrofs)
    (found : CC.doEvalExpr g env le before a = some (.Vptr b ofs))
    (typed : CC.typeof a = arrayType) :
    CC.doEvalExpr g env le before
      (.Ebinop .Oadd a (.Econst_int n CC.tint) (CC.tptr pointerType)) =
      some (.Vptr b (CC.Integers.Ptrofs.add ofs
        (CC.Integers.Ptrofs.mul (CC.Integers.Ptrofs.repr 8) (CC.Cop.ptrofsOfInt .Signed n)))) := by
  simp only [CC.doEvalExpr,found]
  rw [typed]
  rfl

private theorem target_locations_at (e : CC.Env) (block : CC.Block)
    (binding : e.get ___a64_entry = some (block,headerType)) (le : CC.TempEnv) (before : CC.Mem) :
    ∀ i : Fin 64,CC.doEvalLvalue ge e le before (lhs i) =
      some (block,pointerOffset i,.Full) := by
  intro i
  have binary : CC.doEvalExpr ge e le before
      (.Ebinop .Oadd (arrayExpr i) (.Econst_int (CC.Integers.Int.repr (lane i)) CC.tint)
        (CC.tptr pointerType)) = some (.Vptr block (pointerOffset i)) :=
    add_array_address ge e le before (arrayExpr i)
      (CC.Integers.Int.repr (lane i)) block _
      (array_values_at e block binding le before i) rfl
  simp only [lhs,CC.doEvalLvalue,binary]

theorem target_locations {m : CC.Mem} (header : Header m) (le : CC.TempEnv) (before : CC.Mem) :
    ∀ i : Fin 64,CC.doEvalLvalue ge (allocation m).1 le before (lhs i) =
      some (header.block,pointerOffset i,.Full) := by
  exact target_locations_at (allocation m).1 header.block header.binding le before

theorem rhs_value (before : CC.Mem) (env : CC.Env) (le : CC.TempEnv) :
    CC.doEvalExpr ge env le before rhs = some (.Vlong (0#64)) := rfl

theorem store {m supplied : CC.Mem} (header : Header m) (i : Fin 64)
    (writable : CC.Mem.validAccess supplied .Mint64 header.block (offset i) .Writable = true) :
    Nonempty (Store header supplied i) := by
  obtain ⟨after,stored⟩ : ∃ after,CC.Mem.store .Mint64 supplied header.block
      (offset i) (.Vlong (0#64)) = some after := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  refine ⟨⟨after,stored,CC.Mem.load_store_same stored,?_,?_,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store header.fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩⟩
  · intro j different
    have ne : j.val ≠ i.val := fun h => different (Fin.ext h)
    have separate : offset j+8 ≤ offset i ∨ offset i+8 ≤ offset j := by
      unfold offset
      omega
    exact CC.Mem.load_store_other stored .Mint64 header.block (offset j) (.inr separate)
  · intro j
    have bound := j.isLt
    have separate : 8*(j.val : Int)+8 ≤ offset i := by
      unfold offset
      omega
    exact CC.Mem.load_store_other stored .Mint64 header.block (8*(j.val : Int)) (.inr (.inl separate))

theorem visit {m before : CC.Mem} (header : Header m) (i : Fin 64)
    (writable : CC.Mem.validAccess before .Mint64 header.block (offset i) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) :
    ∃ writes : Store header before i,
      InternalRun ge 3 (.State procedure (.Ssequence (row i) rest) k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le writes.after) := by
  obtain ⟨writes⟩ := store header i writable
  have assigned : CC.doAssignLoc ge.genv_cenv pointerType before
      header.block (pointerOffset i) .Full (.Vlong (0#64)) = some writes.after := by
    simpa only [CC.doAssignLoc,(Arm64CiliumCallerHeaderVectorNullSource.assignment before).1,
      CC.Mem.storev,Arm64CiliumCallerHeaderVectorNullSource.offsets] using writes.stored
  have step : CC.Step2 ge (.State procedure (row i) (.Kseq rest k) (allocation m).1 le before) CC.E0
      (.State procedure .Sskip (.Kseq rest k) (allocation m).1 le writes.after) := by
    apply CC.Step.assign
    · exact CC.doEvalLvalue_sound _ _ _ _ _ _ _ _
        (target_locations header le before i)
    · exact CC.doEvalExpr_sound _ _ _ _ _ _
        (rhs_value before (allocation m).1 le)
    · exact (Arm64CiliumCallerHeaderVectorNullSource.assignment before).2
    · exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ assigned
  have internal : InternalState (.State procedure (row i) (.Kseq rest k) (allocation m).1 le before) := by
    unfold row;trivial
  refine ⟨writes,?_⟩
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step internal step (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))

/-- Real NULL stores transport remaining slot rights and retain the fixed header fields. -/
theorem run_rows {m before : CC.Mem} (header : Header m) (rows : List (Fin 64))
    (rights : ∀ i : Fin 64,CC.Mem.validAccess before .Mint64 header.block (offset i) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) :
    ∃ finalMem,InternalRun ge (3*rows.length)
        (.State procedure (rows.foldr (fun i next => .Ssequence (row i) next) rest) k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le finalMem) ∧
      (∀ i ∈ rows,CC.Mem.load .Mint64 finalMem header.block (offset i) = some (.Vlong (0#64))) ∧
      (∀ i ∉ rows,CC.Mem.load .Mint64 finalMem header.block (offset i) = CC.Mem.load .Mint64 before header.block (offset i)) ∧
      (∀ j : Fin 12,CC.Mem.load .Mint64 finalMem header.block (8*(j.val : Int)) =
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
    obtain ⟨writes,headRun⟩ := visit header head (rights head) le k
      (tail.foldr (fun i next => .Ssequence (row i) next) rest)
    obtain ⟨finalMem,tailRun,tailReads,tailOther,tailFixed,tailBlocks,tailFrame,tailAccess,tailNext⟩ :=
      ih (fun i => (CC.Mem.validAccess_store_eq writes.stored .Mint64 header.block (offset i) .Writable).trans (rights i))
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
      exact (tailFixed j).trans (writes.fixedFields j)
    · intro b different c o
      exact (tailBlocks b different c o).trans (writes.otherBlocks b different c o)

/-- All64 original NULL stores execute on the actual heap; first12pointer fields survive. -/
theorem execute {m before : CC.Mem} (header : Header m)
    (rights : ∀ i : Fin 64,CC.Mem.validAccess before .Mint64 header.block (offset i) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ finalMem,InternalRun ge 192
        (.State procedure Arm64CiliumCallerHeaderSource.after k (allocation m).1 le before)
        (.State procedure after k (allocation m).1 le finalMem) ∧
      Initialized header finalMem 64 ∧
      (∀ j : Fin 12,CC.Mem.load .Mint64 finalMem header.block (8*(j.val : Int)) =
        CC.Mem.load .Mint64 before header.block (8*(j.val : Int))) ∧
      (∀ b,b ≠ header.block → ∀ c o,CC.Mem.load c finalMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧ finalMem.nextblock = before.nextblock := by
  obtain ⟨finalMem,run,reads,_,fixed,blocks,frame,access,frontier⟩ := run_rows header (List.finRange 64) rights le k after
  refine ⟨finalMem,?_,(fun i _ => reads i (List.mem_finRange i)),fixed,blocks,frame,access,frontier⟩
  have mapped : List.ofFn row = (List.finRange 64).map row := by
    simp only [List.finRange,List.map_ofFn,Function.comp_def]
  rw [Arm64CiliumCallerHeaderVectorNullSource.source]
  simpa only [List.length_finRange,mapped,List.foldr_map] using run

/-- Continue the SAME twelve actual header-pointer stores with64real NULL stores. -/
theorem from_header {m before : CC.Mem} (header : Header m) (sources : Sources m)
    (fixedRights : ∀ i : Fin 12,CC.Mem.validAccess before .Mint64 header.block (8*(i.val : Int)) .Writable = true)
    (rights : ∀ i : Fin 64,CC.Mem.validAccess before .Mint64 header.block (offset i) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ finalMem,InternalRun ge 228
        (.State procedure Arm64CiliumCallerContextGPR.after k (allocation m).1 le before)
        (.State procedure after k (allocation m).1 le finalMem) ∧
      Initialized header finalMem 64 ∧
      Arm64CiliumCallerHeaderSequence.Initialized header sources finalMem 12 ∧
      (∀ b,b ≠ header.block → ∀ c o,CC.Mem.load c finalMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧ finalMem.nextblock = before.nextblock := by
  obtain ⟨middle,headerRun,headerReads,headerBlocks,headerFrame,headerAccess,headerNext⟩ :=
    Arm64CiliumCallerMOVHeader.execute header sources fixedRights le k
  have currentRights : ∀ i : Fin 64,CC.Mem.validAccess middle .Mint64 header.block (offset i) .Writable = true := by
    intro i
    unfold CC.Mem.validAccess
    have range : CC.Mem.rangePerm middle header.block (offset i) (offset i+CC.sizeChunk .Mint64) .Cur .Writable =
        CC.Mem.rangePerm before header.block (offset i) (offset i+CC.sizeChunk .Mint64) .Cur .Writable :=
      CC.Mem.rangePerm_congr (fun position => by simp only [CC.Mem.perm,headerAccess])
    rw [range]
    exact rights i
  obtain ⟨finalMem,run,initialized,fixed,blocks,frame,access,frontier⟩ := execute header currentRights le k
  exact ⟨finalMem,headerRun.trans run,initialized,(fun i below => (fixed i).trans (headerReads i below)),
    (fun b different c o => (blocks b different c o).trans (headerBlocks b different c o)),
    headerFrame.trans frame,access.trans headerAccess,frontier.trans headerNext⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVHeaderVectorNull
