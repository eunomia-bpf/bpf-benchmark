import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpPayload
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVADRPWrite

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpWrite
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpMrtRoute (writeLow writeHigh afterPayload1)

/-- The pointer-register write of the pair load: the word cell receives the pointer
value, then the tag cell receives the tag. -/
structure Stores (before : CC.Mem) (wordCell tagCell : CC.Block) (value : CC.Val) (tag : BitVec 8) where
  middle : CC.Mem
  after : CC.Mem
  word : CC.Mem.store .Mint64 before wordCell 0 value = some middle
  tag : CC.Mem.store .Mint8unsigned middle tagCell 0 (.Vint (tag.setWidth 32)) = some after

theorem stores {before : CC.Mem} {wordCell tagCell : CC.Block} {value : CC.Val} {tag : BitVec 8}
    (wordRight : CC.Mem.validAccess before .Mint64 wordCell 0 .Writable = true)
    (tagRight : CC.Mem.validAccess before .Mint8unsigned tagCell 0 .Writable = true) :
    Nonempty (Stores before wordCell tagCell value tag) := by
  obtain ⟨middle,word⟩ : ∃ middle,CC.Mem.store .Mint64 before wordCell 0 value = some middle := by
    simp only [CC.Mem.store,wordRight,ite_true]
    exact ⟨_,rfl⟩
  have writable : CC.Mem.validAccess middle .Mint8unsigned tagCell 0 .Writable = true :=
    (CC.Mem.validAccess_store_eq word .Mint8unsigned tagCell 0 .Writable).trans tagRight
  obtain ⟨after,tagStore⟩ : ∃ after,CC.Mem.store .Mint8unsigned middle tagCell 0 (.Vint (tag.setWidth 32)) = some after := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  exact ⟨⟨middle,after,word,tagStore⟩⟩

/-- The original pointer writer runs from the loaded header and tables for register `i`. -/
theorem helper {before : CC.Mem} {wordCell tagCell : CC.Block} {value : CC.Val} {tag : BitVec 8}
    (effect : Stores before wordCell tagCell value tag)
    (entry sp wordTable tagTable : CC.Block) (oldSP : CC.Val) (i : Fin 31)
    (spPointer : CC.Mem.load .Mint64 before entry 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 before sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 before entry 0 = some (.Vptr wordTable 0))
    (wordSlot : CC.Mem.load .Mint64 before wordTable (8 * (i.val : Int)) = some (.Vptr wordCell 0))
    (tagRoot : CC.Mem.load .Mint64 before entry 8 = some (.Vptr tagTable 0))
    (tagSlot : CC.Mem.load .Mint64 before tagTable (8 * (i.val : Int)) = some (.Vptr tagCell 0))
    (wordHeader : entry ≠ wordCell) (wordTableOther : tagTable ≠ wordCell)
    (valueCast : ∀ memory, CC.Cop.semCast value (CC.tptr CC.tvoid) (CC.tptr CC.tvoid) memory = some value)
    (k : CC.Cont) (valid : CC.isCallCont k = true) :
    InternalRun ge 53
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write_pointer)
        (Arm64PointerWrite.valueArguments entry i value tag) k before)
      (.Returnstate .Vundef k effect.after) := by
  have tagRootAfter : CC.Mem.load .Mint64 effect.middle entry 8 = some (.Vptr tagTable 0) :=
    (CC.Mem.load_store_other effect.word .Mint64 entry 8 (.inl wordHeader)).trans tagRoot
  have tagSlotAfter : CC.Mem.load .Mint64 effect.middle tagTable (8 * (i.val : Int)) = some (.Vptr tagCell 0) :=
    (CC.Mem.load_store_other effect.word .Mint64 tagTable (8 * (i.val : Int)) (.inl wordTableOther)).trans tagSlot
  exact Arm64PointerWrite.execute_value_stores_loaded_layout ge Arm64CiliumCallerMOVWrite.layout
    k valid before effect.middle effect.after entry sp wordTable wordCell
    tagTable tagCell oldSP i value tag
    spPointer spRead wordRoot wordSlot tagRootAfter tagSlotAfter valueCast effect.word effect.tag

noncomputable def functionType : CC.Ty := .Tfunction
  [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tptr CC.tvoid,CC.tuchar]
  CC.tvoid CC.cc_default

/-- A call of the pointer writer with evaluated arguments runs the writer body and
returns to the statement after the call. -/
theorem call_run (e : CC.Env) (le : CC.TempEnv) (memory after : CC.Mem) (k : CC.Cont)
    (args : List CC.Expr) (vals : List CC.Val) (n : Nat)
    (free : e.get _kprog_arm64_program_write_pointer = none)
    (argsEval : CC.doEvalExprlist ge e le memory args
      [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tptr CC.tvoid,CC.tuchar] = some vals)
    (body : InternalRun ge n
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write_pointer) vals (.Kcall none procedure e le k) memory)
      (.Returnstate .Vundef (.Kcall none procedure e le k) after)) :
    InternalRun ge (1 + n + 1)
      (.State procedure (.Scall none (.Evar _kprog_arm64_program_write_pointer functionType) args) k e le memory)
      (.State procedure .Sskip k e le after) := by
  obtain ⟨b,symbol,function⟩ := Arm64CiliumCallerLinkedMOVProgram.writer_lookup
  have fn : CC.doEvalExpr ge e le memory (.Evar _kprog_arm64_program_write_pointer functionType) = some (.Vptr b 0) := by
    simp only [CC.doEvalExpr,CC.lvalOfVar,free,symbol]
    rfl
  have callable : CC.Genv.findFunct ge.genv_genv (.Vptr b 0) =
      some (.Internal Arm64Program.f_kprog_arm64_program_write_pointer) := by
    simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,
      CC.Integers.MI.eq,CC.Integers.MI.zero] using function
  have step : CC.Step2 ge
      (.State procedure (.Scall none (.Evar _kprog_arm64_program_write_pointer functionType) args) k e le memory) CC.E0
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write_pointer) vals (.Kcall none procedure e le k) memory) := by
    apply CC.Step.call
    · rfl
    · exact CC.doEvalExpr_sound _ _ _ _ _ _ fn
    · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ argsEval
    · exact callable
    · rfl
  have back : InternalRun ge 1 (.Returnstate .Vundef (.Kcall none procedure e le k) after)
      (.State procedure .Sskip k e le after) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have first : InternalRun ge 1
      (.State procedure (.Scall none (.Evar _kprog_arm64_program_write_pointer functionType) args) k e le memory)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write_pointer) vals (.Kcall none procedure e le k) memory) :=
    .step trivial step (.refl _)
  exact first.trans (body.trans back)

private structure Parts where
  lowThen : CC.Stmt
  lowElse : CC.Stmt
  highThen : CC.Stmt
  highElse : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label20 register write changed"
      pure node.getAppArgs
    let low ← peel (← Lean.Elab.Term.elabTerm (← `(writeLow)) none) ``CC.Stmt.Sifthenelse 3
    let high ← peel (← Lean.Elab.Term.elabTerm (← `(writeHigh)) none) ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_ldp_write_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[low[1]!,low[2]!,high[1]!,high[2]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_ldp_write_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def lowThen : CC.Stmt := by run_tac cache (← `(parts.lowThen))
noncomputable def lowElse : CC.Stmt := by run_tac cache (← `(parts.lowElse))
noncomputable def highThen : CC.Stmt := by run_tac cache (← `(parts.highThen))
noncomputable def highElse : CC.Stmt := by run_tac cache (← `(parts.highElse))

private noncomputable def entryType : CC.Ty := .Tstruct _kprog_arm64_entry CC.noattr
noncomputable def lowArgs : List CC.Expr :=
  [.Eaddrof (.Evar ___a64_entry entryType) (CC.tptr entryType),
    .Econst_int (CC.Integers.Int.repr 9) CC.tuint,
    .Ecast (.Ecast (.Etempvar ___a64_pm_v0__1 CC.tulong) CC.tlong) (CC.tptr CC.tvoid),
    .Etempvar ___a64_pm_t0__1 CC.tuchar]
noncomputable def highArgs : List CC.Expr :=
  [.Eaddrof (.Evar ___a64_entry entryType) (CC.tptr entryType),
    .Econst_int (CC.Integers.Int.repr 8) CC.tuint,
    .Ecast (.Ecast (.Etempvar ___a64_pm_v1__1 CC.tulong) CC.tlong) (CC.tptr CC.tvoid),
    .Etempvar ___a64_pm_t1__1 CC.tuchar]

theorem source :
    writeLow = .Sifthenelse (.Ebinop .One (.Ebinop .Oand (.Etempvar ___a64_pm_mask__1 CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 1) CC.tuint) CC.tulong) (.Econst_int (CC.Integers.Int.repr 0) CC.tuint) CC.tint)
      lowThen lowElse ∧
    lowThen = .Scall none (.Evar _kprog_arm64_program_write_pointer functionType) lowArgs ∧
    writeHigh = .Sifthenelse (.Ebinop .One (.Ebinop .Oand (.Etempvar ___a64_pm_mask__1 CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 2) CC.tuint) CC.tulong) (.Econst_int (CC.Integers.Int.repr 0) CC.tuint) CC.tint)
      highThen highElse ∧
    highThen = .Scall none (.Evar _kprog_arm64_program_write_pointer functionType) highArgs := ⟨rfl,rfl,rfl,rfl⟩

/-- Route bit 1 set: X9 receives the pointer value and its tag through the original pointer writer. -/
theorem low_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (entry sp wordTable tagTable wordCell tagCell b : CC.Block) (o : CC.Integers.Ptrofs) (oldSP : CC.Val)
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (free : e.get _kprog_arm64_program_write_pointer = none)
    (mask : le.get ___a64_pm_mask__1 = some (.Vlong (3#64)))
    (value : le.get ___a64_pm_v0__1 = some (.Vptr b o))
    (tag : le.get ___a64_pm_t0__1 = some (.Vint (2#32)))
    (effect : Stores memory wordCell tagCell (.Vptr b o) 2)
    (spPointer : CC.Mem.load .Mint64 memory entry 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 memory sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 memory entry 0 = some (.Vptr wordTable 0))
    (wordSlot : CC.Mem.load .Mint64 memory wordTable 72 = some (.Vptr wordCell 0))
    (tagRoot : CC.Mem.load .Mint64 memory entry 8 = some (.Vptr tagTable 0))
    (tagSlot : CC.Mem.load .Mint64 memory tagTable 72 = some (.Vptr tagCell 0))
    (wordHeader : entry ≠ wordCell) (wordTableOther : tagTable ≠ wordCell) (valid : CC.isCallCont k = true) :
    ∃ n, InternalRun ge n (.State procedure writeLow k e le memory)
      (.State procedure .Sskip k e le effect.after) := by
  have sel : InternalRun ge 1 (.State procedure writeLow k e le memory) (.State procedure lowThen k e le memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ (by
      rw [source.1]
      simp only [CC.doStep,CC.doEvalExpr,mask]
      rfl)) (.refl _)
  have argsEval : CC.doEvalExprlist ge e le memory lowArgs
      [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tptr CC.tvoid,CC.tuchar] =
      some (Arm64PointerWrite.valueArguments entry 9 (.Vptr b o) 2) := by
    simp only [lowArgs,entryType,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,entryBinding,value,tag]
    rfl
  have body := helper effect entry sp wordTable tagTable oldSP 9 spPointer spRead wordRoot wordSlot tagRoot tagSlot
    wordHeader wordTableOther (fun _ => rfl) (.Kcall none procedure e le k) rfl
  have call := call_run e le memory effect.after k lowArgs _ 53 free argsEval body
  rw [source.2.1] at sel
  exact ⟨_,sel.trans call⟩

/-- Route bit 2 set: X8 receives the pointer value and its tag through the original pointer writer. -/
theorem high_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (entry sp wordTable tagTable wordCell tagCell b : CC.Block) (o : CC.Integers.Ptrofs) (oldSP : CC.Val)
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (free : e.get _kprog_arm64_program_write_pointer = none)
    (mask : le.get ___a64_pm_mask__1 = some (.Vlong (3#64)))
    (value : le.get ___a64_pm_v1__1 = some (.Vptr b o))
    (tag : le.get ___a64_pm_t1__1 = some (.Vint (3#32)))
    (effect : Stores memory wordCell tagCell (.Vptr b o) 3)
    (spPointer : CC.Mem.load .Mint64 memory entry 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 memory sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 memory entry 0 = some (.Vptr wordTable 0))
    (wordSlot : CC.Mem.load .Mint64 memory wordTable 64 = some (.Vptr wordCell 0))
    (tagRoot : CC.Mem.load .Mint64 memory entry 8 = some (.Vptr tagTable 0))
    (tagSlot : CC.Mem.load .Mint64 memory tagTable 64 = some (.Vptr tagCell 0))
    (wordHeader : entry ≠ wordCell) (wordTableOther : tagTable ≠ wordCell) (valid : CC.isCallCont k = true) :
    ∃ n, InternalRun ge n (.State procedure writeHigh k e le memory)
      (.State procedure .Sskip k e le effect.after) := by
  have sel : InternalRun ge 1 (.State procedure writeHigh k e le memory) (.State procedure highThen k e le memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ (by
      rw [source.2.2.1]
      simp only [CC.doStep,CC.doEvalExpr,mask]
      rfl)) (.refl _)
  have argsEval : CC.doEvalExprlist ge e le memory highArgs
      [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tptr CC.tvoid,CC.tuchar] =
      some (Arm64PointerWrite.valueArguments entry 8 (.Vptr b o) 3) := by
    simp only [highArgs,entryType,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,entryBinding,value,tag]
    rfl
  have body := helper effect entry sp wordTable tagTable oldSP 8 spPointer spRead wordRoot wordSlot tagRoot tagSlot
    wordHeader wordTableOther (fun _ => rfl) (.Kcall none procedure e le k) rfl
  have call := call_run e le memory effect.after k highArgs _ 53 free argsEval body
  rw [source.2.2.2] at sel
  exact ⟨_,sel.trans call⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpWrite
