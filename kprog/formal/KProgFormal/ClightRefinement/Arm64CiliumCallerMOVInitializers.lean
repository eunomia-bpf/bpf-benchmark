import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVGPRSequence
import KProgFormal.ClightRefinement.Arm64CiliumCallerInitializers

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVInitializers
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerTables
open Arm64CiliumCallerInitializers (row name start tagStart afterTables row_source tables_source last_source Cells lastCell)

/-- A reached slot retains its actual linked initializer step and same store.
The old-world execution resource is never transported into this structure. -/
structure Initialized (tags : Bool) (m current : CC.Mem)
    (table : Table tags m) (cell : Cell tags m) where
  before : CC.Mem
  initialized : CC.Mem
  le : CC.TempEnv
  k : CC.Cont
  run : InternalRun ge 1
    (.State procedure (initializer tags) k (allocation m).1 le before)
    (.State procedure .Sskip k (allocation m).1 le initialized)
  stored : CC.Mem.store .Mint64 before table.block 240 (.Vptr cell.block 0) = some initialized
  frame : ∀ c o, CC.Mem.load c current table.block o = CC.Mem.load c initialized table.block o

private theorem right_transport {before after : CC.Mem} (access : after.access = before.access)
    (c : CC.Chunk) (b : CC.Block) (o : Int) :
    CC.Mem.validAccess after c b o .Writable = CC.Mem.validAccess before c b o .Writable := by
  unfold CC.Mem.validAccess
  have range : CC.Mem.rangePerm after b o (o+CC.sizeChunk c) .Cur .Writable =
      CC.Mem.rangePerm before b o (o+CC.sizeChunk c) .Cur .Writable :=
    CC.Mem.rangePerm_congr (fun position => by simp only [CC.Mem.perm,access])
  rw [range]

private theorem indices : ∀ i : Fin 31,
    CC.Integers.Ptrofs.unsigned (CC.Integers.Ptrofs.repr (8 * (i.val : Int))) = 8 * (i.val : Int) ∧
    CC.Integers.Ptrofs.mul (CC.Integers.Ptrofs.repr 8)
      (CC.Cop.ptrofsOfInt .Signed (CC.Integers.Int.repr i.val)) =
      CC.Integers.Ptrofs.repr (8 * (i.val : Int)) := by decide +kernel

/-- Every original row derives its pointer store from real table permissions
and its exact local-cell binding,with no successful-operation premise. -/
theorem store_row {m before : CC.Mem} (tags : Bool) (i : Fin 31)
    (table : Table tags m) (cells : Cells tags m)
    (writable : CC.Mem.validAccess before .Mint64 table.block (8*(i.val : Int)) .Writable = true) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ after,
      InternalRun ge 1
        (.State procedure (row tags i) k (allocation m).1 le before)
        (.State procedure .Sskip k (allocation m).1 le after) ∧
      CC.Mem.store .Mint64 before table.block (8*(i.val : Int))
        (.Vptr (cells.block i) 0) = some after ∧
      CC.Mem.load .Mint64 after table.block (8*(i.val : Int)) =
        some (.Vptr (cells.block i) 0) ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧
      after.nextblock = before.nextblock := by
  have valid := writable
  obtain ⟨after,stored⟩ : ∃ after,CC.Mem.store .Mint64 before table.block
      (8*(i.val : Int)) (.Vptr (cells.block i) 0) = some after := by
    simp only [CC.Mem.store,valid,ite_true]
    exact ⟨_,rfl⟩
  let ofs := CC.Integers.Ptrofs.repr (8*(i.val : Int))
  have array : CC.doEvalExpr ge (allocation m).1 le before
      (.Evar (tableName tags) (tableType tags)) = some (.Vptr table.block 0) := by
    simp only [CC.doEvalExpr,CC.lvalOfVar,table.binding]
    cases tags <;> rfl
  have add : CC.Cop.semBinaryOperation ge.genv_cenv .Oadd (.Vptr table.block 0)
      (tableType tags) (.Vint (CC.Integers.Int.repr i.val)) CC.tint before =
      some (.Vptr table.block ofs) := by
    change some (CC.Val.Vptr table.block (CC.Integers.Ptrofs.add 0
      (CC.Integers.Ptrofs.mul (CC.Integers.Ptrofs.repr 8)
        (CC.Cop.ptrofsOfInt .Signed (CC.Integers.Int.repr i.val))))) = _
    have zero (o : CC.Integers.Ptrofs) : CC.Integers.Ptrofs.add 0 o = o := BitVec.zero_add o
    rw [(indices i).2,zero]
  have address : CC.EvalExpr ge (allocation m).1 le before
      (.Ebinop .Oadd (.Evar (tableName tags) (tableType tags))
        (.Econst_int (CC.Integers.Int.repr i.val) CC.tint)
        (CC.tptr (CC.tptr (cellType tags)))) (.Vptr table.block ofs) :=
    .Ebinop .Oadd _ _ _ _ _ _ (CC.doEvalExpr_sound _ _ _ _ _ _ array) (.Econst_int _ _) add
  have value : CC.doEvalExpr ge (allocation m).1 le before
      (.Eaddrof (.Evar (name tags i) (cellType tags)) (CC.tptr (cellType tags))) =
      some (.Vptr (cells.block i) 0) := by
    simp only [CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,cells.binding]
    rfl
  have cast : CC.Cop.semCast (.Vptr (cells.block i) 0) (CC.tptr (cellType tags))
      (CC.tptr (cellType tags)) before = some (.Vptr (cells.block i) 0) := by cases tags <;> rfl
  have assign : CC.doAssignLoc ge.genv_cenv (CC.tptr (cellType tags)) before table.block ofs .Full
      (.Vptr (cells.block i) 0) = some after := by
    change CC.Mem.store .Mint64 before table.block (CC.Integers.Ptrofs.unsigned ofs)
      (.Vptr (cells.block i) 0) = some after
    rw [(indices i).1]
    exact stored
  have step : CC.Step2 ge
      (.State procedure (row tags i) k (allocation m).1 le before) CC.E0
      (.State procedure .Sskip k (allocation m).1 le after) := by
    rw [row_source]
    apply CC.Step.assign
    · exact .Ederef _ _ _ _ address
    · exact CC.doEvalExpr_sound _ _ _ _ _ _ value
    · exact cast
    · exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ assign
  have internal : InternalState (.State procedure (row tags i) k (allocation m).1 le before) := by
    rw [row_source];trivial
  exact ⟨after,.step internal step (.refl _),stored,CC.Mem.load_store_same stored,
    FrameBelow.store table.fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩


/-- Slot30 is the original last row, with its actual linked step. -/
theorem initializer_store {m before : CC.Mem} (tags : Bool) (table : Table tags m)
    (cells : Cells tags m) (writable : CC.Mem.validAccess before .Mint64 table.block 240 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ after,
      InternalRun ge 1
        (.State procedure (initializer tags) k (allocation m).1 le before)
        (.State procedure .Sskip k (allocation m).1 le after) ∧
      CC.Mem.store .Mint64 before table.block 240 (.Vptr (cells.block 30) 0) = some after ∧
      CC.Mem.load .Mint64 after table.block 240 = some (.Vptr (cells.block 30) 0) ∧
      (∀ b,b ≠ table.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧
      after.nextblock = before.nextblock := by
  obtain ⟨after,run,stored,read,frame,access,next⟩ := store_row tags 30 table cells writable le k
  rw [last_source] at run
  exact ⟨after,run,stored,read,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),frame,access,next⟩

/-- The original rows execute once,in order,while retaining every slot and
all non-table blocks through those same concrete stores. -/
theorem run_rows {m before : CC.Mem} (tags : Bool) (rows : List (Fin 31))
    (table : Table tags m) (cells : Cells tags m)
    (rights : ∀ i : Fin 31,CC.Mem.validAccess before .Mint64 table.block (8*(i.val : Int)) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) :
    ∃ after,
      InternalRun ge (3*rows.length)
        (.State procedure (rows.foldr (fun i next => .Ssequence (row tags i) next) rest)
          k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le after) ∧
      (∀ i ∈ rows,CC.Mem.load .Mint64 after table.block (8*(i.val : Int)) =
        some (.Vptr (cells.block i) 0)) ∧
      (∀ i ∉ rows,CC.Mem.load .Mint64 after table.block (8*(i.val : Int)) =
        CC.Mem.load .Mint64 before table.block (8*(i.val : Int))) ∧
      (∀ b,b ≠ table.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧
      after.nextblock = before.nextblock := by
  induction rows generalizing before with
  | nil =>
    refine ⟨before,.refl _,?_,?_,?_,FrameBelow.refl _ _,rfl,rfl⟩
    · intro i member;cases member
    · intro i absent;rfl
    · intro b different c o;rfl
  | cons head tail ih =>
    let next := tail.foldr (fun i next => .Ssequence (row tags i) next) rest
    obtain ⟨middle,headRun,stored,headRead,headFrame,headAccess,headNext⟩ :=
      store_row tags head table cells (rights head) le (.Kseq next k)
    have first : InternalRun ge 3
        (.State procedure (.Ssequence (row tags head) next) k (allocation m).1 le before)
        (.State procedure next k (allocation m).1 le middle) :=
      .step trivial (CC.doStep_sound _ _ _ _ rfl)
        (headRun.trans (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))
    obtain ⟨after,tailRun,tailRead,tailOther,tailBlocks,tailFrame,tailAccess,tailNext⟩ :=
      ih (fun i => (CC.Mem.validAccess_store_eq stored .Mint64 table.block (8*(i.val : Int)) .Writable).trans (rights i))
    have headOther (i : Fin 31) (different : i ≠ head) :
        CC.Mem.load .Mint64 middle table.block (8*(i.val : Int)) =
          CC.Mem.load .Mint64 before table.block (8*(i.val : Int)) := by
      have ne : i.val ≠ head.val := fun same => different (Fin.ext same)
      have separate : 8*(i.val : Int)+8 ≤ 8*(head.val : Int) ∨
          8*(head.val : Int)+8 ≤ 8*(i.val : Int) := by omega
      exact CC.Mem.load_store_other stored _ _ _ (.inr separate)
    refine ⟨after,?_,?_,?_,?_,headFrame.trans tailFrame,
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
      exact (tailBlocks b different c o).trans (CC.Mem.load_store_other stored c b o (.inl different))

def firstThirty : List (Fin 31) :=
  (List.finRange 30).map (fun i => ⟨i.val,by have := i.isLt;omega⟩)
private theorem first_thirty : ∀ i : Fin 31,i ∈ firstThirty ↔ i.val < 30 := by decide +kernel
private theorem first_length : firstThirty.length = 30 := by decide +kernel
private theorem complete_rows : List.finRange 31 = firstThirty ++ [30] := by decide +kernel

/-- Keep the final row's genuine1step initializer trace;its whole table-block
frame will survive the subsequent OTHER table's initialization. -/
theorem initialize_group {m before : CC.Mem} (tags : Bool)
    (table : Table tags m) (cells : Cells tags m)
    (rights : ∀ i : Fin 31,CC.Mem.validAccess before .Mint64 table.block (8*(i.val : Int)) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) :
    ∃ after,
      InternalRun ge 93
        (.State procedure ((List.finRange 31).foldr
          (fun i next => .Ssequence (row tags i) next) rest) k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le after) ∧
      (∀ i,CC.Mem.load .Mint64 after table.block (8*(i.val : Int)) =
        some (.Vptr (cells.block i) 0)) ∧
      Nonempty (Initialized tags m after table (lastCell tags cells)) ∧
      (∀ b,b ≠ table.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧
      after.nextblock = before.nextblock := by
  let finalRow : CC.Stmt := .Ssequence (row tags 30) rest
  obtain ⟨middle,prefixRun,reads,_,blocks,frame,midAccess,midNext⟩ :=
    run_rows tags firstThirty table cells rights le k finalRow
  have lastRight : CC.Mem.validAccess middle .Mint64 table.block 240 .Writable = true :=
    (right_transport midAccess .Mint64 table.block 240).trans (rights 30)
  obtain ⟨after,one,stored,read,other,lastFrame,lastAccess,lastNext⟩ :=
    initializer_store tags table cells lastRight le (.Kseq rest k)
  have last : InternalRun ge 3
      (.State procedure finalRow k (allocation m).1 le middle)
      (.State procedure rest k (allocation m).1 le after) := by
    dsimp only [finalRow]
    rw [last_source]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (one.trans (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))
  have run : InternalRun ge 93
      (.State procedure ((List.finRange 31).foldr
        (fun i next => .Ssequence (row tags i) next) rest) k (allocation m).1 le before)
      (.State procedure rest k (allocation m).1 le after) := by
    simpa only [complete_rows,List.foldr_append,List.foldr_cons,List.foldr_nil,
      first_length,finalRow] using prefixRun.trans last
  refine ⟨after,run,?_,⟨⟨middle,after,le,.Kseq rest k,one,stored,fun _ _ => rfl⟩⟩,
    ?_,frame.trans lastFrame,lastAccess.trans midAccess,lastNext.trans midNext⟩
  · intro i
    by_cases earlier : i.val < 30
    · have previous := reads i ((first_thirty i).mpr earlier)
      have apart : 8*(i.val : Int)+8 ≤ 240 := by omega
      have kept : CC.Mem.load .Mint64 after table.block (8*(i.val : Int)) =
          CC.Mem.load .Mint64 middle table.block (8*(i.val : Int)) :=
        CC.Mem.load_store_other stored .Mint64 table.block (8*(i.val : Int)) (.inr (.inl apart))
      exact kept.trans previous
    · have same : i = 30 := by apply Fin.ext;have := i.isLt;omega
      subst i
      exact read
  · intro b different c o
    exact (other b different c o).trans (blocks b different c o)

/-- All62 ORIGINAL assignments in their real word0..30/tag0..30 order.
The actual following vector/provider source is retained as afterTables. -/
theorem execute_framed {m before : CC.Mem} (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (wordRights : ∀ i : Fin 31,CC.Mem.validAccess before .Mint64 words.block (8*(i.val : Int)) .Writable = true)
    (tagRights : ∀ i : Fin 31,CC.Mem.validAccess before .Mint64 tags.block (8*(i.val : Int)) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ after,
      InternalRun ge 186
        (.State procedure start k (allocation m).1 le before)
        (.State procedure afterTables k (allocation m).1 le after) ∧
      (∀ i,CC.Mem.load .Mint64 after words.block (8*(i.val : Int)) =
        some (.Vptr (wordCells.block i) 0)) ∧
      (∀ i,CC.Mem.load .Mint64 after tags.block (8*(i.val : Int)) =
        some (.Vptr (tagCells.block i) 0)) ∧
      Nonempty (Initialized false m after words (lastCell false wordCells)) ∧
      Nonempty (Initialized true m after tags (lastCell true tagCells)) ∧
      (∀ b,b ≠ words.block → b ≠ tags.block → ∀ c o,
        CC.Mem.load c after b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧
      after.nextblock = before.nextblock := by
  obtain ⟨middle,wordRun,wordReads,⟨wordEntry⟩,wordOther,wordFrame,wordAccess,wordNext⟩ :=
    initialize_group false words wordCells wordRights le k tagStart
  obtain ⟨after,tagRun,tagReads,tagEntry,tagOther,tagFrame,tagAccess,tagNext⟩ :=
    initialize_group true tags tagCells
      (fun i => (right_transport wordAccess .Mint64 tags.block (8*(i.val : Int))).trans (tagRights i)) le k afterTables
  have different : words.block ≠ tags.block :=
    (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _ words.binding tags.binding
      (by decide +kernel : tableName false ≠ tableName true)
  have wordEntry' : Initialized false m after words (lastCell false wordCells) :=
    {wordEntry with frame := fun c o =>
      (tagOther words.block different c o).trans (wordEntry.frame c o)}
  have run : InternalRun ge 186
      (.State procedure start k (allocation m).1 le before)
      (.State procedure afterTables k (allocation m).1 le after) := by
    rw [← List.foldr_map] at wordRun tagRun
    rw [← tables_source.1] at wordRun
    rw [← tables_source.2] at tagRun
    exact wordRun.trans tagRun
  exact ⟨after,run,
    (fun i => (tagOther words.block different .Mint64 (8*(i.val : Int))).trans (wordReads i)),
    tagReads,⟨wordEntry'⟩,tagEntry,
    (fun b notWord notTag c o => (tagOther b notTag c o).trans (wordOther b notWord c o)),
    wordFrame.trans tagFrame,
    tagAccess.trans wordAccess,tagNext.trans wordNext⟩

/-- The SAME actual31GPRchain feeds all62 original pointer-table stores.
Their frame is relative to the actual GPR output heap; callbacks need not
preserve the earlier heap or pointer/ABI observations. -/
theorem from_chain {m before beforeTables : CC.Mem} {inputs : Fin 30 → BitVec 64} {trace : CC.Trace}
    (chain : Arm64CiliumCallerMOVGPRSequence.Chain m inputs 0 31 before trace beforeTables)
    (words : Table false m) (tags : Table true m) (wordCells : Cells false m) (tagCells : Cells true m)
    (wordRights : ∀ i : Fin 31,CC.Mem.validAccess beforeTables .Mint64 words.block (8*(i.val : Int)) .Writable = true)
    (tagRights : ∀ i : Fin 31,CC.Mem.validAccess beforeTables .Mint64 tags.block (8*(i.val : Int)) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ after,
      CC.Star (CC.Step2 ge) (.State procedure Arm64CiliumCallerDefaults.after k (allocation m).1 le before) trace
        (.State procedure afterTables k (allocation m).1
          (Arm64CiliumCallerGPRSequence.finalTemps inputs 0 31 le) after) ∧
      (∀ i,CC.Mem.load .Mint64 after words.block (8*(i.val : Int)) = some (.Vptr (wordCells.block i) 0)) ∧
      (∀ i,CC.Mem.load .Mint64 after tags.block (8*(i.val : Int)) = some (.Vptr (tagCells.block i) 0)) ∧
      Nonempty (Initialized false m after words (lastCell false wordCells)) ∧
      Nonempty (Initialized true m after tags (lastCell true tagCells)) ∧
      (∀ b,b ≠ words.block → b ≠ tags.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c beforeTables b o) ∧
      FrameBelow m.nextblock beforeTables after ∧ after.access = beforeTables.access ∧
      after.nextblock = beforeTables.nextblock := by
  obtain ⟨after,run,wordReads,tagReads,wordEntry,tagEntry,blocks,frame,access,frontier⟩ :=
    execute_framed words tags wordCells tagCells wordRights tagRights
      (Arm64CiliumCallerGPRSequence.finalTemps inputs 0 31 le) k
  have full := star_trans (Arm64CiliumCallerMOVGPRSequence.whole chain le k) run.sound
  refine ⟨after,?_,wordReads,tagReads,wordEntry,tagEntry,blocks,frame,access,frontier⟩
  simpa only [CC.E0,CC.Eapp,List.append_nil] using full

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVInitializers
