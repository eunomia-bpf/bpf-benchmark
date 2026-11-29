import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVAllocation
import KProgFormal.ClightRefinement.Arm64CiliumCallerGPRMemory

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVGPR
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerGPRSource (declaration stage continuation inputIndex)
open Arm64CiliumCallerGPRMemory (Stores)

theorem layout : Arm64Producer.GprLayout ge := by
  unfold Arm64Producer.GprLayout
  decide +kernel

private theorem resolved :
    (CC.Genv.findSymbol ge.genv_genv Arm64Entry._native_lab_entry_input).bind
      (CC.Genv.findFunctPtr ge.genv_genv) = some Arm64OriginCache.inputFunction := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

theorem callee_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv Arm64Entry._native_lab_entry_input = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some Arm64OriginCache.inputFunction :=
  Option.bind_eq_some_iff.mp resolved

structure Resources (m : CC.Mem) (i : Fin 31) where
  wordBlock : CC.Block
  tagBlock : CC.Block
  wordBinding : (allocation m).1.get (declaration i).word =
    some (wordBlock,.Tunion Arm64Entry._arm64_sim_gpr CC.noattr)
  tagBinding : (allocation m).1.get (declaration i).tag = some (tagBlock,CC.tuchar)

/-- Actual declaration bindings come from the current795-local allocator,
independently of any input callback's supplied heap. -/
theorem resources (m : CC.Mem) (i : Fin 31) : Nonempty (Resources m i) := by
  have names : CC.listNorepet (CC.varNames procedure.fn_vars) := by
    cases Arm64CiliumCallerMOVAllocation.entry_valid m .Vundef with
    | intro hn _ _ _ _ => exact hn
  have wordDeclared : ∀ j : Fin 31,
      ((declaration j).word,.Tunion Arm64Entry._arm64_sim_gpr CC.noattr) ∈ procedure.fn_vars := by decide +kernel
  have tagDeclared : ∀ j : Fin 31,((declaration j).tag,CC.tuchar) ∈ procedure.fn_vars := by decide +kernel
  obtain ⟨word,wb⟩ := allocated_local_binding (Arm64CiliumCallerMOVAllocation.allocated m) names (wordDeclared i)
  obtain ⟨tag,tb⟩ := allocated_local_binding (Arm64CiliumCallerMOVAllocation.allocated m) names (tagDeclared i)
  exact ⟨⟨word,tag,wb,tb⟩⟩

/-- Derive the same actual two-store record from ONLY the supplied heap's
local word/tag write permissions, retaining its arbitrary other effects. -/
theorem stores {m supplied : CC.Mem} {i : Fin 31} (resource : Resources m i) (value : BitVec 64)
    (wordWritable : CC.Mem.validAccess supplied .Mint64 resource.wordBlock 0 .Writable = true)
    (tagWritable : CC.Mem.validAccess supplied .Mint8unsigned resource.tagBlock 0 .Writable = true) :
    Nonempty (Stores m supplied i value) := by
  obtain ⟨middle,wordStore⟩ : ∃ middle,
      CC.Mem.store .Mint64 supplied resource.wordBlock 0 (.Vlong value) = some middle := by
    simp only [CC.Mem.store,wordWritable,ite_true]
    exact ⟨_,rfl⟩
  have currentTag := (CC.Mem.validAccess_store_eq wordStore .Mint8unsigned resource.tagBlock 0 .Writable).trans tagWritable
  obtain ⟨after,tagStore⟩ : ∃ after,
      CC.Mem.store .Mint8unsigned middle resource.tagBlock 0 (.Vint (0#32)) = some after := by
    simp only [CC.Mem.store,currentTag,ite_true]
    exact ⟨_,rfl⟩
  have distinctNames : ∀ j : Fin 31,(declaration j).word ≠ (declaration j).tag := by decide +kernel
  have separate := (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _
    resource.wordBinding resource.tagBinding (distinctNames i)
  have wordFresh := ((Arm64CiliumCallerMOVAllocation.storage m).1 _ _ resource.wordBinding).1
  have tagFresh := ((Arm64CiliumCallerMOVAllocation.storage m).1 _ _ resource.tagBinding).1
  refine ⟨⟨resource.wordBlock,resource.tagBlock,middle,after,resource.wordBinding,resource.tagBinding,wordStore,tagStore,
    (CC.Mem.load_store_other tagStore .Mint64 resource.wordBlock 0 (.inl separate)).trans
      (CC.Mem.load_store_same wordStore),CC.Mem.load_store_same tagStore,?_,
    (FrameBelow.store wordFresh wordStore).trans (FrameBelow.store tagFresh tagStore),
    (CC.Mem.store_access tagStore).trans (CC.Mem.store_access wordStore),
    (CC.Mem.store_nextblock tagStore).trans (CC.Mem.store_nextblock wordStore)⟩⟩
  intro id ty b binding notWord notTag c o
  have wordDifferent := (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _ binding resource.wordBinding notWord
  have tagDifferent := (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _ binding resource.tagBinding notTag
  exact (CC.Mem.load_store_other tagStore c b o (.inl tagDifferent)).trans
    (CC.Mem.load_store_other wordStore c b o (.inl wordDifferent))

/-- The mature declaration proof executes the five original call steps
against the actual current symbol lookup and current local environment. -/
theorem call_ready {m before : CC.Mem} (i : Fin 30) (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 5 (.State procedure (stage (inputIndex i)) k (allocation m).1 le before)
      (.Callstate Arm64OriginCache.inputFunction [.Vint (6#32)]
        (continuation (m := m) (inputIndex i) le k) before) := by
  obtain ⟨block,symbol,function⟩ := callee_lookup
  have hidden := Arm64CiliumCallerMOVAllocation.unshadowed m Arm64Entry._native_lab_entry_input
    (by decide +kernel : Arm64Entry._native_lab_entry_input ∉ CC.varNames procedure.fn_vars)
  have different : CC.Integers.Int.eq (declaration (inputIndex i)).index (30#32) = false := by
    rw [Arm64CiliumCallerGPRSource.branches]
    exact beq_eq_false_iff_ne.mpr (Nat.ne_of_lt i.isLt)
  rw [Arm64CiliumCallerGPRSource.source]
  have run := Arm64Producer.declaration_call_body ge procedure (allocation m).1 block ⟨symbol,function⟩
    (declaration (inputIndex i)) before le k hidden different
  exact internalRun_of_steps run.2 run.1

theorem writeback {m supplied : CC.Mem} {i : Fin 31} (resource : Resources m i) (value : BitVec 64)
    (wordWritable : CC.Mem.validAccess supplied .Mint64 resource.wordBlock 0 .Writable = true)
    (tagWritable : CC.Mem.validAccess supplied .Mint8unsigned resource.tagBlock 0 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Stores m supplied i value,
      InternalRun ge 9 (.Returnstate (.Vlong value) (continuation (m := m) i le k) supplied)
        (.State procedure (declaration i).rest k (allocation m).1 ((declaration i).temps le value) writes.after) := by
  obtain ⟨writes⟩ := stores resource value wordWritable tagWritable
  have run := Arm64Producer.declaration_return_body_stored ge procedure (allocation m).1 layout
    (declaration i) supplied writes.middle writes.after le k value writes.wordBlock writes.tagBlock
    writes.storedWord writes.storedTag writes.wordBinding writes.tagBinding
  exact ⟨writes,internalRun_of_steps run.2 run.1⟩

/-- The actual source R30 declaration stores literal0; this does not claim
that the native link register, later materialized separately, equals0. -/
theorem literal_zero {m before : CC.Mem} (resource : Resources m 30)
    (wordWritable : CC.Mem.validAccess before .Mint64 resource.wordBlock 0 .Writable = true)
    (tagWritable : CC.Mem.validAccess before .Mint8unsigned resource.tagBlock 0 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Stores m before 30 (0#64),
      InternalRun ge 10 (.State procedure (stage 30) k (allocation m).1 le before)
        (.State procedure Arm64CiliumCallerGPRSource.after k (allocation m).1
          (le.set (declaration 30).resultTemp (.Vlong (0#64))) writes.after) := by
  obtain ⟨writes⟩ := stores resource (0#64) wordWritable tagWritable
  have same : CC.Integers.Int.eq (declaration 30).index (30#32) = true := by
    rw [Arm64CiliumCallerGPRSource.branches]
    rfl
  have run := Arm64Producer.declaration_zero_body_stored ge procedure (allocation m).1 layout
    (declaration 30) before writes.middle writes.after le k same writes.wordBlock writes.tagBlock
    writes.storedWord writes.storedTag writes.wordBinding writes.tagBinding
  refine ⟨writes,?_⟩
  rw [Arm64CiliumCallerGPRSource.source]
  exact internalRun_of_steps run.2 run.1

/-- Quantify actual current provider outcomes and compose the same call,
trace, supplied heap and derived local stores without provider purity. -/
theorem input_returns {m before supplied : CC.Mem} (i : Fin 30) (resource : Resources m (inputIndex i))
    (value : BitVec 64) (trace : CC.Trace)
    (provider : CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv
      [.Vint (6#32)] before trace (.Vlong value) supplied)
    (wordWritable : CC.Mem.validAccess supplied .Mint64 resource.wordBlock 0 .Writable = true)
    (tagWritable : CC.Mem.validAccess supplied .Mint8unsigned resource.tagBlock 0 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Stores m supplied (inputIndex i) value,
      CC.Star (CC.Step2 ge) (.State procedure (stage (inputIndex i)) k (allocation m).1 le before) trace
        (.State procedure (declaration (inputIndex i)).rest k (allocation m).1
          ((declaration (inputIndex i)).temps le value) writes.after) := by
  obtain ⟨writes,suffix⟩ := writeback resource value wordWritable tagWritable le k
  have externalStep : CC.Star (CC.Step2 ge)
      (.Callstate Arm64OriginCache.inputFunction [.Vint (6#32)] (continuation (m := m) (inputIndex i) le k) before)
      trace (.Returnstate (.Vlong value) (continuation (m := m) (inputIndex i) le k) supplied) :=
    .step _ _ _ _ _ _ (.external_function _ _ _ _ _ _ _ _ _ _ provider) (.refl _)
      (by simp [CC.E0,CC.Eapp])
  refine ⟨writes,?_⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using
    star_trans (call_ready i le k).sound (star_trans externalStep suffix.sound)

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVGPR
