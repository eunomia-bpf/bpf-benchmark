import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVReaders
import KProgFormal.ClightRefinement.Arm64PointerWrite

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVWrite
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

theorem layout : Arm64PointerWrite.GprLayout ge := by
  refine ⟨?_,?_,?_,?_,?_,?_,?_,?_⟩
  all_goals run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

private theorem word_size : CC.sizeof ge.genv_cenv (.Tunion _arm64_sim_gpr CC.noattr) = 8 := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

/-- The actual caller's current header/tables/SP and allocation bindings.
Write rights are derived below from this SAME entry and current access map. -/
structure Resources (e : CC.Env) (m : CC.Mem) (entry sp table word tags tagCell : CC.Block)
    (oldSP : CC.Val) : Prop where
  header : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr)
  wordBinding : e.get ___a64_x19 = some (word,.Tunion _arm64_sim_gpr CC.noattr)
  tagBinding : e.get ___a64_x19_tag = some (tagCell,CC.tuchar)
  tagTable : e.get ___a64_tag_cells = some (tags,CC.tarray (CC.tptr CC.tuchar) 31)
  spPointer : CC.Mem.load .Mint64 m entry 40 = some (.Vptr sp 0)
  spRead : CC.Mem.load .Mint64 m sp 0 = some oldSP
  wordRoot : CC.Mem.load .Mint64 m entry 0 = some (.Vptr table 0)
  wordSlot : CC.Mem.load .Mint64 m table 152 = some (.Vptr word 0)
  tagRoot : CC.Mem.load .Mint64 m entry 8 = some (.Vptr tags 0)
  tagSlot : CC.Mem.load .Mint64 m tags 152 = some (.Vptr tagCell 0)

private theorem allocated {args : List CC.Val} {before heap : CC.Mem} {e : CC.Env} {le : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args before e le heap) :
    CC.AllocVariables ge.genv_cenv CC.emptyEnv before procedure.fn_vars e heap := by
  cases entered with
  | intro _ _ _ allocation _ => exact allocation

private theorem writable {args : List CC.Val} {before heap m : CC.Mem} {e : CC.Env} {le : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args before e le heap)
    (access : m.access = heap.access) (id : CC.Ident) (ty : CC.Ty) (b : CC.Block)
    (binding : e.get id = some (b,ty)) (chunk : CC.Chunk)
    (size : CC.sizeof ge.genv_cenv ty = CC.sizeChunk chunk)
    (align : (0 % CC.alignChunk chunk == 0) = true) :
    CC.Mem.validAccess m chunk b 0 .Writable = true := by
  have range := ((allocated_local_storage (allocated entered)).1 _ _ binding).2.2
  rw [size] at range
  simp only [CC.Mem.validAccess,Bool.and_eq_true]
  refine ⟨?_,align⟩
  apply CC.Mem.rangePerm_intro
  intro o lo hi
  have permission := CC.Mem.perm_implies
    (CC.Mem.rangePerm_perm _ _ _ _ _ _ range o lo (by simpa only [Int.zero_add] using hi))
    (by decide : CC.permOrder .Freeable .Writable = true)
  simpa only [CC.Mem.perm,access] using permission

structure Effect (initial m after : CC.Mem) (e : CC.Env) (word tagCell ctx : CC.Block)
    (ofs : CC.Integers.Ptrofs) : Prop where
  stores : ∃ middle, CC.Mem.store .Mint64 m word 0 (.Vptr ctx ofs) = some middle ∧
    CC.Mem.store .Mint8unsigned middle tagCell 0 (.Vint 1) = some after
  word : CC.Mem.load .Mint64 after word 0 = some (.Vptr ctx ofs)
  tag : CC.Mem.load .Mint8unsigned after tagCell 0 = some (.Vint 1)
  other : ∀ id ty b, e.get id = some (b,ty) → id ≠ ___a64_x19 → id ≠ ___a64_x19_tag →
    ∀ chunk offset, CC.Mem.load chunk after b offset = CC.Mem.load chunk m b offset
  caller : FrameBelow initial.nextblock m after
  access : after.access = m.access
  frontier : after.nextblock = m.nextblock

/-- Derive the actual stores from CURRENT permissions and SAME allocation,
then execute the original writer in the actual three-unit environment. -/
theorem write {args : List CC.Val} {initial heap m : CC.Mem} {e : CC.Env} {le : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e le heap)
    (access : m.access = heap.access) (entry sp table word tags tagCell ctx : CC.Block)
    (oldSP : CC.Val) (ofs : CC.Integers.Ptrofs)
    (resources : Resources e m entry sp table word tags tagCell oldSP)
    (k : CC.Cont) (valid : CC.isCallCont k = true) :
    ∃ after, Effect initial m after e word tagCell ctx ofs ∧
      InternalRun ge 53 (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write_pointer)
        [.Vptr entry 0,.Vlong 19,.Vptr ctx ofs,.Vint 1] k m) (.Returnstate .Vundef k after) := by
  have rights := writable entered access _ _ word resources.wordBinding .Mint64 word_size (by decide)
  obtain ⟨middle,wordStore⟩ : ∃ middle, CC.Mem.store .Mint64 m word 0 (.Vptr ctx ofs) = some middle := by
    simp only [CC.Mem.store,rights,ite_true]
    exact ⟨_,rfl⟩
  have tagRights := writable entered ((CC.Mem.store_access wordStore).trans access)
    _ _ tagCell resources.tagBinding .Mint8unsigned rfl (by decide)
  obtain ⟨after,tagStore⟩ : ∃ after, CC.Mem.store .Mint8unsigned middle tagCell 0 (.Vint 1) = some after := by
    simp only [CC.Mem.store,tagRights,ite_true]
    exact ⟨_,rfl⟩
  have distinct := (allocated_local_storage (allocated entered)).2
  have headerOther := distinct _ _ _ _ resources.wordBinding resources.header (by decide)
  have tableOther := distinct _ _ _ _ resources.wordBinding resources.tagTable (by decide)
  have tagOther := distinct _ _ _ _ resources.wordBinding resources.tagBinding (by decide)
  have tagRoot := (CC.Mem.load_store_other wordStore CC.Mptr entry 8 (.inl (Ne.symm headerOther))).trans resources.tagRoot
  have tagSlot := (CC.Mem.load_store_other wordStore CC.Mptr tags 152 (.inl (Ne.symm tableOther))).trans resources.tagSlot
  have run := Arm64PointerWrite.execute_value_stores_loaded_layout ge layout k valid m middle after
    entry sp table word tags tagCell oldSP 19 (.Vptr ctx ofs) 1 resources.spPointer resources.spRead
    resources.wordRoot resources.wordSlot tagRoot tagSlot (fun _ => rfl) wordStore tagStore
  have tagResult : CC.Val.loadResult .Mint8unsigned (.Vint 1) = .Vint 1 := by decide
  refine ⟨after,⟨⟨middle,wordStore,tagStore⟩,?_,?_,?_,?_,?_,?_⟩,run⟩
  · exact (CC.Mem.load_store_other tagStore .Mint64 word 0 (.inl tagOther)).trans (CC.Mem.load_store_same wordStore)
  · simpa only [tagResult] using CC.Mem.load_store_same tagStore
  · intro id ty b binding notWord notTag chunk offset
    exact (CC.Mem.load_store_other tagStore chunk b offset
      (.inl (distinct _ _ _ _ binding resources.tagBinding notTag))).trans
      (CC.Mem.load_store_other wordStore chunk b offset
        (.inl (distinct _ _ _ _ binding resources.wordBinding notWord)))
  · exact (FrameBelow.store ((allocated_local_storage (allocated entered)).1 _ _ resources.wordBinding).1 wordStore).trans
      (FrameBelow.store ((allocated_local_storage (allocated entered)).1 _ _ resources.tagBinding).1 tagStore)
  · exact (CC.Mem.store_access tagStore).trans (CC.Mem.store_access wordStore)
  · exact (CC.Mem.store_nextblock tagStore).trans (CC.Mem.store_nextblock wordStore)

private theorem finish (world : CC.CGenv) (m : CC.Mem) (e : CC.Env) (le : CC.TempEnv)
    (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (k : CC.Cont) :
    InternalRun world 3 (.Returnstate .Vundef (Arm64CiliumCallerMOVReaders.continuation e le ctx ofs k) m)
      (.State procedure .Sskip k e (Arm64CiliumCallerMOVReaders.temps le ctx ofs) m) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))

/-- The original MOV loop uses SAME current R0 readers, actual writer and
original saved continuation. Both stores and every other actual local frame
are conclusions; no post-register or successful-writer outcome is supplied. -/
theorem execute {args : List CC.Val} {initial heap m : CC.Mem} {e : CC.Env} {entryTemps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e entryTemps heap)
    (access : m.access = heap.access) (entry sp table word tags tagCell ctx r0Cell r0Tag : CC.Block)
    (oldSP : CC.Val) (ofs : CC.Integers.Ptrofs)
    (resources : Resources e m entry sp table word tags tagCell oldSP)
    (reads : Arm64CiliumCallerMOVReaders.Reads m entry table r0Cell tags r0Tag ctx ofs)
    (addresses : Arm64Registers.PointerOrigins) (raw : BitVec 64)
    (represented : Arm64Registers.ValueRep addresses (.Vptr ctx ofs) raw)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ after, Effect initial m after e word tagCell ctx ofs ∧
      InternalRun ge 166 (.State procedure Arm64CiliumCallerMOVPrefix.loop k e le m)
        (.State procedure .Sskip k e (Arm64CiliumCallerMOVReaders.temps le ctx ofs) after) := by
  obtain ⟨after,effect,writer⟩ := write entered access entry sp table word tags tagCell ctx oldSP ofs resources
    (Arm64CiliumCallerMOVReaders.continuation e le ctx ofs k) rfl
  have readers := Arm64CiliumCallerMOVReaders.invoke entered m entry table r0Cell tags r0Tag ctx ofs reads
    addresses raw represented resources.header le k
  exact ⟨after,effect,(readers.trans writer).trans (finish ge after e le ctx ofs k)⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVWrite
