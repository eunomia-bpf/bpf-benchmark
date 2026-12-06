import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterTagIndex19
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterPayload

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterTag19
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderTailValues (Storage)

private structure Parts where
  pointer : CC.Stmt
  load : CC.Stmt
  copy : CC.Stmt
  store : CC.Stmt

private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do
        throwError "actual caller tag read-modify-write source changed"
      pure node.getAppArgs
    let original ← peel (← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVSTPWriterTagIndex19.after)) none)
    let rest ← peel original[1]!
    let loaded ← peel rest[0]!
    Lean.Elab.Tactic.closeMainGoal `actual_tag_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[original[0]!,loaded[0]!,loaded[1]!,rest[1]!])

noncomputable def statement : CC.Stmt := Arm64CiliumCallerMOVSTPWriterTagIndex19.after
noncomputable def pointer : CC.Stmt := parts.pointer
noncomputable def load : CC.Stmt := parts.load
noncomputable def copy : CC.Stmt := parts.copy
noncomputable def store : CC.Stmt := parts.store
private noncomputable def pointerTy : CC.Ty := CC.tptr (CC.tvolatile CC.tulong)
private noncomputable def pointerExpr : CC.Expr :=
  .Ecast (.Ecast (.Ebinop .Oadd (.Evar ___a64_stack_tag (CC.tarray CC.tuchar 8))
    (.Ebinop .Oand (.Ecast (.Etempvar ___ti__16 CC.tulong) CC.tulong)
      (.Eunop .Onotint (.Econst_long (CC.Integers.Int64.repr 7) CC.tulong) CC.tulong) CC.tulong)
    (CC.tptr CC.tuchar)) (CC.tptr CC.tvoid)) (CC.tptr CC.tulong)
private noncomputable def address : CC.Expr :=
  .Eaddrof (.Ederef (.Etempvar ___tp__12 pointerTy) (CC.tvolatile CC.tulong)) pointerTy
private noncomputable def updateExpr : CC.Expr :=
  .Ebinop .Oor
    (.Ebinop .Oand (.Etempvar ___tv__12 CC.tulong)
      (.Eunop .Onotint (.Ebinop .Oshl (.Econst_long (CC.Integers.Int64.repr 255) CC.tulong)
        (.Etempvar ___ts__12 CC.tuint) CC.tulong) CC.tulong) CC.tulong)
    (.Ebinop .Oshl (.Ecast (.Ecast (.Etempvar ___a64_stw_tag__4 CC.tuchar) CC.tuchar) CC.tulong)
      (.Etempvar ___ts__12 CC.tuint) CC.tulong) CC.tulong

theorem source : statement = .Ssequence pointer (.Ssequence (.Ssequence load copy) store) := rfl
theorem pointer_source : pointer = .Sset ___tp__12 pointerExpr := rfl
theorem load_source : load = .Sbuiltin (some _t'580) (.EF_vload .Mint64) [pointerTy] [address] := rfl
theorem copy_source : copy = .Sset ___tv__12 (.Etempvar _t'580 (CC.tvolatile CC.tulong)) := rfl
theorem store_source : store = .Sbuiltin none (.EF_vstore .Mint64)
    [pointerTy,CC.tvolatile CC.tulong] [address,updateExpr] := rfl

def updated (original : BitVec 64) : BitVec 64 :=
  (original &&& ~~~((255#64) <<< 24)) ||| (0#64)

theorem updated_eq (original : BitVec 64) :
    updated original = original &&& ~~~((255#64) <<< 24) := BitVec.or_zero

/-- Updating byte3 retains the exact prior byte2 bits of the same tag word. -/
theorem previous_byte2 (original : BitVec 64) :
    updated original &&& ((255#64) <<< 16) = original &&& ((255#64) <<< 16) := by
  rw [updated_eq,BitVec.and_assoc]
  rfl

structure Store {m before : CC.Mem} (header : Storage m) (original : BitVec 64) where
  after : CC.Mem
  stored : CC.Mem.store .Mint64 before (header.block 2) 0 (.Vlong (updated original)) = some after
  read : CC.Mem.load .Mint64 after (header.block 2) 0 = some (.Vlong (updated original))
  otherBlocks : ∀ b,b ≠ header.block 2 → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c before b o
  caller : FrameBelow m.nextblock before after
  access : after.access = before.access
  frontier : after.nextblock = before.nextblock

noncomputable def pointerEnv {m : CC.Mem} (header : Storage m) (le : CC.TempEnv) : CC.TempEnv :=
  le.set ___tp__12 (.Vptr (header.block 2) 0)
noncomputable def loadEnv {m : CC.Mem} (header : Storage m) (le : CC.TempEnv) (original : BitVec 64) : CC.TempEnv :=
  (pointerEnv header le).set _t'580 (.Vlong original)
noncomputable def resultEnv {m : CC.Mem} (header : Storage m) (le : CC.TempEnv) (original : BitVec 64) : CC.TempEnv :=
  (loadEnv header le original).set ___tv__12 (.Vlong original)

private theorem pointer_step_bound (e : CC.Env) (block : CC.Block)
    (binding : e.get ___a64_stack_tag = some (block,CC.tarray CC.tuchar 8)) (le : CC.TempEnv) (before : CC.Mem)
    (index : le.get ___ti__16 = some (.Vlong (3#64))) (k : CC.Cont) :
    CC.doStep ge (.State procedure pointer k e le before) =
      some (CC.E0,.State procedure .Sskip k e (le.set ___tp__12 (.Vptr block 0)) before) := by
  simp only [pointer_source,pointerExpr,CC.doStep,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,binding,index,ite_true]
  rfl

theorem pointer_step {m : CC.Mem} (header : Storage m) (le : CC.TempEnv) (before : CC.Mem)
    (index : le.get ___ti__16 = some (.Vlong (3#64))) (k : CC.Cont) :
    CC.doStep ge (.State procedure pointer k (allocation m).1 le before) =
      some (CC.E0,.State procedure .Sskip k (allocation m).1 (pointerEnv header le) before) :=
  pointer_step_bound (allocation m).1 (header.block 2) (header.binding 2) le before index k

private theorem address_value {m : CC.Mem} (header : Storage m) (le : CC.TempEnv) (before : CC.Mem)
    (ptr : le.get ___tp__12 = some (.Vptr (header.block 2) 0)) :
    CC.doEvalExpr ge (allocation m).1 le before address = some (.Vptr (header.block 2) 0) := by
  simp only [address,CC.doEvalExpr,CC.doEvalLvalue,ptr]

theorem load_builtin {m before : CC.Mem} (header : Storage m) (le : CC.TempEnv)
    (original : BitVec 64)
    (read : CC.Mem.load .Mint64 before (header.block 2) 0 = some (.Vlong original)) (k : CC.Cont) :
    CC.Step2 ge (.State procedure load k (allocation m).1 (pointerEnv header le) before) CC.E0
      (.State procedure .Sskip k (allocation m).1 (loadEnv header le original) before) := by
  rw [load_source]
  apply CC.Step.builtin (vargs := [.Vptr (header.block 2) 0]) (vres := .Vlong original)
  · apply CC.doEvalExprlist_sound
    have ptr : (pointerEnv header le).get ___tp__12 = some (.Vptr (header.block 2) 0) :=
      CC.PTree.gss _ _ _
    have evaluated := address_value header (pointerEnv header le) before ptr
    simp only [CC.doEvalExprlist,evaluated]
    rfl
  · exact CC.VolatileLoadSem.intro _ _ _ _ _ _
      (.nonvol _ _ _ _ _ (Arm64CiliumCallerMOVMemoryWriterPayload.nonvolatile (header.block 2)) read)

theorem store_arguments {m : CC.Mem} (header : Storage m) (le : CC.TempEnv) (before : CC.Mem)
    (original : BitVec 64) (shift : le.get ___ts__12 = some (.Vint (24#32)))
    (tag : le.get ___a64_stw_tag__4 = some (.Vint (0#32))) :
    CC.doEvalExprlist ge (allocation m).1 (resultEnv header le original) before
      [address,updateExpr] [pointerTy,CC.tvolatile CC.tulong] =
      some [.Vptr (header.block 2) 0,.Vlong (updated original)] := by
  have ptr : (resultEnv header le original).get ___tp__12 = some (.Vptr (header.block 2) 0) := by
    simp +decide only [resultEnv,loadEnv,pointerEnv,CC.PTree.gso,CC.PTree.gss]
  have sh : (resultEnv header le original).get ___ts__12 = some (.Vint (24#32)) := by
    simpa +decide only [resultEnv,loadEnv,pointerEnv,CC.PTree.gso] using shift
  have tg : (resultEnv header le original).get ___a64_stw_tag__4 = some (.Vint (0#32)) := by
    simpa +decide only [resultEnv,loadEnv,pointerEnv,CC.PTree.gso] using tag
  have value : (resultEnv header le original).get ___tv__12 = some (.Vlong original) := CC.PTree.gss _ _ _
  simp only [CC.doEvalExprlist,address_value header _ before ptr,updateExpr,CC.doEvalExpr,sh,tg,value]
  rfl

theorem write {m before : CC.Mem} (header : Storage m) (original : BitVec 64)
    (writable : CC.Mem.validAccess before .Mint64 (header.block 2) 0 .Writable = true) :
    Nonempty (Store (before := before) header original) := by
  obtain ⟨after,stored⟩ : ∃ after,
      CC.Mem.store .Mint64 before (header.block 2) 0 (.Vlong (updated original)) = some after := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  have fresh := ((Arm64CiliumCallerMOVAllocation.storage m).1 _ _ (header.binding 2)).1
  exact ⟨⟨after,stored,CC.Mem.load_store_same stored,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩⟩

theorem bound_frame {m before : CC.Mem} {header : Storage m} {original : BitVec 64}
    (result : Store (before := before) header original)
    {id : CC.Ident} {ty : CC.Ty} {block : CC.Block}
    (binding : (allocation m).1.get id = some (block,ty)) (different : id ≠ ___a64_stack_tag) :
    ∀ c o,CC.Mem.load c result.after block o = CC.Mem.load c before block o :=
  result.otherBlocks block ((Arm64CiliumCallerMOVAllocation.storage m).2
    _ _ _ _ binding (header.binding 2) different)

theorem store_builtin {m before : CC.Mem} (header : Storage m) (le : CC.TempEnv)
    (original : BitVec 64) (result : Store (before := before) header original)
    (shift : le.get ___ts__12 = some (.Vint (24#32)))
    (tag : le.get ___a64_stw_tag__4 = some (.Vint (0#32))) (k : CC.Cont) :
    CC.Step2 ge (.State procedure store k (allocation m).1 (resultEnv header le original) before) CC.E0
      (.State procedure .Sskip k (allocation m).1 (resultEnv header le original) result.after) := by
  rw [store_source]
  apply CC.Step.builtin (vargs := [.Vptr (header.block 2) 0,.Vlong (updated original)]) (vres := .Vundef)
  · apply CC.doEvalExprlist_sound
    exact store_arguments header le before original shift tag
  · exact CC.VolatileStoreSem.intro _ _ _ _ _ _ _
      (.nonvol _ _ _ _ _ _ (Arm64CiliumCallerMOVMemoryWriterPayload.nonvolatile (header.block 2)) result.stored)

theorem copy_step {m : CC.Mem} (header : Storage m) (le : CC.TempEnv) (before : CC.Mem)
    (original : BitVec 64) (k : CC.Cont) :
    CC.doStep ge (.State procedure copy k (allocation m).1 (loadEnv header le original) before) =
      some (CC.E0,.State procedure .Sskip k (allocation m).1 (resultEnv header le original) before) := by
  simp only [copy_source,CC.doStep,CC.doEvalExpr,loadEnv,CC.PTree.gss] <;> rfl

/-- Execute the exact original pointer, volatile read, copy and volatile write.
The input word is a current memory resource, not inferred provider purity. -/
theorem advance {m before : CC.Mem} (header : Storage m) (le : CC.TempEnv)
    (original : BitVec 64)
    (writable : CC.Mem.validAccess before .Mint64 (header.block 2) 0 .Writable = true)
    (index : le.get ___ti__16 = some (.Vlong (3#64)))
    (shift : le.get ___ts__12 = some (.Vint (24#32)))
    (tag : le.get ___a64_stw_tag__4 = some (.Vint (0#32)))
    (read : CC.Mem.load .Mint64 before (header.block 2) 0 = some (.Vlong original)) (k : CC.Cont) :
    ∃ result : Store (before := before) header original,
      CC.Star (CC.Step2 ge) (.State procedure statement k (allocation m).1 le before)
        CC.E0 (.State procedure .Sskip k (allocation m).1 (resultEnv header le original) result.after) := by
  obtain ⟨result⟩ := write header original writable
  refine ⟨result,?_⟩
  rw [source]
  refine .step _ _ _ _ _ _ (CC.Step.seq _ _ _ _ _ _ _) ?_ rfl
  refine .step _ _ _ _ _ _ (CC.doStep_sound _ _ _ _ (pointer_step header le before index _)) ?_ rfl
  refine .step _ _ _ _ _ _ (CC.Step.skip_seq _ _ _ _ _ _) ?_ rfl
  refine .step _ _ _ _ _ _ (CC.Step.seq _ _ _ _ _ _ _) ?_ rfl
  refine .step _ _ _ _ _ _ (CC.Step.seq _ _ _ _ _ _ _) ?_ rfl
  refine .step _ _ _ _ _ _ (load_builtin header le original read _) ?_ rfl
  refine .step _ _ _ _ _ _ (CC.Step.skip_seq _ _ _ _ _ _) ?_ rfl
  refine .step _ _ _ _ _ _ (CC.doStep_sound _ _ _ _ (copy_step header le before original _)) ?_ rfl
  refine .step _ _ _ _ _ _ (CC.Step.skip_seq _ _ _ _ _ _) ?_ rfl
  exact .step _ _ _ _ _ _ (store_builtin header le original result shift tag k) (.refl _) rfl

/-- Frame the supplied current tag word through the SAME actual word24 store. -/
theorem current_read {m before : CC.Mem} {header : Storage m} {value original : BitVec 64}
    (word : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := before) header value)
    (read : CC.Mem.load .Mint64 before (header.block 2) 0 = some (.Vlong original)) :
    CC.Mem.load .Mint64 word.after (header.block 2) 0 = some (.Vlong original) :=
  (Arm64CiliumCallerMOVSTPWriterWord19.bound_frame word (header.binding 2)
    (by decide +kernel) .Mint64 0).trans read

/-- The actual tag RMW preserves word24 and the earlier STR word0. -/
theorem word_values {m before : CC.Mem} {header : Storage m} {value original : BitVec 64}
    (word : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := before) header value)
    (tags : Store (before := word.after) header original) :
    CC.Mem.load .Mint64 tags.after (header.block 0) 24 = some (.Vlong value) ∧
    CC.Mem.load .Mint64 tags.after (header.block 0) 0 = CC.Mem.load .Mint64 before (header.block 0) 0 :=
  ⟨(bound_frame tags (header.binding 0) (by decide +kernel) .Mint64 24).trans word.read,
    (bound_frame tags (header.binding 0) (by decide +kernel) .Mint64 0).trans
      (Arm64CiliumCallerMOVSTPWriterWord19.prior_word word)⟩

/-- The same second wordStore24 and tagStore preserve the first STP word16. -/
theorem word16_value {m before : CC.Mem} {header : Storage m} {value original : BitVec 64}
    (word : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := before) header value)
    (tags : Store (before := word.after) header original) :
    CC.Mem.load .Mint64 tags.after (header.block 0) 16 = CC.Mem.load .Mint64 before (header.block 0) 16 :=
  (bound_frame tags (header.binding 0) (by decide +kernel) .Mint64 16).trans
    (Arm64CiliumCallerMOVSTPWriterWord19.prior_word16 word)

/-- Original tag-loop preparation and both actual volatile builtins, followed
by the original loop exit. Scalar0 clears byte3 of the actual tag word. -/
theorem from_index {m before : CC.Mem} (header : Storage m) (le : CC.TempEnv)
    (original : BitVec 64)
    (writable : CC.Mem.validAccess before .Mint64 (header.block 2) 0 .Writable = true)
    (index : le.get ___a64_stw_tag_index__4 = some (.Vlong (24#64)))
    (tag : le.get ___a64_stw_tag__4 = some (.Vint (0#32)))
    (read : CC.Mem.load .Mint64 before (header.block 2) 0 = some (.Vlong original)) (k : CC.Cont) :
    ∃ result : Store (before := before) header original,
      CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerMOVSTPWriterTagIndex19.stage k (allocation m).1 le before)
        CC.E0 (.State procedure .Sskip k (allocation m).1
          (resultEnv header (Arm64CiliumCallerMOVSTPWriterTagIndex19.resultEnv le) original) result.after) := by
  have prepared := Arm64CiliumCallerMOVSTPWriterTagIndex19.execute (allocation m).1 le before index k
  have reached := Arm64CiliumCallerMOVSTPWriterTagIndex19.values le
  have reachedTag := (Arm64CiliumCallerMOVSTPWriterTagIndex19.temp_frame le ___a64_stw_tag__4
    (by decide +kernel) (by decide +kernel)).trans tag
  obtain ⟨result,written⟩ := advance header (Arm64CiliumCallerMOVSTPWriterTagIndex19.resultEnv le)
    original writable reached.1 reached.2 reachedTag read
    (Arm64CiliumCallerMOVSTPWriterTagIndex19.continuation k)
  have exit : CC.Star (CC.Step2 ge)
      (.State procedure .Sskip (Arm64CiliumCallerMOVSTPWriterTagIndex19.continuation k)
        (allocation m).1 (resultEnv header (Arm64CiliumCallerMOVSTPWriterTagIndex19.resultEnv le) original) result.after)
      CC.E0 (.State procedure .Sskip k (allocation m).1
        (resultEnv header (Arm64CiliumCallerMOVSTPWriterTagIndex19.resultEnv le) original) result.after) := by
    unfold Arm64CiliumCallerMOVSTPWriterTagIndex19.continuation
    refine .step _ _ _ _ _ _ (CC.Step.skip_or_continue_loop1 _ _ _ _ _ _ _ _ (Or.inl rfl)) ?_ rfl
    exact .step _ _ _ _ _ _ (CC.Step.break_loop2 _ _ _ _ _ _ _) (.refl _) rfl
  refine ⟨result,?_⟩
  simpa only [CC.Eapp,CC.E0,List.nil_append] using star_trans (star_trans prepared.sound written) exit

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPWriterTag19
