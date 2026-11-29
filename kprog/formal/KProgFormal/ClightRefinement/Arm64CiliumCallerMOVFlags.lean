import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVInitializers
import KProgFormal.ClightRefinement.Arm64CiliumCallerFlagSequence

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVFlags
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerFlags (declaration stage continuation Store)
open Arm64CiliumCallerFlagSequence (Initialized atSource next_source nextTemps finalTemps)
open Arm64Producer (flagWord)

structure Resources (m : CC.Mem) (i : Fin 4) where
  block : CC.Block
  binding : (allocation m).1.get (declaration i).name = some (block,CC.tuchar)

theorem resources (m : CC.Mem) (i : Fin 4) : Nonempty (Resources m i) := by
  have names : CC.listNorepet (CC.varNames procedure.fn_vars) := by
    cases Arm64CiliumCallerMOVAllocation.entry_valid m .Vundef with
    | intro hn _ _ _ _ => exact hn
  obtain ⟨block,binding⟩ := allocated_local_binding (Arm64CiliumCallerMOVAllocation.allocated m) names
    (Arm64CiliumCallerFlags.declared i)
  exact ⟨⟨block,binding⟩⟩

/-- The exact low-bit/unsigned-byte cast is stored on the ACTUAL supplied
heap using its local write permission, without a provider frame premise. -/
theorem store {m supplied : CC.Mem} {i : Fin 4} (resource : Resources m i) (value : BitVec 64)
    (writable : CC.Mem.validAccess supplied .Mint8unsigned resource.block 0 .Writable = true) :
    Nonempty (Store m supplied i value) := by
  obtain ⟨after,stored⟩ : ∃ after,CC.Mem.store .Mint8unsigned supplied resource.block 0
      (.Vint (flagWord value)) = some after := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  have read : CC.Mem.load .Mint8unsigned after resource.block 0 = some (.Vint (flagWord value)) := by
    have loaded := CC.Mem.load_store_same stored
    rcases Arm64Producer.flag_word_bit value with zero | one <;>
      simpa [CC.Val.loadResult,CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext, *] using loaded
  have fresh := ((Arm64CiliumCallerMOVAllocation.storage m).1 _ _ resource.binding).1
  exact ⟨⟨resource.block,after,resource.binding,stored,read,Arm64Producer.flag_word_bit value,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩⟩

theorem call_ready {m before : CC.Mem} (i : Fin 4) (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 3 (.State procedure (stage i) k (allocation m).1 le before)
      (.Callstate Arm64OriginCache.inputFunction [.Vint (6#32)] (continuation (m := m) i le k) before) := by
  obtain ⟨block,symbol,function⟩ := Arm64CiliumCallerMOVGPR.callee_lookup
  have hidden := Arm64CiliumCallerMOVAllocation.unshadowed m Arm64Entry._native_lab_entry_input
    (by decide +kernel : Arm64Entry._native_lab_entry_input ∉ CC.varNames procedure.fn_vars)
  have run := Arm64Producer.flag_call_body ge procedure (allocation m).1 block ⟨symbol,function⟩
    (declaration i) before le k hidden
  rw [Arm64CiliumCallerFlags.source]
  exact internalRun_of_steps run.2 run.1

theorem writeback {m supplied : CC.Mem} {i : Fin 4} (resource : Resources m i) (value : BitVec 64)
    (writable : CC.Mem.validAccess supplied .Mint8unsigned resource.block 0 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Store m supplied i value,
      InternalRun ge 4 (.Returnstate (.Vlong value) (continuation (m := m) i le k) supplied)
        (.State procedure (declaration i).rest k (allocation m).1 (le.set (declaration i).inputTemp (.Vlong value)) writes.after) := by
  obtain ⟨writes⟩ := store resource value writable
  have run := Arm64Producer.flag_return_body ge procedure (allocation m).1 (declaration i)
    supplied writes.after le k value writes.block writes.binding writes.stored
  exact ⟨writes,internalRun_of_steps run.2 run.1⟩

theorem input_returns {m before supplied : CC.Mem} {i : Fin 4} (resource : Resources m i)
    (value : BitVec 64) (trace : CC.Trace)
    (provider : CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv [.Vint (6#32)]
      before trace (.Vlong value) supplied)
    (writable : CC.Mem.validAccess supplied .Mint8unsigned resource.block 0 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Store m supplied i value,
      CC.Star (CC.Step2 ge) (.State procedure (stage i) k (allocation m).1 le before) trace
        (.State procedure (declaration i).rest k (allocation m).1 (le.set (declaration i).inputTemp (.Vlong value)) writes.after) := by
  obtain ⟨writes,suffix⟩ := writeback resource value writable le k
  have externalStep : CC.Star (CC.Step2 ge)
      (.Callstate Arm64OriginCache.inputFunction [.Vint (6#32)] (continuation (m := m) i le k) before)
      trace (.Returnstate (.Vlong value) (continuation (m := m) i le k) supplied) :=
    .step _ _ _ _ _ _ (.external_function _ _ _ _ _ _ _ _ _ _ provider) (.refl _)
      (by simp [CC.E0,CC.Eapp])
  refine ⟨writes,?_⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using
    star_trans (call_ready (m := m) i le k).sound (star_trans externalStep suffix.sound)

/-- Only actual outcome/store data; the source run is proved below. -/
inductive Visit (m : CC.Mem) (inputs : Fin 4 → BitVec 64) : Nat → CC.Mem → CC.Trace → CC.Mem → Type where
  | input (i : Fin 4) (before supplied : CC.Mem) (trace : CC.Trace)
      (provider : CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv [.Vint (6#32)]
        before trace (.Vlong (inputs i)) supplied) (writes : Store m supplied i (inputs i)) :
      Visit m inputs i.val before trace writes.after

theorem input_visit {m before supplied : CC.Mem} (inputs : Fin 4 → BitVec 64) (i : Fin 4)
    (resource : Resources m i) (trace : CC.Trace)
    (provider : CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv [.Vint (6#32)]
      before trace (.Vlong (inputs i)) supplied)
    (writable : CC.Mem.validAccess supplied .Mint8unsigned resource.block 0 .Writable = true) :
    ∃ writes : Store m supplied i (inputs i),Nonempty (Visit m inputs i.val before trace writes.after) := by
  obtain ⟨writes⟩ := store resource (inputs i) writable
  exact ⟨writes,⟨.input i before supplied trace provider writes⟩⟩

theorem visit_run {m : CC.Mem} {inputs : Fin 4 → BitVec 64} {n : Nat}
    {before after : CC.Mem} {trace : CC.Trace} (visit : Visit m inputs n before trace after)
    (le : CC.TempEnv) (k : CC.Cont) :
    CC.Star (CC.Step2 ge) (.State procedure (atSource n) k (allocation m).1 le before) trace
      (.State procedure (atSource (n+1)) k (allocation m).1 (nextTemps inputs n le) after) := by
  cases visit with
  | input i before supplied trace provider writes =>
    have suffix := Arm64Producer.flag_return_body ge procedure (allocation m).1 (declaration i)
      supplied writes.after le k (inputs i) writes.block writes.binding writes.stored
    have externalStep : CC.Star (CC.Step2 ge)
        (.Callstate Arm64OriginCache.inputFunction [.Vint (6#32)] (continuation (m := m) i le k) before)
        trace (.Returnstate (.Vlong (inputs i)) (continuation (m := m) i le k) supplied) :=
      .step _ _ _ _ _ _ (.external_function _ _ _ _ _ _ _ _ _ _ provider) (.refl _)
        (by simp [CC.E0,CC.Eapp])
    have real := star_trans (call_ready (m := m) (before := before) i le k).sound
      (star_trans externalStep (internalRun_of_steps suffix.2 suffix.1).sound)
    have start : atSource i.val = stage i :=
      (show atSource i.val = stage ⟨i.val,i.isLt⟩ from dite_eq_left i.isLt).trans (congrArg stage (Fin.ext rfl))
    have finish : (declaration i).rest = atSource (i.val+1) := next_source i
    have temps : nextTemps inputs i.val le = le.set (declaration i).inputTemp (.Vlong (inputs i)) :=
      (show nextTemps inputs i.val le = le.set (declaration ⟨i.val,i.isLt⟩).inputTemp
        (.Vlong (inputs ⟨i.val,i.isLt⟩)) from dite_eq_left i.isLt).trans
        (congrArg (fun j : Fin 4 => le.set (declaration j).inputTemp (.Vlong (inputs j))) (Fin.ext rfl))
    rw [start,← finish,temps]
    simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using real

inductive Chain (m : CC.Mem) (inputs : Fin 4 → BitVec 64) : Nat → Nat → CC.Mem → CC.Trace → CC.Mem → Type where
  | nil (n : Nat) (heap : CC.Mem) : Chain m inputs n 0 heap CC.E0 heap
  | cons {n count : Nat} {before middle after : CC.Mem} {t u : CC.Trace}
      (visit : Visit m inputs n before t middle) (rest : Chain m inputs (n+1) count middle u after) :
      Chain m inputs n (count+1) before (CC.Eapp t u) after

theorem chain_run {m : CC.Mem} {inputs : Fin 4 → BitVec 64} {n count : Nat}
    {before after : CC.Mem} {trace : CC.Trace} (chain : Chain m inputs n count before trace after) :
    ∀ (le : CC.TempEnv) (k : CC.Cont),
    CC.Star (CC.Step2 ge) (.State procedure (atSource n) k (allocation m).1 le before) trace
      (.State procedure (atSource (n+count)) k (allocation m).1 (finalTemps inputs n count le) after) := by
  induction chain with
  | nil n heap => intro le k;exact .refl _
  | @cons n count before middle after t u visit rest ih =>
    intro le k
    have full := star_trans (visit_run visit le k) (ih (nextTemps inputs n le) k)
    simpa only [finalTemps,Nat.add_assoc,Nat.add_comm 1 count] using full

def Visit.Observed {m : CC.Mem} {inputs : Fin 4 → BitVec 64} {n : Nat}
    {before after : CC.Mem} {trace : CC.Trace} : Visit m inputs n before trace after → Prop
  | .input i _ supplied _ _ _ => Initialized m supplied inputs i.val

def Chain.Observed {m : CC.Mem} {inputs : Fin 4 → BitVec 64} {n count : Nat}
    {before after : CC.Mem} {trace : CC.Trace} : Chain m inputs n count before trace after → Prop
  | .nil _ _ => True
  | .cons visit rest => visit.Observed ∧ rest.Observed

private theorem visit_initialized {m : CC.Mem} {inputs : Fin 4 → BitVec 64} {n : Nat}
    {before after : CC.Mem} {trace : CC.Trace} (visit : Visit m inputs n before trace after)
    (observed : visit.Observed) : Initialized m after inputs (n+1) := by
  cases visit with
  | input i before supplied trace provider writes =>
    exact Arm64CiliumCallerFlagSequence.stored_prefix writes observed

theorem chain_initialized {m : CC.Mem} {inputs : Fin 4 → BitVec 64} {n count : Nat}
    {before after : CC.Mem} {trace : CC.Trace} (chain : Chain m inputs n count before trace after) :
    Initialized m before inputs n → chain.Observed → Initialized m after inputs (n+count) := by
  induction chain with
  | nil n heap => intro old _;exact old
  | @cons n count before middle after t u visit rest ih =>
    intro old observed
    have result := ih (visit_initialized visit observed.1) observed.2
    simpa only [Nat.add_assoc,Nat.add_comm 1 count] using result

private theorem first_source : atSource 0 = Arm64CiliumCallerInitializers.afterTables :=
  (show atSource 0 = stage (0 : Fin 4) from
    (show atSource 0 = stage ⟨0,by decide⟩ from dite_eq_left (by decide : 0 < 4)).trans
      (congrArg stage (by decide +kernel : (⟨0,by decide⟩ : Fin 4) = 0))).trans Arm64CiliumCallerFlags.first_source
private theorem last_source : atSource 4 = Arm64CiliumCallerFlags.after := dite_eq_right (by decide : ¬4 < 4)

/-- All four original declarations end before the original LR-placeholder
assignment; its actual source statement remains the following frontier. -/
theorem whole {m : CC.Mem} {inputs : Fin 4 → BitVec 64} {before after : CC.Mem} {trace : CC.Trace}
    (chain : Chain m inputs 0 4 before trace after) (le : CC.TempEnv) (k : CC.Cont) :
    CC.Star (CC.Step2 ge) (.State procedure Arm64CiliumCallerInitializers.afterTables k (allocation m).1 le before) trace
      (.State procedure Arm64CiliumCallerFlags.after k (allocation m).1 (finalTemps inputs 0 4 le) after) := by
  have run := chain_run chain le k
  rw [first_source,last_source] at run
  exact run

/-- Retain the SAME current-world initializer step, extending its table view
only with an explicit justified equality of the actual table observations. -/
def table_frame {m before after : CC.Mem} {tags : Bool} {table : Arm64CiliumCallerTables.Table tags m}
    {cell : Arm64CiliumCallerTables.Cell tags m}
    (entry : Arm64CiliumCallerMOVInitializers.Initialized tags m before table cell)
    (frame : ∀ c o,CC.Mem.load c after table.block o = CC.Mem.load c before table.block o) :
    Arm64CiliumCallerMOVInitializers.Initialized tags m after table cell :=
  {entry with frame := fun c o => (frame c o).trans (entry.frame c o)}

/-- The actual table suffix feeds the finite four-flag chain on the SAME
heap and temporaries; source execution assumes no provider preservation. -/
theorem after_tables {m before beforeTables : CC.Mem} {inputs : Fin 30 → BitVec 64} {traceGPR : CC.Trace}
    (gprs : Arm64CiliumCallerMOVGPRSequence.Chain m inputs 0 31 before traceGPR beforeTables)
    (words : Arm64CiliumCallerTables.Table false m) (tags : Arm64CiliumCallerTables.Table true m)
    (wordCells : Arm64CiliumCallerInitializers.Cells false m) (tagCells : Arm64CiliumCallerInitializers.Cells true m)
    (wordRights : ∀ i : Fin 31,CC.Mem.validAccess beforeTables .Mint64 words.block (8*(i.val : Int)) .Writable = true)
    (tagRights : ∀ i : Fin 31,CC.Mem.validAccess beforeTables .Mint64 tags.block (8*(i.val : Int)) .Writable = true)
    (flagInputs : Fin 4 → BitVec 64) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ beforeFlags,
      CC.Star (CC.Step2 ge) (.State procedure Arm64CiliumCallerDefaults.after k (allocation m).1 le before) traceGPR
        (.State procedure Arm64CiliumCallerInitializers.afterTables k (allocation m).1
          (Arm64CiliumCallerGPRSequence.finalTemps inputs 0 31 le) beforeFlags) ∧
      Nonempty (Arm64CiliumCallerMOVInitializers.Initialized false m beforeFlags words (Arm64CiliumCallerInitializers.lastCell false wordCells)) ∧
      Nonempty (Arm64CiliumCallerMOVInitializers.Initialized true m beforeFlags tags (Arm64CiliumCallerInitializers.lastCell true tagCells)) ∧
      ∀ (after : CC.Mem) (traceFlags : CC.Trace) (flags : Chain m flagInputs 0 4 beforeFlags traceFlags after),
      CC.Star (CC.Step2 ge) (.State procedure Arm64CiliumCallerDefaults.after k (allocation m).1 le before)
        (CC.Eapp traceGPR traceFlags)
        (.State procedure Arm64CiliumCallerFlags.after k (allocation m).1
          (finalTemps flagInputs 0 4 (Arm64CiliumCallerGPRSequence.finalTemps inputs 0 31 le)) after) ∧
      (flags.Observed → Initialized m after flagInputs 4) := by
  obtain ⟨beforeFlags,run,wordReads,tagReads,wordEntry,tagEntry,blocks,frame,access,frontier⟩ :=
    Arm64CiliumCallerMOVInitializers.from_chain gprs words tags wordCells tagCells wordRights tagRights le k
  refine ⟨beforeFlags,run,wordEntry,tagEntry,?_⟩
  intro after traceFlags flags
  refine ⟨star_trans run (whole flags _ k),?_⟩
  intro observed
  have empty : Initialized m beforeFlags flagInputs 0 := by intro i below;omega
  exact chain_initialized flags empty observed

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVFlags
