import KProgFormal.ClightRefinement.X86ProducerGhostSource

noncomputable section
namespace KProgFormal.ClightRefinement.X86ProducerGhostStore
open X86ProducerGhostSource
open X86ProducerHeaderSource (producer localName localType)
open X86ProducerHeaderLocals (SourceLocal)
open X86ProducerCacheAllocation (allocation)
open X86ProducerLayout (ge)

abbrev Locals (before : CC.Mem) := (i : Fin 7) → SourceLocal ge.genv_cenv before (row i)
def Outside {before : CC.Mem} (locals : Locals before) (block : CC.Block) : Prop :=
  ∀ i, block ≠ (locals i).block

private theorem type_size : ∀ i : Fin 7, CC.sizeof ge.genv_cenv (localType (row i)) = CC.sizeChunk (chunk i) := by decide +kernel
private theorem distinct_names : ∀ i j : Fin 7, j ≠ i → localName (row j) ≠ localName (row i) := by decide +kernel

private def globalVolatile (definition : CC.GlobDef CC.FunDef CC.Ty) : Bool :=
  match definition with
  | .Gfun _ => false
  | .Gvar gv => gv.gvar_volatile

private theorem add_nonvolatile (world : CC.Genv CC.FunDef CC.Ty)
    (row : CC.Ident × CC.GlobDef CC.FunDef CC.Ty)
    (prior : ∀ b,CC.Genv.blockIsVolatile world b = false)
    (current : globalVolatile row.2 = false) :
    ∀ b,CC.Genv.blockIsVolatile (CC.Genv.addGlobal world row) b = false := by
  intro b
  by_cases same : world.genv_next = b
  · subst b
    simp only [CC.Genv.blockIsVolatile,CC.Genv.findVarInfo,CC.Genv.findDef,CC.Genv.addGlobal,CC.PTree.gss]
    cases h : row.2 <;> simpa only [globalVolatile,h] using current
  · simpa only [CC.Genv.blockIsVolatile,CC.Genv.findVarInfo,CC.Genv.findDef,CC.Genv.addGlobal,
      CC.PTree.gso _ _ _ _ same] using prior b

private theorem globals_nonvolatile (world : CC.Genv CC.FunDef CC.Ty)
    (rows : List (CC.Ident × CC.GlobDef CC.FunDef CC.Ty))
    (prior : ∀ b,CC.Genv.blockIsVolatile world b = false)
    (entries : ∀ row ∈ rows,globalVolatile row.2 = false) :
    ∀ b,CC.Genv.blockIsVolatile (CC.Genv.addGlobals world rows) b = false := by
  induction rows generalizing world with
  | nil => exact prior
  | cons row rows ih =>
    exact ih (CC.Genv.addGlobal world row) (add_nonvolatile world row prior (entries row (by simp)))
      (fun entry present => entries entry (by simp only [List.mem_cons];exact .inr present))

private noncomputable def symbols := CC.Genv.addGlobals
  (CC.Genv.emptyGenv X86_program_profile_bpf.prog.prog_public)
  X86_program_profile_bpf.prog.prog_defs

private theorem symbols_source : ge.genv_genv = symbols := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    unless target.isAppOfArity ``Eq 3 do throwError "expected actual linked symbol equality"
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

private theorem transfer_nonvolatile
    (world reference : CC.Genv CC.FunDef CC.Ty) (same : world = reference)
    (b : CC.Block) (checked : CC.Genv.blockIsVolatile reference b = false) :
    world.toSenv.block_is_volatile b = false := by
  cases same
  exact checked

private theorem qualifiers : X86_program_profile_bpf.prog.prog_defs.all
    (fun row => decide (globalVolatile row.2 = false)) = true := by decide +kernel

private theorem nonvolatile_symbols (b : CC.Block) : CC.Genv.blockIsVolatile symbols b = false :=
  globals_nonvolatile _ _ (fun _ => by
    simp only [CC.Genv.blockIsVolatile,CC.Genv.findVarInfo,CC.Genv.findDef,CC.Genv.emptyGenv,CC.PTree.gempty])
    (fun row present => of_decide_eq_true (List.all_eq_true.mp qualifiers row present)) b

/-- Global qualifiers of the original program derive the nonvolatile-block rule. -/
theorem nonvolatile (b : CC.Block) : ge.genv_genv.toSenv.block_is_volatile b = false := by
  exact transfer_nonvolatile _ symbols symbols_source b (nonvolatile_symbols b)

private theorem address_eval (before memory : CC.Mem) (le : CC.TempEnv)
    (locals : Locals before) (i : Fin 7) :
    CC.doEvalExpr ge (allocation ge.genv_cenv before).1 le memory (address i) =
      some (.Vptr (locals i).block 0) := by
  by_cases zero : i.val = 0
  · simp only [address, zero, ite_true, CC.doEvalExpr, CC.doEvalLvalue,
      CC.lvalOfVar, (locals i).binding]
    have ty : localType (row i) = CC.tarray CC.tulong 1 := by
      simp only [row, zero, ite_true]
      rfl
    simp only [ty, CC.doDerefLoc, CC.accessMode]
    rfl
  · simp only [address, zero, ite_false, CC.doEvalExpr, CC.doEvalLvalue,
      CC.lvalOfVar, (locals i).binding, ite_true]
    rfl

/-- The actual allocation constructs every ghost local; no initialized contents
or independent block-disjointness premise is supplied. -/
theorem local_bindings (before : CC.Mem) : Nonempty (Locals before) :=
  ⟨fun i => Classical.choice (X86ProducerHeaderLocals.source_local ge.genv_cenv before (row i))⟩

/-- Each genuine tag-word/null-pointer store is constructed from the same
allocated local rights, with exact readback, name-derived other-ghost frame,
all other blocks, caller frame, permissions and frontier. -/
theorem write (before memory : CC.Mem) (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt)
    (locals : Locals before) (i : Fin 7)
    (access : memory.access = (allocation ge.genv_cenv before).2.access) :
    ∃ after, CC.Star (CC.Step2 ge)
      (.State producer (.Ssequence (assignment i) rest) k (allocation ge.genv_cenv before).1 le memory) CC.E0
      (.State producer rest k (allocation ge.genv_cenv before).1 le after) ∧
    CC.Mem.store (chunk i) memory (locals i).block 0 (value i) = some after ∧
    CC.Mem.load (chunk i) after (locals i).block 0 = some (value i) ∧
    (∀ j : Fin 7, j ≠ i → CC.Mem.load (chunk j) after (locals j).block 0 = CC.Mem.load (chunk j) memory (locals j).block 0) ∧
    (∀ c b ofs, b ≠ (locals i).block → CC.Mem.load c after b ofs = CC.Mem.load c memory b ofs) ∧
    FrameBelow before.nextblock memory after ∧ after.access = memory.access ∧ after.nextblock = memory.nextblock := by
  have rangeWritable := CC.Mem.rangePerm_implies (locals i).range
    (show CC.permOrder .Freeable .Writable = true by decide +kernel)
  have writable : CC.Mem.validAccess memory (chunk i) (locals i).block 0 .Writable = true := by
    simp only [CC.Mem.validAccess, Bool.and_eq_true]
    constructor
    · apply CC.Mem.rangePerm_intro
      intro ofs lower upper
      have bound : ofs < CC.sizeof ge.genv_cenv (localType (row i)) := by
        rw [type_size]
        simpa only [Int.zero_add] using upper
      have permission := CC.Mem.rangePerm_perm (allocation ge.genv_cenv before).2 (locals i).block 0
        (CC.sizeof ge.genv_cenv (localType (row i))) .Cur .Writable rangeWritable ofs lower bound
      simpa only [CC.Mem.perm, access] using permission
    · simp
  have existsStore : ∃ after, CC.Mem.store (chunk i) memory (locals i).block 0 (value i) = some after := by
    simp only [CC.Mem.store, writable, ite_true]
    exact ⟨_, rfl⟩
  obtain ⟨after, stored⟩ := existsStore
  have assigned : CC.Step2 ge
      (.State producer (assignment i) (.Kseq rest k) (allocation ge.genv_cenv before).1 le memory) CC.E0
      (.State producer .Sskip (.Kseq rest k) (allocation ge.genv_cenv before).1 le after) := by
    by_cases zero : i.val = 0
    · have index : i = 0 := Fin.ext zero
      subst i
      apply CC.doStep_sound
      have bound := (locals 0).binding
      change (allocation ge.genv_cenv before).1.get X86_program_profile_bpf.___x86_stack_value_tagw =
        some ((locals 0).block,CC.tarray CC.tulong 1) at bound
      change CC.doStep ge (.State producer
        (.Sassign (.Ederef (.Ebinop .Oadd
          (.Evar X86_program_profile_bpf.___x86_stack_value_tagw (CC.tarray CC.tulong 1))
          (.Econst_int 0 CC.tint) (CC.tptr CC.tulong)) CC.tulong)
          (.Econst_int 0 CC.tint)) (.Kseq rest k) (allocation ge.genv_cenv before).1 le memory) = _
      simp only [CC.doStep,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,bound,
        CC.doDerefLoc,CC.doAssignLoc,CC.accessMode,CC.typeof,CC.Cop.semBinaryOperation,
        CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semAddPtrInt,CC.Cop.ptrofsOfInt,
        CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntLong,CC.tarray,CC.tulong,
        CC.tint,CC.tptr,CC.typeconv,CC.removeAttributes,CC.tattr,CC.Mem.storev,
        CC.sizeof,CC.Archi.ptr64,ite_true,ite_false]
      change (match CC.Mem.store .Mint64 memory (locals 0).block 0 (.Vlong 0) with
        | some m => some (CC.E0,CC.State.State producer .Sskip (.Kseq rest k)
            (allocation ge.genv_cenv before).1 le m)
        | none => none) = _
      simp only [chunk,value] at stored
      rw [stored]
    ·
      simp only [assignment,zero,ite_false]
      apply CC.Step.builtin (vargs := [.Vptr (locals i).block 0, .Vlong 0]) (vres := .Vundef)
      · apply CC.doEvalExprlist_sound
        simp only [CC.doEvalExprlist, address_eval before memory le locals i, CC.doEvalExpr]
        have addressType : CC.typeof (address i) = CC.tptr (storeType i) := by
          unfold address
          split <;> rfl
        have ty : ∀ i : Fin 7, CC.Cop.semCast (.Vint 0) CC.tint (storeType i) memory = some (.Vlong 0) := by
          intro j
          by_cases zero : j.val = 0 <;> simp only [storeType, zero, ite_true, ite_false] <;> rfl
        rw [addressType]
        simp only [CC.typeof, ty]
        rfl
      · exact CC.VolatileStoreSem.intro _ _ _ _ _ _ _ (.nonvol _ _ _ _ _ _ (nonvolatile _) stored)
  refine ⟨after, ?_, stored, ?_, ?_, ?_, FrameBelow.store (locals i).fresh stored,
    CC.Mem.store_access stored, CC.Mem.store_nextblock stored⟩
  · exact .step _ _ _ _ _ _ (CC.doStep_sound ge _ _ _ rfl)
      (.step _ _ _ _ _ _ assigned
        (.step _ _ _ _ _ _ (CC.doStep_sound ge _ _ _ rfl) (.refl _) rfl) rfl) rfl
  · simpa only [chunk, value, CC.Val.loadResult] using CC.Mem.load_store_same stored
  · intro j different
    have allocated : CC.AllocVariables ge.genv_cenv CC.emptyEnv before producer.fn_vars
        (allocation ge.genv_cenv before).1 (allocation ge.genv_cenv before).2 :=
      CC.doAllocVariables_sound _ _ _ _ _ _ (Prod.eta (allocation ge.genv_cenv before)).symm
    have separate := (allocated_local_storage allocated).2 _ _ _ _ (locals j).binding (locals i).binding (distinct_names i j different)
    exact CC.Mem.load_store_other stored (chunk j) (locals j).block 0 (.inl separate)
  · intro c b ofs different
    exact CC.Mem.load_store_other stored c b ofs (.inl different)

end KProgFormal.ClightRefinement.X86ProducerGhostStore
