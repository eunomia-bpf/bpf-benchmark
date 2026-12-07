import KProgFormal.ClightRefinement.X86CallFrameClear

noncomputable section
namespace KProgFormal.ClightRefinement.X86CallFrameComplete

structure Places where
  tag : Fin 6 → CC.Block × CC.Integers.Ptrofs
  pointer : Fin 6 → CC.Block × CC.Integers.Ptrofs

def Separated (binding : CC.Block) (places : Places) : Prop := ∀ slot,
  (places.tag slot).1 ≠ binding ∧ (places.pointer slot).1 ≠ binding ∧
    (places.tag slot).1 ≠ (places.pointer slot).1

structure View (memory : CC.Mem) (binding : CC.Block) (places : Places) : Prop where
  tags : ∀ slot, CC.Mem.load CC.Mptr memory binding 64 =
    some (.Vptr (places.tag slot).1 (places.tag slot).2)
  pointers : ∀ slot, CC.Mem.load CC.Mptr memory binding
    (CC.Integers.Ptrofs.unsigned (X86CallFrameClearWord.pointerOffset slot)) =
      some (.Vptr (places.pointer slot).1 (places.pointer slot).2)
  tag_rights : ∀ slot, CC.Mem.validAccess memory .Mint64 (places.tag slot).1
    (CC.Integers.Ptrofs.unsigned (places.tag slot).2) .Writable = true
  pointer_rights : ∀ slot, CC.Mem.validAccess memory .Mint64 (places.pointer slot).1
    (CC.Integers.Ptrofs.unsigned (places.pointer slot).2) .Writable = true
  words : ∀ slot, ∃ word : BitVec 64, CC.Mem.load .Mint64 memory (places.tag slot).1
    (CC.Integers.Ptrofs.unsigned (places.tag slot).2) = some (.Vlong word)

def Nonvolatile (ge : CC.CGenv) (places : Places) : Prop := ∀ slot,
  ge.genv_genv.toSenv.block_is_volatile (places.tag slot).1 = false ∧
  ge.genv_genv.toSenv.block_is_volatile (places.pointer slot).1 = false

def Ready (le : CC.TempEnv) (binding : CC.Block) (sp : BitVec 64) : Prop :=
  le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0) ∧
  le.get X86_program_profile_bpf.___x86_sv_sp = some (.Vlong sp)

def Outside (places : Places) (block : CC.Block) : Prop := ∀ slot,
  block ≠ (places.tag slot).1 ∧ block ≠ (places.pointer slot).1

def Frame (places : Places) (before after : CC.Mem) : Prop := ∀ chunk block offset,
  Outside places block → CC.Mem.load chunk after block offset = CC.Mem.load chunk before block offset

private theorem stage_run (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (valueLayout : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (function : CC.Function) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem)
    (binding : CC.Block) (places : Places) (sp : BitVec 64) (slot : Fin 6)
    (separate : Separated binding places) (quiet : Nonvolatile ge places)
    (view : View memory binding places) (ready : Ready le binding sp) :
    ∃ after finalTemps, CC.Star (CC.Step2 ge)
      (.State function (X86CallFrameStages.stage slot) k e le memory) CC.E0
      (.State function .Sskip k e finalTemps after) ∧
    View after binding places ∧ Ready finalTemps binding sp ∧
    after.access = memory.access ∧ after.nextblock = memory.nextblock ∧ Frame places memory after := by
  cases decision : X86CallFrameStages.selected slot sp
  · refine ⟨memory, le, (X86CallFrameStages.skipped ge function e le k memory slot sp ready.2 decision).sound,
      view, ready, rfl, rfl, ?_⟩
    intro chunk block offset outside
    rfl
  · have safe := separate slot
    obtain ⟨after, pointerStored, run, pointerBack, access, frontier, frame⟩ :=
      X86CallFrameClear.selected ge layout valueLayout function e le k memory slot binding
        (places.pointer slot).1 (places.pointer slot).2 sp
        ready.1 ready.2 decision (view.pointers slot) (quiet slot).2 (view.pointer_rights slot)
    have afterView : View after binding places := by
      constructor
      · intro i
        exact (frame CC.Mptr binding _ (Ne.symm safe.2.1)).trans (view.tags i)
      · intro i
        exact (frame CC.Mptr binding _ (Ne.symm safe.2.1)).trans (view.pointers i)
      · intro i
        exact (CC.Mem.validAccess_store_eq pointerStored .Mint64 (places.tag i).1 _ .Writable).trans
          (view.tag_rights i)
      · intro i
        exact (CC.Mem.validAccess_store_eq pointerStored .Mint64 (places.pointer i).1 _ .Writable).trans
          (view.pointer_rights i)
      · intro i
        have same : places.tag i = places.tag slot := by
          have h := CC.Val.Vptr.inj (Option.some.inj ((view.tags i).symm.trans (view.tags slot)))
          exact Prod.ext h.1 h.2
        obtain ⟨word, read⟩ := view.words i
        refine ⟨word, ?_⟩
        exact (frame .Mint64 (places.tag i).1 _ (by rw [same]; exact safe.2.2)).trans read
    have tempsKept := X86CallFrameClear.stable_temps le slot
      (places.pointer slot).1 (places.pointer slot).2
    refine ⟨after, _, run, afterView, ⟨tempsKept.1.trans ready.1, tempsKept.2.trans ready.2⟩,
      access, frontier, ?_⟩
    intro chunk block offset outside
    exact frame chunk block offset (outside slot).2

private def chain : List (Fin 6) → CC.Stmt
  | [] => .Sskip
  | [slot] => X86CallFrameStages.stage slot
  | slot :: rest => .Ssequence (X86CallFrameStages.stage slot) (chain rest)

private theorem original_chain : X86CallFramePrefixes.slots = chain [0, 1, 2, 3, 4, 5] :=
  X86CallFrameStages.slots_source

private theorem chain_run (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (valueLayout : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (function : CC.Function) (e : CC.Env) (k : CC.Cont) (binding : CC.Block) (places : Places) (sp : BitVec 64)
    (separate : Separated binding places) (quiet : Nonvolatile ge places) (slots : List (Fin 6)) (le : CC.TempEnv) (memory : CC.Mem)
    (view : View memory binding places) (ready : Ready le binding sp) :
    ∃ after finalTemps, CC.Star (CC.Step2 ge) (.State function (chain slots) k e le memory) CC.E0
      (.State function .Sskip k e finalTemps after) ∧ View after binding places ∧ Ready finalTemps binding sp ∧
    after.access = memory.access ∧ after.nextblock = memory.nextblock ∧ Frame places memory after := by
  induction slots generalizing le memory k with
  | nil =>
    refine ⟨memory, le, .refl _, view, ready, rfl, rfl, ?_⟩
    intro chunk block offset outside
    rfl
  | cons slot rest ih =>
    cases rest with
    | nil => exact stage_run ge layout valueLayout function e le k memory binding places sp slot separate quiet view ready
    | cons next tail =>
      obtain ⟨middle, middleTemps, first, middleView, middleReady, firstAccess, firstNext, firstFrame⟩ :=
        stage_run ge layout valueLayout function e le (.Kseq (chain (next :: tail)) k) memory
          binding places sp slot separate quiet view ready
      obtain ⟨after, finalTemps, remaining, finalView, finalReady, secondAccess, secondNext, secondFrame⟩ :=
        ih (k := k) middleTemps middle middleView middleReady
      have beginRun : InternalRun ge 1 (.State function (chain (slot :: next :: tail)) k e le memory)
          (.State function (X86CallFrameStages.stage slot) (.Kseq (chain (next :: tail)) k) e le memory) := by
        apply internalRun_of_steps
        all_goals simp only [chain, steps, InternalPath, InternalState, CC.doStep, CC.E0, CC.Eapp, true_and, List.nil_append]
      have continueRun : InternalRun ge 1
          (.State function .Sskip (.Kseq (chain (next :: tail)) k) e middleTemps middle)
          (.State function (chain (next :: tail)) k e middleTemps middle) := by
        apply internalRun_of_steps
        all_goals simp only [steps, InternalPath, InternalState, CC.doStep, CC.E0, CC.Eapp, true_and, List.nil_append]
      refine ⟨after, finalTemps, star_trans (star_trans (star_trans beginRun.sound first) continueRun.sound) remaining,
        finalView, finalReady, secondAccess.trans firstAccess, secondNext.trans firstNext, ?_⟩
      intro chunk block offset outside
      exact (secondFrame chunk block offset outside).trans (firstFrame chunk block offset outside)

/-- Both exported prefixes preserve the headers, rights and native inputs. -/
private theorem prefixes_run (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (valueLayout : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (function : CC.Function) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem)
    (binding : CC.Block) (places : Places) (sp : BitVec 64)
    (separate : Separated binding places) (view : View memory binding places) (ready : Ready le binding sp) :
    ∃ after finalTemps, CC.Star (CC.Step2 ge)
      (.State function X86CallFrameEntry.afterSp k e le memory) CC.E0
      (.State function X86CallFramePrefixes.slots k e finalTemps after) ∧
    View after binding places ∧ Ready finalTemps binding sp ∧
    after.access = memory.access ∧ after.nextblock = memory.nextblock ∧ Frame places memory after := by
  let l1 := X86CallFramePrefixes.temps le sp
  let rest := CC.Stmt.Ssequence X86CallFramePrefixes.wordPrefix X86CallFramePrefixes.slots
  let n : Fin 7 := ⟨(X86CallFramePrefixes.cells sp).toNat, by
    have bounded := X86CallFramePrefixes.cells_bounded sp
    simpa [BitVec.ult] using bounded⟩
  have countRead : l1.get X86_program_profile_bpf.___x86_sv_cells =
      some (.Vlong (CC.Integers.Int64.repr n.val)) := by
    simp [l1, X86CallFramePrefixes.temps, CC.PTree.gss, n,
      CC.Integers.Int64.repr, CC.Integers.MI.repr]
  have kept1 := X86CallFramePrefixes.stable_temps le sp
  have ready1 : Ready l1 binding sp := ⟨kept1.1.trans ready.1, kept1.2.trans ready.2⟩
  obtain ⟨word, wordRead⟩ := view.words 0
  obtain ⟨after, finalTemps, wordRun, access, frontier, frame, bindingKept, spKept, wordBack⟩ :=
    X86CallFramePrefixes.word_run ge function e l1 (.Kseq X86CallFramePrefixes.slots k) memory
      binding (places.tag 0).1 (places.tag 0).2 word n layout.bindings valueLayout
      ready1.1 countRead (view.tags 0) wordRead (view.tag_rights 0)
  have afterView : View after binding places := by
    constructor
    · intro i
      exact (frame CC.Mptr binding _ (Ne.symm (separate 0).1)).trans (view.tags i)
    · intro i
      exact (frame CC.Mptr binding _ (Ne.symm (separate 0).1)).trans (view.pointers i)
    · intro i
      exact (CC.Mem.validAccess_congr (m1 := after) (m2 := memory)
        (fun _ => by simp only [CC.Mem.perm, access])).trans (view.tag_rights i)
    · intro i
      exact (CC.Mem.validAccess_congr (m1 := after) (m2 := memory)
        (fun _ => by simp only [CC.Mem.perm, access])).trans (view.pointer_rights i)
    · intro i
      have same : places.tag i = places.tag 0 := by
        have h := CC.Val.Vptr.inj (Option.some.inj ((view.tags i).symm.trans (view.tags 0)))
        exact Prod.ext h.1 h.2
      rw [same]
      exact wordBack
  have enter : InternalRun ge 1
      (.State function X86CallFrameEntry.afterSp k e le memory)
      (.State function X86CallFramePrefixes.cellsPrefix (.Kseq rest k) e le memory) := by
    rw [X86CallFramePrefixes.source]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have cellsRun := X86CallFramePrefixes.cells_run ge function e le (.Kseq rest k) memory sp ready.2
  have next : InternalRun ge 2
      (.State function .Sskip (.Kseq rest k) e l1 memory)
      (.State function X86CallFramePrefixes.wordPrefix (.Kseq X86CallFramePrefixes.slots k) e l1 memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))
  have leave : InternalRun ge 1
      (.State function .Sskip (.Kseq X86CallFramePrefixes.slots k) e finalTemps after)
      (.State function X86CallFramePrefixes.slots k e finalTemps after) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  refine ⟨after, finalTemps, star_trans enter.sound (star_trans cellsRun.sound
      (star_trans next.sound (star_trans wordRun leave.sound))), afterView,
    ⟨bindingKept.trans ready1.1, spKept.trans ready1.2⟩, access, frontier, ?_⟩
  intro chunk block offset outside
  exact frame chunk block offset (outside 0).1

private theorem finish (ge : CC.CGenv) (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem)
    (boundary : CC.isCallCont k = true) :
    InternalRun ge 3
      (.State X86CallFrameEntry.handler .Sskip (X86CallFrameEntry.continuation k) CC.emptyEnv le memory)
      (.Returnstate .Vundef k memory) := by
  have freed : CC.Mem.freeList memory (CC.blocksOfEnv ge.genv_cenv CC.emptyEnv) = some memory := rfl
  cases k <;> simp only [CC.isCallCont, Bool.false_eq_true] at boundary
  all_goals apply internalRun_of_steps
  all_goals simp +decide [steps, InternalPath, InternalState, X86CallFrameEntry.continuation,
    CC.doStep, freed, CC.E0, CC.Eapp]

/-- All six original guarded clearing loops execute from the actual post-SP
frontier, then leave the real enclosing loop, free no locals and return.
Initial header/rights and target separation derive every subsequent read/store;
no loop result or post-store success is assumed. -/
theorem body (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (valueLayout : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem) (binding : CC.Block) (places : Places) (sp : BitVec 64)
    (separate : Separated binding places) (quiet : Nonvolatile ge places) (view : View memory binding places) (ready : Ready le binding sp)
    (boundary : CC.isCallCont k = true) :
    ∃ after, CC.Star (CC.Step2 ge)
      (.State X86CallFrameEntry.handler X86CallFrameEntry.afterSp (X86CallFrameEntry.continuation k) CC.emptyEnv le memory) CC.E0
      (.Returnstate .Vundef k after) ∧ View after binding places ∧
      after.access = memory.access ∧ after.nextblock = memory.nextblock ∧ Frame places memory after := by
  obtain ⟨middle, middleTemps, prefixes, middleView, middleReady, prefixAccess, prefixNext, prefixFrame⟩ :=
    prefixes_run ge layout valueLayout X86CallFrameEntry.handler CC.emptyEnv le
      (X86CallFrameEntry.continuation k) memory binding places sp separate view ready
  obtain ⟨after, finalTemps, run, finalView, finalReady, access, frontier, frame⟩ :=
    chain_run ge layout valueLayout X86CallFrameEntry.handler CC.emptyEnv
      (X86CallFrameEntry.continuation k) binding places sp separate quiet [0,1,2,3,4,5]
      middleTemps middle middleView middleReady
  rw [← original_chain] at run
  refine ⟨after, star_trans prefixes (star_trans run (finish ge finalTemps k after boundary).sound),
    finalView, access.trans prefixAccess, frontier.trans prefixNext, ?_⟩
  intro chunk block offset outside
  exact (frame chunk block offset outside).trans (prefixFrame chunk block offset outside)

/-- Complete genuine helper call for arbitrary signed raw SP, with both
real clearing/skip outcomes at all six slots and the exact caller return. -/
theorem call (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (valueLayout : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (k : CC.Cont) (memory : CC.Mem) (binding cells : CC.Block) (base : CC.Integers.Ptrofs)
    (places : Places) (sp : BitVec 64)
    (header : CC.Mem.load CC.Mptr memory binding 0 = some (.Vptr cells base))
    (stackPointer : CC.Mem.load CC.Mptr memory cells
      (CC.Integers.Ptrofs.unsigned (CC.Integers.Ptrofs.add base (64#64))) = some (.Vlong sp))
    (separate : Separated binding places) (quiet : Nonvolatile ge places) (view : View memory binding places)
    (boundary : CC.isCallCont k = true) :
    ∃ after, CC.Star (CC.Step2 ge)
      (.Callstate (.Internal X86CallFrameEntry.handler) [.Vptr binding 0] k memory) CC.E0
      (.Returnstate .Vundef k after) ∧ View after binding places ∧
      after.access = memory.access ∧ after.nextblock = memory.nextblock ∧ Frame places memory after := by
  let readyTemps := X86CallFrameEntry.temps (X86CallFrameEntry.initialTemps (.Vptr binding 0)) cells base sp
  have ready : Ready readyTemps binding sp := by
    simp +decide [Ready, readyTemps, X86CallFrameEntry.temps, X86CallFrameEntry.initialTemps, CC.PTree.gss, CC.PTree.gso]
  obtain ⟨after, completed, finalView, access, frontier, frame⟩ :=
    body ge layout valueLayout readyTemps k memory binding places sp separate quiet view ready boundary
  exact ⟨after, star_trans (X86CallFrameEntry.call ge layout k memory binding cells base sp header stackPointer).sound completed,
    finalView, access, frontier, frame⟩

/-- The real call site, complete six-slot helper, return and saved caller
restoration compose from the actual frame-call statement back to caller skip. -/
theorem from_site (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (valueLayout : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (caller : CC.Function) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem)
    (binding cells helper : CC.Block) (base : CC.Integers.Ptrofs) (places : Places) (sp : BitVec 64)
    (symbol : CC.Genv.findSymbol ge.genv_genv X86_program_profile_bpf._x86_sim_inline_call_frame_values = some helper)
    (global : CC.Genv.findFunctPtr ge.genv_genv helper = some (.Internal X86CallFrameEntry.handler))
    (notLocal : e.get X86_program_profile_bpf._x86_sim_inline_call_frame_values = none)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (header : CC.Mem.load CC.Mptr memory binding 0 = some (.Vptr cells base))
    (stackPointer : CC.Mem.load CC.Mptr memory cells
      (CC.Integers.Ptrofs.unsigned (CC.Integers.Ptrofs.add base (64#64))) = some (.Vlong sp))
    (separate : Separated binding places) (quiet : Nonvolatile ge places) (view : View memory binding places) :
    ∃ after, CC.Star (CC.Step2 ge)
      (.State caller X86RegisterWriteRspReleaseAdvance.frameCall k e le memory) CC.E0
      (.State caller .Sskip k e le after) ∧ View after binding places ∧
      after.access = memory.access ∧ after.nextblock = memory.nextblock ∧ Frame places memory after := by
  let readyTemps := X86CallFrameEntry.temps (X86CallFrameEntry.initialTemps (.Vptr binding 0)) cells base sp
  have ready : Ready readyTemps binding sp := by
    simp +decide [Ready, readyTemps, X86CallFrameEntry.temps, X86CallFrameEntry.initialTemps, CC.PTree.gss, CC.PTree.gso]
  obtain ⟨after, completed, finalView, access, frontier, frame⟩ :=
    body ge layout valueLayout readyTemps (.Kcall none caller e le k) memory binding places sp separate quiet view ready rfl
  have returned : InternalRun ge 1 (.Returnstate .Vundef (.Kcall none caller e le k) after)
      (.State caller .Sskip k e le after) := by
    apply internalRun_of_steps
    all_goals simp +decide [steps, InternalPath, InternalState, CC.doStep, CC.setOpttemp, CC.E0, CC.Eapp]
  exact ⟨after,
    star_trans (star_trans (X86CallFrameEntry.from_site ge layout caller e le k memory binding cells helper base sp
      symbol global notLocal bindingRead header stackPointer).sound completed) returned.sound,
    finalView, access, frontier, frame⟩

/-- Final real release-slot backedge/exit, complete helper and restored caller
retain initial headers/rights and frame every block outside the ghost targets. -/
theorem after_last (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (valueLayout : ge.genv_cenv.get X86_program_profile_bpf._x86_sim_inline_value = some X86ShiftLeftCarry.valueRecord)
    (caller : CC.Function) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) (memory : CC.Mem)
    (binding cells helper : CC.Block) (base : CC.Integers.Ptrofs) (places : Places) (sp : BitVec 64)
    (symbol : CC.Genv.findSymbol ge.genv_genv X86_program_profile_bpf._x86_sim_inline_call_frame_values = some helper)
    (global : CC.Genv.findFunctPtr ge.genv_genv helper = some (.Internal X86CallFrameEntry.handler))
    (notLocal : e.get X86_program_profile_bpf._x86_sim_inline_call_frame_values = none)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (observedIndex : le.get X86_program_profile_bpf.___x86_release_i__5 =
      some (.Vint (X86RegisterWriteRspReleaseSelect.index (5 : Fin 6))))
    (header : CC.Mem.load CC.Mptr memory binding 0 = some (.Vptr cells base))
    (stackPointer : CC.Mem.load CC.Mptr memory cells
      (CC.Integers.Ptrofs.unsigned (CC.Integers.Ptrofs.add base (64#64))) = some (.Vlong sp))
    (separate : Separated binding places) (quiet : Nonvolatile ge places) (view : View memory binding places) :
    ∃ after, CC.Star (CC.Step2 ge)
      (.State caller .Sskip (X86RegisterWriteRspReleaseLoop.loopContinuation
        (X86RegisterWriteRspReleaseLoop.wrapperContinuation k)) e le memory) CC.E0
      (.State caller .Sskip k e (le.set X86_program_profile_bpf.___x86_release_i__5 (.Vint (48#32))) after) ∧
    View after binding places ∧ after.access = memory.access ∧ after.nextblock = memory.nextblock ∧
    Frame places memory after := by
  let ready := le.set X86_program_profile_bpf.___x86_release_i__5 (.Vint (48#32))
  have bindingReady : ready.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0) := by
    simp +decide [ready, CC.PTree.gso, bindingRead]
  obtain ⟨after, completeCall, finalView, access, frontier, frame⟩ :=
    from_site ge layout valueLayout caller e ready k memory binding cells helper base places sp
      symbol global notLocal bindingReady header stackPointer separate quiet view
  exact ⟨after, star_trans (X86RegisterWriteRspReleaseAdvance.after_last ge caller e le k memory observedIndex).sound completeCall,
    finalView, access, frontier, frame⟩

end KProgFormal.ClightRefinement.X86CallFrameComplete
