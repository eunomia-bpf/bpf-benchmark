import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVVectorPointerLoopValues
import KProgFormal.ClightRefinement.Arm64CiliumCallerVectorPointerLoopSequence

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVVectorPointerLoop
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header)
open Arm64CiliumCallerVectorSource (Storage)
open Arm64CiliumCallerVectorPointerLoopSource
open Arm64CiliumCallerMOVVectorPointerLoopValues (headerPointerOffset vectorPointerOffset)
open Arm64CiliumCallerVectorPointerLoopMemory (Store)
open Arm64CiliumCallerVectorPointerLoopSequence (Initialized)

private theorem right_transport {before after : CC.Mem} (access : after.access = before.access)
    (c : CC.Chunk) (b : CC.Block) (o : Int) :
    CC.Mem.validAccess after c b o .Writable = CC.Mem.validAccess before c b o .Writable := by
  unfold CC.Mem.validAccess
  have range : CC.Mem.rangePerm after b o (o+CC.sizeChunk c) .Cur .Writable =
      CC.Mem.rangePerm before b o (o+CC.sizeChunk c) .Cur .Writable :=
    CC.Mem.rangePerm_congr (fun position => by simp only [CC.Mem.perm,access])
  rw [range]

private theorem bounds : ∀ (high : Bool) (i : Fin 32),
    96 ≤ headerOffset high i ∧ headerOffset high i+8 ≤ 608 := by decide +kernel
private theorem tail_lower : ∀ j : Fin 16,
    608 ≤ Arm64CiliumCallerHeaderTailSource.offset j := by decide +kernel

theorem store {m supplied : CC.Mem} (header : Header m) (vectors : Storage m)
    (high : Bool) (i : Fin 32) (writable : CC.Mem.validAccess supplied .Mint64 header.block (headerOffset high i) .Writable = true) :
    Nonempty (Store header vectors supplied high i) := by
  obtain ⟨after,stored⟩ : ∃ after,CC.Mem.store .Mint64 supplied header.block
      (headerOffset high i) (.Vptr vectors.block (vectorPointerOffset high i)) = some after := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  refine ⟨⟨after,stored,CC.Mem.load_store_same stored,?_,?_,?_,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store header.fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩⟩
  · intro j different
    have ne : j.val ≠ (slot high i).val := fun h => different (Fin.ext h)
    have separate : Arm64CiliumCallerHeaderVectorNullSource.offset j+8 ≤ headerOffset high i ∨
        headerOffset high i+8 ≤ Arm64CiliumCallerHeaderVectorNullSource.offset j := by
      rw [← (header_slots high i).1]
      unfold Arm64CiliumCallerHeaderVectorNullSource.offset
      omega
    exact CC.Mem.load_store_other stored .Mint64 header.block _ (.inr separate)
  · intro j
    have bound := j.isLt
    have separate : 8*(j.val : Int)+8 ≤ headerOffset high i := by
      have lower := (bounds high i).1
      omega
    exact CC.Mem.load_store_other stored .Mint64 header.block _ (.inr (.inl separate))
  · intro j
    have separate : headerOffset high i+8 ≤ Arm64CiliumCallerHeaderTailSource.offset j := by
      have upper := (bounds high i).2
      have lower := tail_lower j
      omega
    exact CC.Mem.load_store_other stored (Arm64CiliumCallerHeaderTailSource.chunk j)
      header.block _ (.inr (.inr separate))

theorem assign {m before : CC.Mem} (header : Header m) (vectors : Storage m)
    (high : Bool) (i : Fin 32) (writable : CC.Mem.validAccess before .Mint64 header.block (headerOffset high i) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont)
    (indexFound : le.get Arm64CiliumCallerUnit._i = some (.Vint (CC.Integers.Int.repr i.val))) :
    ∃ writes : Store header vectors before high i,
      InternalRun ge 1 (.State procedure (assignment high) k (allocation m).1 le before)
        (.State procedure .Sskip k (allocation m).1 le writes.after) := by
  obtain ⟨writes⟩ := store header vectors high i writable
  have assigned : CC.doAssignLoc ge.genv_cenv pointerType before
      header.block (headerPointerOffset high i) .Full
      (.Vptr vectors.block (vectorPointerOffset high i)) = some writes.after := by
    simpa only [CC.doAssignLoc,
      (Arm64CiliumCallerMOVVectorPointerLoopValues.assignment before high vectors.block
        (vectorPointerOffset high i)).1,
      CC.Mem.storev,(Arm64CiliumCallerMOVVectorPointerLoopValues.offsets high i).1,
      Arm64CiliumCallerVectorPointerLoopValues.vectorPointerOffset,
      Arm64CiliumCallerMOVVectorPointerLoopValues.vectorPointerOffset] using writes.stored
  have step : CC.Step2 ge (.State procedure (assignment high) k (allocation m).1 le before) CC.E0
      (.State procedure .Sskip k (allocation m).1 le writes.after) := by
    apply CC.Step.assign
    · exact CC.doEvalLvalue_sound _ _ _ _ _ _ _ _
        (Arm64CiliumCallerMOVVectorPointerLoopValues.target_locations header le before high i indexFound)
    · exact CC.doEvalExpr_sound _ _ _ _ _ _
        (Arm64CiliumCallerMOVVectorPointerLoopValues.source_values vectors le before high i indexFound)
    · exact (Arm64CiliumCallerMOVVectorPointerLoopValues.assignment before high vectors.block
        (vectorPointerOffset high i)).2
    · exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ assigned
  have internal : InternalState (.State procedure (assignment high) k (allocation m).1 le before) := by
    unfold assignment;trivial
  exact ⟨writes,.step internal step (.refl _)⟩

private theorem opposite_slots : ∀ i : Fin 32,slot false i ≠ slot true i := by decide +kernel
private theorem different_slots (side high : Bool) (i j : Fin 32) (different : j ≠ i) :
    slot side j ≠ slot high i := by
  intro same
  have eq := congrArg Fin.val same
  have ne : j.val ≠ i.val := fun h => different (Fin.ext h)
  have ib := i.isLt
  have jb := j.isLt
  cases side <;> cases high <;>
    simp only [slot,Bool.false_eq_true,ite_false,ite_true] at eq <;> omega

/-- The original guard, two actual stores and increment make one11-step iteration. -/
theorem iteration {m before : CC.Mem} (header : Header m) (vectors : Storage m)
    (i : Fin 32) (rights : ∀ high : Bool,CC.Mem.validAccess before .Mint64 header.block (headerOffset high i) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont)
    (indexFound : le.get _i = some (.Vint (CC.Integers.Int.repr i.val))) :
    ∃ after,InternalRun ge 11 (.State procedure loop k (allocation m).1 le before)
        (.State procedure loop k (allocation m).1
          (le.set _i (.Vint (CC.Integers.Int.repr (i.val+1)))) after) ∧
      (∀ high,CC.Mem.load .Mint64 after header.block (headerOffset high i) =
        some (.Vptr vectors.block (vectorPointerOffset high i))) ∧
      (∀ (side : Bool) (j : Fin 32),j ≠ i →
        CC.Mem.load .Mint64 after header.block (headerOffset side j) =
          CC.Mem.load .Mint64 before header.block (headerOffset side j)) ∧
      (∀ j : Fin 12,CC.Mem.load .Mint64 after header.block (8*(j.val : Int)) =
        CC.Mem.load .Mint64 before header.block (8*(j.val : Int))) ∧
      (∀ j : Fin 16,CC.Mem.load (Arm64CiliumCallerHeaderTailSource.chunk j)
          after header.block (Arm64CiliumCallerHeaderTailSource.offset j) =
        CC.Mem.load (Arm64CiliumCallerHeaderTailSource.chunk j)
          before header.block (Arm64CiliumCallerHeaderTailSource.offset j)) ∧
      (∀ b,b ≠ header.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧
      after.nextblock = before.nextblock := by
  let loopK := CC.Cont.Kloop1 body increment k
  let stores := CC.Stmt.Ssequence (assignment false) (assignment true)
  obtain ⟨low,lowRun⟩ := assign
    header vectors false i (rights false) le (.Kseq (assignment true) loopK) indexFound
  obtain ⟨high,highRun⟩ := assign
    header vectors true i ((CC.Mem.validAccess_store_eq low.stored .Mint64 header.block (headerOffset true i) .Writable).trans (rights true)) le loopK indexFound
  have test := Arm64CiliumCallerMOVVectorPointerLoopValues.condition_values (m := m) le before
    ⟨i.val,by have bound := i.isLt;omega⟩ indexFound
  change CC.doEvalExpr ge (allocation m).1 le before condition =
    some (.Vint (if i.val < 32 then 1 else 0)) at test
  rw [ite_eq_left i.isLt] at test
  have branch : CC.doStep ge
      (.State procedure guard (.Kseq stores loopK) (allocation m).1 le before) =
      some (CC.E0,.State procedure .Sskip (.Kseq stores loopK) (allocation m).1 le before) := by
    simp only [Arm64CiliumCallerVectorPointerLoopSource.guard,CC.doStep,test]
    rfl
  have incrementStep : CC.doStep ge
      (.State procedure increment (.Kloop2 body increment k) (allocation m).1 le high.after) =
      some (CC.E0,.State procedure .Sskip (.Kloop2 body increment k) (allocation m).1
        (le.set _i (.Vint (CC.Integers.Int.repr (i.val+1)))) high.after) := by
    simp only [increment,CC.doStep,
      Arm64CiliumCallerMOVVectorPointerLoopValues.increment_values (m := m) le high.after i indexFound]
  have loopPrefix : InternalRun ge 5
      (.State procedure loop k (allocation m).1 le before)
      (.State procedure (assignment false) (.Kseq (assignment true) loopK) (allocation m).1 le before) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl)
        (.step trivial (CC.doStep_sound _ _ _ _ branch)
          (.step trivial (CC.doStep_sound _ _ _ _ rfl)
            (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))))
  have middle : InternalRun ge 1
      (.State procedure .Sskip (.Kseq (assignment true) loopK) (allocation m).1 le low.after)
      (.State procedure (assignment true) loopK (allocation m).1 le low.after) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have suffix : InternalRun ge 3
      (.State procedure .Sskip loopK (allocation m).1 le high.after)
      (.State procedure loop k (allocation m).1
        (le.set _i (.Vint (CC.Integers.Int.repr (i.val+1)))) high.after) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ incrementStep)
        (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))
  refine ⟨high.after,(((loopPrefix.trans lowRun).trans middle).trans highRun).trans suffix,?_,?_,
    (fun j => (high.fixedFields j).trans (low.fixedFields j)),
    (fun j => (high.tailFields j).trans (low.tailFields j)),
    (fun b different c o => (high.otherBlocks b different c o).trans (low.otherBlocks b different c o)),
    low.frame.trans high.frame,high.access.trans low.access,high.frontier.trans low.frontier⟩
  · intro side
    cases side
    · have kept := high.otherFields (slot false i) (opposite_slots i)
      rw [(header_slots false i).1] at kept
      exact kept.trans low.read
    · exact high.read
  · intro side j different
    have keepHigh := high.otherFields (slot side j) (different_slots side true i j different)
    have keepLow := low.otherFields (slot side j) (different_slots side false i j different)
    rw [(header_slots side j).1] at keepHigh keepLow
    exact keepHigh.trans keepLow

theorem run_from {m : CC.Mem} (header : Header m) (vectors : Storage m)
    (count n : Nat) (bound : n+count ≤ 32) (before : CC.Mem) (le : CC.TempEnv) (k : CC.Cont)
    (indexFound : le.get _i = some (.Vint (CC.Integers.Int.repr n)))
    (rights : ∀ (high : Bool) (i : Fin 32),CC.Mem.validAccess before .Mint64 header.block (headerOffset high i) .Writable = true)
    (initialized : Initialized header vectors before n) :
    ∃ finalMem finalLe,InternalRun ge (11*count)
        (.State procedure loop k (allocation m).1 le before)
        (.State procedure loop k (allocation m).1 finalLe finalMem) ∧
      finalLe.get _i = some (.Vint (CC.Integers.Int.repr (n+count))) ∧
      (∀ id,id ≠ _i → finalLe.get id = le.get id) ∧
      Initialized header vectors finalMem (n+count) ∧
      (∀ j : Fin 12,CC.Mem.load .Mint64 finalMem header.block (8*(j.val : Int)) =
        CC.Mem.load .Mint64 before header.block (8*(j.val : Int))) ∧
      (∀ j : Fin 16,CC.Mem.load (Arm64CiliumCallerHeaderTailSource.chunk j)
          finalMem header.block (Arm64CiliumCallerHeaderTailSource.offset j) =
        CC.Mem.load (Arm64CiliumCallerHeaderTailSource.chunk j)
          before header.block (Arm64CiliumCallerHeaderTailSource.offset j)) ∧
      (∀ b,b ≠ header.block → ∀ c o,CC.Mem.load c finalMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧
      finalMem.nextblock = before.nextblock := by
  induction count generalizing n before le with
  | zero =>
    refine ⟨before,le,.refl _,indexFound,?_,initialized,?_,?_,?_,FrameBelow.refl _ _,rfl,rfl⟩
    · intro id different;rfl
    · intro j;rfl
    · intro j;rfl
    · intro b different c o;rfl
  | succ count ih =>
    have nBound : n < 32 := by omega
    let i : Fin 32 := ⟨n,nBound⟩
    obtain ⟨middle,headRun,headRead,headOther,headFixed,headTail,headBlocks,
        headFrame,headAccess,headNext⟩ :=
      iteration
        header vectors i (fun high => rights high i) le k indexFound
    have initializedNext : Initialized header vectors middle (n+1) := by
      intro high j below
      by_cases same : j = i
      · subst j;exact headRead high
      · have ne : j.val ≠ n := fun h => same (Fin.ext h)
        exact (headOther high j same).trans (initialized high j (by omega))
    obtain ⟨finalMem,finalLe,tailRun,tailIndex,tailTemps,tailRead,tailFixed,tailTail,tailBlocks,
        tailFrame,tailAccess,tailNext⟩ :=
      ih (n+1) (by omega) middle
        (le.set _i (.Vint (CC.Integers.Int.repr (n+1))))
        (CC.PTree.gss _ _ _)
        (fun high j => (right_transport headAccess .Mint64 header.block (headerOffset high j)).trans (rights high j)) initializedNext
    have total : n+1+count = n+Nat.succ count := by omega
    have totalIndex : ((n+1 : Nat) : Int)+(count : Int) =
        (n : Int)+((Nat.succ count : Nat) : Int) := by omega
    rw [totalIndex] at tailIndex
    rw [total] at tailRead
    refine ⟨finalMem,finalLe,?_,tailIndex,?_,tailRead,
      (fun j => (tailFixed j).trans (headFixed j)),
      (fun j => (tailTail j).trans (headTail j)),
      (fun b different c o => (tailBlocks b different c o).trans (headBlocks b different c o)),
      headFrame.trans tailFrame,tailAccess.trans headAccess,tailNext.trans headNext⟩
    · simpa only [Nat.mul_succ,Nat.add_comm] using headRun.trans tailRun
    · intro id different
      exact (tailTemps id different).trans (CC.PTree.gso _ _ _ _ (Ne.symm different))


/-- Four setup steps,32 genuine11-step iterations and six exit steps. -/
theorem execute {m before : CC.Mem} (header : Header m) (vectors : Storage m)
    (le : CC.TempEnv) (k : CC.Cont) (rights : ∀ (high : Bool) (i : Fin 32),CC.Mem.validAccess before .Mint64 header.block (headerOffset high i) .Writable = true) :
    ∃ finalMem finalLe,InternalRun ge 362
        (.State procedure Arm64CiliumCallerHeaderTailSource.after k (allocation m).1 le before)
        (.State procedure after k (allocation m).1 finalLe finalMem) ∧
      finalLe.get _i = some (.Vint (32#32)) ∧
      (∀ id,id ≠ _i → finalLe.get id = le.get id) ∧
      Initialized header vectors finalMem 32 ∧
      (∀ j : Fin 12,CC.Mem.load .Mint64 finalMem header.block (8*(j.val : Int)) =
        CC.Mem.load .Mint64 before header.block (8*(j.val : Int))) ∧
      (∀ j : Fin 16,CC.Mem.load (Arm64CiliumCallerHeaderTailSource.chunk j)
          finalMem header.block (Arm64CiliumCallerHeaderTailSource.offset j) =
        CC.Mem.load (Arm64CiliumCallerHeaderTailSource.chunk j)
          before header.block (Arm64CiliumCallerHeaderTailSource.offset j)) ∧
      (∀ b,b ≠ header.block → ∀ c o,CC.Mem.load c finalMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧
      finalMem.nextblock = before.nextblock := by
  have empty : Initialized header vectors before 0 := by
    intro high i impossible;omega
  obtain ⟨finalMem,finalLe,loopRun,finalIndex,temps,reads,fixedFields,tailFields,blocks,frame,
      finalAccess,finalNext⟩ :=
    run_from header vectors 32 0 (by decide) before (le.set _i (.Vint (0#32)))
      (.Kseq after k) (CC.PTree.gss _ _ _) rights empty
  have index32 : finalLe.get _i = some (.Vint (32#32)) := finalIndex
  refine ⟨finalMem,finalLe,
    ((Arm64CiliumCallerMOVVectorPointerLoopValues.initialized (m := m) (before := before) le k).trans loopRun).trans
      (Arm64CiliumCallerMOVVectorPointerLoopValues.exited (m := m) (before := finalMem) finalLe k index32),
    index32,?_,reads,fixedFields,tailFields,blocks,frame,finalAccess,finalNext⟩
  intro id different
  exact (temps id different).trans (CC.PTree.gso _ _ _ _ (Ne.symm different))


/-- The SAME real current-value tail heap feeds the whole original pointer loop. -/
theorem from_tail {m before : CC.Mem} (header : Header m)
    (resource : Arm64CiliumCallerHeaderTailValues.Storage m) (vectors : Storage m)
    (tailRights : ∀ i : Fin 16,CC.Mem.validAccess before (Arm64CiliumCallerHeaderTailSource.chunk i)
      header.block (Arm64CiliumCallerHeaderTailSource.offset i) .Writable = true)
    (rights : ∀ (high : Bool) (i : Fin 32),CC.Mem.validAccess before .Mint64 header.block (headerOffset high i) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ finalMem finalLe,InternalRun ge 410
        (.State procedure Arm64CiliumCallerHeaderVectorNullSource.after k (allocation m).1 le before)
        (.State procedure after k (allocation m).1 finalLe finalMem) ∧
      finalLe.get _i = some (.Vint (32#32)) ∧
      (∀ id,id ≠ _i → finalLe.get id = le.get id) ∧
      Initialized header vectors finalMem 32 ∧
      Arm64CiliumCallerMOVHeaderTail.Initialized header resource finalMem 16 ∧
      (∀ j : Fin 12,CC.Mem.load .Mint64 finalMem header.block (8*(j.val : Int)) =
        CC.Mem.load .Mint64 before header.block (8*(j.val : Int))) ∧
      (∀ b,b ≠ header.block → ∀ c o,CC.Mem.load c finalMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧ finalMem.nextblock = before.nextblock := by
  obtain ⟨middle,tailRun,tailReads,tailOld,tailBlocks,tailFrame,tailAccess,tailNext⟩ :=
    Arm64CiliumCallerMOVHeaderTail.execute header resource tailRights le k
  have currentRights : ∀ (high : Bool) (i : Fin 32),CC.Mem.validAccess middle .Mint64 header.block (headerOffset high i) .Writable = true :=
    fun high i => (right_transport tailAccess .Mint64 header.block (headerOffset high i)).trans (rights high i)
  obtain ⟨finalMem,finalLe,run,index,temps,reads,fixed,tailValues,blocks,frame,access,frontier⟩ :=
    execute header vectors le k currentRights
  refine ⟨finalMem,finalLe,tailRun.trans run,index,temps,reads,
    (fun i below => (tailValues i).trans (tailReads i below)),?_,
    (fun b different c o => (blocks b different c o).trans (tailBlocks b different c o)),
    tailFrame.trans frame,access.trans tailAccess,frontier.trans tailNext⟩
  intro j
  let slot : Fin 76 := ⟨j.val,by have := j.isLt;omega⟩
  exact (fixed j).trans (tailOld slot)

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVVectorPointerLoop
