import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVGPRFrames
import KProgFormal.ClightRefinement.Arm64CiliumCallerGPRSequence

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVGPRSequence
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerGPRSource (declaration stage continuation inputIndex)
open Arm64CiliumCallerGPRMemory (Stores)
open Arm64CiliumCallerGPRFrames (Initialized value)
open Arm64CiliumCallerGPRSequence (atSource next_source nextTemps finalTemps)

/-- Finite actual outcome/store data. Each after heap is certified by the
original store equations. No source execution or provider availability is a field. -/
inductive Visit (m : CC.Mem) (inputs : Fin 30 → BitVec 64) : Nat → CC.Mem → CC.Trace → CC.Mem → Type where
  | input (i : Fin 30) (before supplied : CC.Mem) (trace : CC.Trace)
      (provider : CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv [.Vint (6#32)]
        before trace (.Vlong (value inputs (inputIndex i))) supplied)
      (writes : Stores m supplied (inputIndex i) (value inputs (inputIndex i))) :
      Visit m inputs i.val before trace writes.after
  | zero (before : CC.Mem) (writes : Stores m before 30 (0#64)) :
      Visit m inputs 30 before CC.E0 writes.after

/-- Current local rights construct input visit data from the same actual
provider outcome; no successful source-step premise is needed. -/
theorem input_visit {m before supplied : CC.Mem} (inputs : Fin 30 → BitVec 64) (i : Fin 30)
    (resource : Arm64CiliumCallerMOVGPR.Resources m (inputIndex i)) (trace : CC.Trace)
    (provider : CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv [.Vint (6#32)]
      before trace (.Vlong (value inputs (inputIndex i))) supplied)
    (wordWritable : CC.Mem.validAccess supplied .Mint64 resource.wordBlock 0 .Writable = true)
    (tagWritable : CC.Mem.validAccess supplied .Mint8unsigned resource.tagBlock 0 .Writable = true) :
    ∃ writes : Stores m supplied (inputIndex i) (value inputs (inputIndex i)),
      Nonempty (Visit m inputs i.val before trace writes.after) := by
  obtain ⟨writes⟩ := Arm64CiliumCallerMOVGPR.stores resource (value inputs (inputIndex i)) wordWritable tagWritable
  exact ⟨writes,⟨.input i before supplied trace provider writes⟩⟩

theorem zero_visit {m before : CC.Mem} (inputs : Fin 30 → BitVec 64)
    (resource : Arm64CiliumCallerMOVGPR.Resources m 30)
    (wordWritable : CC.Mem.validAccess before .Mint64 resource.wordBlock 0 .Writable = true)
    (tagWritable : CC.Mem.validAccess before .Mint8unsigned resource.tagBlock 0 .Writable = true) :
    ∃ writes : Stores m before 30 (0#64),Nonempty (Visit m inputs 30 before CC.E0 writes.after) := by
  obtain ⟨writes⟩ := Arm64CiliumCallerMOVGPR.stores resource (0#64) wordWritable tagWritable
  exact ⟨writes,⟨.zero before writes⟩⟩

/-- Derive every real source visit from the actual data and mature generic
Clight proofs, with the SAME writes, heap, trace and temporary updates. -/
theorem visit_run {m : CC.Mem} {inputs : Fin 30 → BitVec 64} {n : Nat}
    {before after : CC.Mem} {trace : CC.Trace} (visit : Visit m inputs n before trace after)
    (le : CC.TempEnv) (k : CC.Cont) :
    CC.Star (CC.Step2 ge) (.State procedure (atSource n) k (allocation m).1 le before) trace
      (.State procedure (atSource (n+1)) k (allocation m).1 (nextTemps inputs n le) after) := by
  cases visit with
  | input i before supplied trace provider writes =>
    have suffix := Arm64Producer.declaration_return_body_stored ge procedure (allocation m).1
      Arm64CiliumCallerMOVGPR.layout (declaration (inputIndex i)) supplied writes.middle writes.after le k
      (value inputs (inputIndex i)) writes.wordBlock writes.tagBlock writes.storedWord writes.storedTag
      writes.wordBinding writes.tagBinding
    have externalStep : CC.Star (CC.Step2 ge)
        (.Callstate Arm64OriginCache.inputFunction [.Vint (6#32)] (continuation (m := m) (inputIndex i) le k) before)
        trace (.Returnstate (.Vlong (value inputs (inputIndex i))) (continuation (m := m) (inputIndex i) le k) supplied) :=
      .step _ _ _ _ _ _ (.external_function _ _ _ _ _ _ _ _ _ _ provider) (.refl _)
        (by simp [CC.E0,CC.Eapp])
    have real := star_trans (Arm64CiliumCallerMOVGPR.call_ready (m := m) (before := before) i le k).sound
      (star_trans externalStep (internalRun_of_steps suffix.2 suffix.1).sound)
    have bound : i.val < 31 := by have := i.isLt;omega
    have start : atSource i.val = stage (inputIndex i) := by
      simp only [atSource,dite_eq_left bound]
      exact congrArg stage (Fin.ext rfl)
    have finish : (declaration (inputIndex i)).rest = atSource (i.val+1) := next_source (inputIndex i)
    have temps : nextTemps inputs i.val le = (declaration (inputIndex i)).temps le (value inputs (inputIndex i)) := by
      simp only [nextTemps,dite_eq_left i.isLt]
    rw [start,← finish,temps]
    simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using real
  | zero before writes =>
    have same : CC.Integers.Int.eq (declaration 30).index (30#32) = true := by
      rw [Arm64CiliumCallerGPRSource.branches]
      rfl
    have suffix := Arm64Producer.declaration_zero_body_stored ge procedure (allocation m).1
      Arm64CiliumCallerMOVGPR.layout (declaration 30) before writes.middle writes.after le k same
      writes.wordBlock writes.tagBlock writes.storedWord writes.storedTag writes.wordBinding writes.tagBinding
    have real : InternalRun ge 10 (.State procedure (stage 30) k (allocation m).1 le before)
        (.State procedure (declaration 30).rest k (allocation m).1
          (le.set (declaration 30).resultTemp (.Vlong (0#64))) writes.after) := by
      rw [Arm64CiliumCallerGPRSource.source]
      exact internalRun_of_steps suffix.2 suffix.1
    have start : atSource 30 = stage 30 := by
      simp only [atSource,dite_eq_left (by decide : 30 < 31)]
      exact congrArg stage (Fin.ext rfl)
    have finish : (declaration 30).rest = atSource 31 := next_source 30
    have temps : nextTemps inputs 30 le = le.set (declaration 30).resultTemp (.Vlong (0#64)) :=
      dite_eq_right (by decide : ¬30 < 30)
    rw [start,← finish,temps]
    exact real.sound

inductive Chain (m : CC.Mem) (inputs : Fin 30 → BitVec 64) : Nat → Nat → CC.Mem → CC.Trace → CC.Mem → Type where
  | nil (n : Nat) (heap : CC.Mem) : Chain m inputs n 0 heap CC.E0 heap
  | cons {n count : Nat} {before middle after : CC.Mem} {t u : CC.Trace}
      (visit : Visit m inputs n before t middle) (rest : Chain m inputs (n+1) count middle u after) :
      Chain m inputs n (count+1) before (CC.Eapp t u) after

/-- Finite execution requires actual consecutive outcomes/store equations;
it does not require initialized observations or a provider frame. -/
theorem chain_run {m : CC.Mem} {inputs : Fin 30 → BitVec 64} {n count : Nat}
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

def Visit.Observed {m : CC.Mem} {inputs : Fin 30 → BitVec 64} {n : Nat}
    {before after : CC.Mem} {trace : CC.Trace} : Visit m inputs n before trace after → Prop
  | .input i _ supplied _ _ _ => Initialized m supplied inputs i.val
  | .zero before _ => Initialized m before inputs 30

def Chain.Observed {m : CC.Mem} {inputs : Fin 30 → BitVec 64} {n count : Nat}
    {before after : CC.Mem} {trace : CC.Trace} : Chain m inputs n count before trace after → Prop
  | .nil _ _ => True
  | .cons visit rest => visit.Observed ∧ rest.Observed

private theorem visit_initialized {m : CC.Mem} {inputs : Fin 30 → BitVec 64} {n : Nat}
    {before after : CC.Mem} {trace : CC.Trace} (visit : Visit m inputs n before trace after)
    (observed : visit.Observed) : Initialized m after inputs (n+1) := by
  cases visit with
  | input i before supplied trace provider writes =>
    exact Arm64CiliumCallerGPRFrames.stored_prefix (inputs := inputs) writes observed
  | zero before writes =>
    exact Arm64CiliumCallerGPRFrames.stored_prefix (inputs := inputs) writes observed

/-- Prefix values follow only from observations in the ACTUAL supplied
heaps. The nil case uses its actual starting observation, not an endpoint oracle. -/
theorem chain_initialized {m : CC.Mem} {inputs : Fin 30 → BitVec 64} {n count : Nat}
    {before after : CC.Mem} {trace : CC.Trace} (chain : Chain m inputs n count before trace after) :
    Initialized m before inputs n → chain.Observed → Initialized m after inputs (n+count) := by
  induction chain with
  | nil n heap => intro old _;exact old
  | @cons n count before middle after t u visit rest ih =>
    intro old observed
    have result := ih (visit_initialized visit observed.1) observed.2
    simpa only [Nat.add_assoc,Nat.add_comm 1 count] using result

private theorem first_source : atSource 0 = Arm64CiliumCallerDefaults.after := by
  have start : atSource 0 = stage (0 : Fin 31) := by
    simp only [atSource,dite_eq_left (by decide : 0 < 31)]
    exact congrArg stage (Fin.ext rfl)
  exact start.trans Arm64CiliumCallerGPRSource.first_source
private theorem last_source : atSource 31 = Arm64CiliumCallerInitializers.start :=
  (dite_eq_right (by decide : ¬31 < 31)).trans Arm64CiliumCallerGPRSource.last_source

/-- The full original31declaration source prefix, with exact final heap,
temporaries and arbitrary actual concatenated provider trace. -/
theorem whole {m : CC.Mem} {inputs : Fin 30 → BitVec 64} {before after : CC.Mem} {trace : CC.Trace}
    (chain : Chain m inputs 0 31 before trace after) (le : CC.TempEnv) (k : CC.Cont) :
    CC.Star (CC.Step2 ge) (.State procedure Arm64CiliumCallerDefaults.after k (allocation m).1 le before) trace
      (.State procedure Arm64CiliumCallerInitializers.start k (allocation m).1 (finalTemps inputs 0 31 le) after) := by
  have run := chain_run chain le k
  rw [first_source,last_source] at run
  exact run

/-- Bind a completed actual chain to the same real entry/defaults heap.
Only observed actual visits justify the initialized31 conclusion. -/
theorem entry {m supplied : CC.Mem} {abi : Arm64CiliumCallerContext.ABI m}
    {ctx : CC.Block} {ctxOfs : CC.Integers.Ptrofs} {result : CC.Block} {ofs : CC.Integers.Ptrofs}
    {trace : CC.Trace} {k : CC.Cont} (locals : Arm64CiliumCallerDefaults.Locals m)
    (first : Arm64CiliumCallerMOVContextPrefix.First m abi ctx ctxOfs result ofs trace supplied k)
    {resultSecond : CC.Block} {ofsSecond : CC.Integers.Ptrofs} {traceSecond : CC.Trace} {suppliedSecond : CC.Mem}
    (outcome : Arm64CiliumCallerMOVContextPrefix.Final first resultSecond ofsSecond traceSecond suppliedSecond)
    (cbRights : ∀ i : Fin 5,CC.Mem.validAccess outcome.after .Mint32 abi.block (Arm64CiliumCallerCB.offset i) .Writable = true)
    (rights : ∀ i : Fin 9,CC.Mem.validAccess outcome.after (Arm64CiliumCallerDefaults.chunk i) (locals.block i) 0 .Writable = true)
    (inputs : Fin 30 → BitVec 64) :
    ∃ before,
      CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m) (CC.Eapp trace traceSecond)
        (.State procedure Arm64CiliumCallerDefaults.after k (allocation m).1
          (Arm64CiliumCallerMOVContextPrefix.secondTemps ctx ctxOfs result ofs resultSecond ofsSecond) before) ∧
      ∀ (after : CC.Mem) (traceGPR : CC.Trace) (chain : Chain m inputs 0 31 before traceGPR after),
      CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m)
        (CC.Eapp (CC.Eapp trace traceSecond) traceGPR)
        (.State procedure Arm64CiliumCallerInitializers.start k (allocation m).1
          (finalTemps inputs 0 31 (Arm64CiliumCallerMOVContextPrefix.secondTemps ctx ctxOfs result ofs resultSecond ofsSecond)) after) ∧
      (chain.Observed → Initialized m after inputs 31) := by
  obtain ⟨before,run,defaults,cb,dataRead,endRead,frame,access,frontier⟩ :=
    Arm64CiliumCallerMOVDefaults.from_callbacks locals first outcome cbRights rights
  refine ⟨before,run,?_⟩
  intro after traceGPR chain
  refine ⟨star_trans run (whole chain _ k),?_⟩
  intro observed
  have empty : Initialized m before inputs 0 := by constructor <;> intro i below <;> omega
  exact chain_initialized chain empty observed

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVGPRSequence
