import KProgFormal.ClightRefinement.Arm64CiliumCallerMemoryWriterPayload
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterUnmaterialize

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterPayload
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerMemoryWriterPayload (Store)

private noncomputable def payloadTy : CC.Ty := CC.tarray (CC.tvolatile CC.tulong) 1
private noncomputable def pointerTy : CC.Ty := CC.tptr (CC.tvolatile CC.tulong)
noncomputable def address : CC.Expr := .Eaddrof
  (.Ederef (.Ebinop .Oadd (.Evar ___a64_stack_payload payloadTy)
    (.Ebinop .Ogt
      (.Ecast (.Ebinop .Oshr (.Ecast (.Etempvar ___a64_stw_tag_index CC.tulong) CC.tulong)
        (.Econst_int (CC.Integers.Int.repr 3) CC.tint) CC.tulong) CC.tulong)
      (.Econst_long (CC.Integers.Int64.repr 0) CC.tulong) CC.tint) pointerTy) (CC.tvolatile CC.tulong))
  pointerTy
noncomputable def arguments : List CC.Expr := [address,.Etempvar ___a64_stw_payload CC.tulong]
noncomputable def types : List CC.Ty := [pointerTy,CC.tvolatile CC.tulong]
noncomputable def statement : CC.Stmt := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVMemoryWriterUnmaterialize.after)) none
    let loop ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless loop.isAppOfArity ``CC.Stmt.Sloop 2 do
      throwError "actual original MOV writer payload loop changed"
    Lean.Elab.Tactic.closeMainGoal `actual_mov_writer_payload loop.getAppArgs[0]!

theorem source : Arm64CiliumCallerMOVMemoryWriterUnmaterialize.after =
    .Sloop statement .Sbreak := rfl
theorem statement_source : statement = .Sbuiltin none (.EF_vstore .Mint64) types arguments := rfl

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
  (CC.Genv.emptyGenv Arm64CiliumCallerLinkedMOVProgram.program.prog_public)
  Arm64CiliumCallerLinkedMOVProgram.program.prog_defs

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

private theorem qualifiers : Arm64CiliumCallerLinkedMOVProgram.program.prog_defs.all
    (fun row => decide (globalVolatile row.2 = false)) = true := by decide +kernel

private theorem nonvolatile_symbols (b : CC.Block) : CC.Genv.blockIsVolatile symbols b = false :=
  globals_nonvolatile _ _ (fun _ => by
    simp only [CC.Genv.blockIsVolatile,CC.Genv.findVarInfo,CC.Genv.findDef,CC.Genv.emptyGenv,CC.PTree.gempty])
    (fun row present => of_decide_eq_true (List.all_eq_true.mp qualifiers row present)) b

/-- Check the ACTUAL complete linked program's global qualifiers. Local volatile
array syntax uses the imported nonvol rule, which changes memory with E0. -/
theorem nonvolatile (b : CC.Block) : ge.genv_genv.toSenv.block_is_volatile b = false := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.instantiateMVars (← goal.getType)
    unless target.isAppOfArity ``Eq 3 do
      throwError "expected actual caller nonvolatile equality"
    let lhs := target.getAppArgs[1]!
    unless lhs.isAppOfArity ``CC.Senv.block_is_volatile 2 do
      throwError "expected actual symbol environment volatility projection"
    let block := lhs.getAppArgs[1]!
    let certificate := Lean.mkApp (Lean.mkConst ``nonvolatile_symbols) block
    let world := Lean.mkApp (Lean.mkConst ``CC.CGenv.genv_genv)
      (Lean.mkConst ``Arm64CiliumCallerLinkedMOVProgram.ge)
    let proof := Lean.mkAppN (Lean.mkConst ``transfer_nonvolatile)
      #[world,Lean.mkConst ``symbols,Lean.mkConst ``symbols_source,block,certificate]
    goal.assign proof
    Lean.Elab.Tactic.replaceMainGoal []

private theorem arguments_value_at (e : CC.Env) (block : CC.Block)
    (binding : e.get ___a64_stack_payload = some (block,payloadTy)) (le : CC.TempEnv) (before : CC.Mem)
    (index : le.get ___a64_stw_tag_index = some (.Vlong (0#64)))
    (payload : le.get ___a64_stw_payload = some (.Vlong (0#64))) :
    CC.doEvalExprlist ge e le before arguments types =
      some [.Vptr (block) 0,.Vlong (0#64)] := by
  simp only [arguments,types,address,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,
    CC.lvalOfVar,binding,index,payload,ite_true]
  rfl

theorem arguments_value {m : CC.Mem} (header : Storage m) (le : CC.TempEnv) (before : CC.Mem)
    (index : le.get ___a64_stw_tag_index = some (.Vlong (0#64)))
    (payload : le.get ___a64_stw_payload = some (.Vlong (0#64))) :
    CC.doEvalExprlist ge (allocation m).1 le before arguments types =
      some [.Vptr (header.block 1) 0,.Vlong (0#64)] := by
  exact arguments_value_at (allocation m).1 (header.block 1) (header.binding 1) le before index payload

theorem write {m before : CC.Mem} (header : Storage m)
    (writable : CC.Mem.validAccess before .Mint64 (header.block 1) 0 .Writable = true) :
    Nonempty (Store (before := before) header) := by
  obtain ⟨after,stored⟩ : ∃ after,CC.Mem.store .Mint64 before (header.block 1) 0 (.Vlong (0#64)) = some after := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  have fresh := ((Arm64CiliumCallerMOVAllocation.storage m).1 _ _ (header.binding 1)).1
  exact ⟨⟨after,stored,CC.Mem.load_store_same stored,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩⟩

theorem bound_frame {m before : CC.Mem} {header : Storage m} (result : Store (before := before) header)
    {id : CC.Ident} {ty : CC.Ty} {block : CC.Block}
    (binding : (allocation m).1.get id = some (block,ty)) (different : id ≠ ___a64_stack_payload) :
    ∀ c o,CC.Mem.load c result.after block o = CC.Mem.load c before block o :=
  result.otherBlocks block ((Arm64CiliumCallerMOVAllocation.storage m).2
    _ _ _ _ binding (header.binding 1) different)

theorem word_value {m before : CC.Mem} {header : Storage m} {base : BitVec 64}
    (word : Arm64CiliumCallerMemoryWriterWord.Store (before := before) header base)
    (payload : Store (before := word.after) header) :
    CC.Mem.load .Mint64 payload.after (header.block 0) 0 = some (.Vlong base) :=
  (bound_frame payload (header.binding 0) (by decide +kernel) .Mint64 0).trans word.read

/-- This is the imported builtin transition and its actual externalCall
relation, rather than an InternalRun step or assumed provider outcome. -/
theorem builtin {m before : CC.Mem} (header : Storage m) (result : Store (before := before) header)
    (le : CC.TempEnv) (index : le.get ___a64_stw_tag_index = some (.Vlong (0#64)))
    (payload : le.get ___a64_stw_payload = some (.Vlong (0#64))) (k : CC.Cont) :
    CC.Step2 ge (.State procedure statement k (allocation m).1 le before) CC.E0
      (.State procedure .Sskip k (allocation m).1 le result.after) := by
  rw [statement_source]
  apply CC.Step.builtin (vargs := [.Vptr (header.block 1) 0,.Vlong (0#64)]) (vres := .Vundef)
  · apply CC.doEvalExprlist_sound
    exact arguments_value header le before index payload
  · exact CC.VolatileStoreSem.intro _ _ _ _ _ _ _
      (.nonvol _ _ _ _ _ _ (nonvolatile (header.block 1)) result.stored)

/-- Original payload loop entry, builtin write, loop exit and sequence
continuation. All trace composition is E0 and the TempEnv is unchanged. -/
theorem advance {m before : CC.Mem} (header : Storage m)
    (writable : CC.Mem.validAccess before .Mint64 (header.block 1) 0 .Writable = true) (le : CC.TempEnv)
    (index : le.get ___a64_stw_tag_index = some (.Vlong (0#64)))
    (payload : le.get ___a64_stw_payload = some (.Vlong (0#64))) (k : CC.Cont) :
    ∃ result : Store (before := before) header,
      CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerMOVMemoryWriterUnmaterialize.after
          (Arm64CiliumCallerMOVMemoryWriterUnmaterialize.continuation k) (allocation m).1 le before)
        CC.E0 (.State procedure Arm64CiliumCallerMOVMemoryWriterUnmaterialize.tags k
          (allocation m).1 le result.after) := by
  obtain ⟨result⟩ := write header writable
  have stored := builtin header result le index payload
    (.Kloop1 statement .Sbreak (.Kseq Arm64CiliumCallerMOVMemoryWriterUnmaterialize.tags k))
  refine ⟨result,?_⟩
  rw [source,Arm64CiliumCallerMOVMemoryWriterUnmaterialize.continuation]
  refine .step _ _ _ _ _ _ (CC.Step.loop _ _ _ _ _ _ _) ?_ rfl
  refine .step _ _ _ _ _ _ stored ?_ rfl
  refine .step _ _ _ _ _ _ (CC.Step.skip_or_continue_loop1 _ _ _ _ _ _ _ _ (Or.inl rfl)) ?_ rfl
  refine .step _ _ _ _ _ _ (CC.Step.break_loop2 _ _ _ _ _ _ _) ?_ rfl
  exact .step _ _ _ _ _ _ (CC.Step.skip_seq _ _ _ _ _ _) (.refl _) rfl


/-- Compose the actual38-step RETURN unmaterialization and original5-step
payload loop, preserving the same actual word heap and both store witnesses.
The only new right is the selected payload cell on that reached heap. -/
theorem from_unmaterialize {m supplied : CC.Mem}
    {locals : Arm64CiliumCallerDefaults.Locals m} {base : BitVec 64}
    (cache : Arm64CiliumCallerReturnMemory.Store (supplied := supplied) locals base)
    (header : Storage m)
    (word : Arm64CiliumCallerMemoryWriterWord.Store (before := cache.after) header base)
    (writable : CC.Mem.validAccess word.after .Mint64 (header.block 1) 0 .Writable = true)
    (le : CC.TempEnv) (index : le.get ___a64_stw_tag_index = some (.Vlong (0#64)))
    (tag : le.get ___a64_store_tag = some (.Vint (10#32)))
    (stored : le.get ___a64_stw_value = some (.Vlong base)) (k : CC.Cont) :
    ∃ payload : Store (before := word.after) header,
      CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerMOVMemoryWriterUnmaterialize.stage k
          (allocation m).1 le word.after)
        CC.E0 (.State procedure Arm64CiliumCallerMOVMemoryWriterUnmaterialize.tags k
          (allocation m).1 (Arm64CiliumCallerMOVMemoryWriterUnmaterialize.resultEnv le base)
          payload.after) := by
  have unmat := Arm64CiliumCallerMOVMemoryWriterUnmaterialize.execute cache header word le tag stored k
  have carried : (Arm64CiliumCallerMOVMemoryWriterUnmaterialize.resultEnv le base).get
      ___a64_stw_tag_index = some (.Vlong (0#64)) :=
    (Arm64CiliumCallerMOVMemoryWriterUnmaterialize.temp_frame le base ___a64_stw_tag_index
      (by decide +kernel) (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel) (by decide +kernel)
      (by decide +kernel) (by decide +kernel)).trans index
  obtain ⟨payload,written⟩ := advance header writable
    (Arm64CiliumCallerMOVMemoryWriterUnmaterialize.resultEnv le base) carried
    (Arm64CiliumCallerMOVMemoryWriterUnmaterialize.values le base).1 k
  refine ⟨payload,?_⟩
  simpa only [CC.Eapp,CC.E0,List.nil_append] using star_trans unmat.sound written

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemoryWriterPayload
