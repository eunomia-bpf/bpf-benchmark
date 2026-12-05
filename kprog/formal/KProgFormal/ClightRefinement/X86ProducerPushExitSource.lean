import KProgFormal.ClightRefinement.X86ProducerPushRspStore
import KProgFormal.ClightRefinement.X86ProducerPushMetadataClearAddress
import KProgFormal.ClightRefinement.X86ProducerPushPointerRead
import KProgFormal.ClightRefinement.X86RegisterTagSite
import KProgFormal.ClightRefinement.X86ProducerEffectiveWidth

namespace KProgFormal.ClightRefinement.X86ProducerPushExitSource
open X86ProducerLayout (ge)
open X86ProducerPushBody (handler allocation)

private structure TailParts where
  body : CC.Stmt
  setup : CC.Stmt
  rest : CC.Stmt
  first : CC.Stmt
  second : CC.Stmt
  third : CC.Stmt
  index : CC.Expr

private noncomputable def tailParts : TailParts := by
  run_tac do
    let shape (e : Lean.Expr) (ctor : Lean.Name) (arity : Nat) := do
      let n ← Lean.Meta.withTransparency .all (Lean.Meta.whnf e)
      unless n.isAppOfArity ctor arity do throwError "actual PUSH tail setup changed"
      pure n
    let loop ← shape (← Lean.Elab.Term.elabTerm (← `(X86ProducerPushRspSource.stackTail)) none) ``CC.Stmt.Sloop 2
    let body ← shape loop.getAppArgs[0]! ``CC.Stmt.Ssequence 2
    let setup ← shape body.getAppArgs[0]! ``CC.Stmt.Ssequence 2
    let pair ← shape setup.getAppArgs[1]! ``CC.Stmt.Ssequence 2
    let third ← shape pair.getAppArgs[1]! ``CC.Stmt.Sset 2
    Lean.Elab.Tactic.closeMainGoal `actual_push_tail_setup
      (← Lean.Meta.mkAppM ``TailParts.mk #[loop.getAppArgs[0]!, body.getAppArgs[0]!, body.getAppArgs[1]!,
        setup.getAppArgs[0]!, pair.getAppArgs[0]!, pair.getAppArgs[1]!, third.getAppArgs[1]!])

noncomputable def tailBody : CC.Stmt := tailParts.body
noncomputable def tailSetup : CC.Stmt := tailParts.setup
noncomputable def tailRest : CC.Stmt := tailParts.rest
noncomputable def tailFirst : CC.Stmt := tailParts.first
noncomputable def tailSecond : CC.Stmt := tailParts.second
noncomputable def tailThird : CC.Stmt := tailParts.third
noncomputable def tailIndex : CC.Expr := tailParts.index

theorem tail_source : X86ProducerPushRspSource.stackTail = .Sloop tailBody .Sbreak ∧
    tailBody = .Ssequence tailSetup tailRest ∧
    tailSetup = .Ssequence tailFirst (.Ssequence tailSecond tailThird) ∧
    tailFirst = .Sset X86_program_profile_bpf._t'258 X86ProducerPushRspSource.headerRead ∧
    tailSecond = .Sset X86_program_profile_bpf._t'259
      (X86ProducerPushRspAddress.pointer X86_program_profile_bpf._t'258) ∧
    tailThird = .Sset X86_program_profile_bpf.___x86_sv_at tailIndex := ⟨rfl,rfl,rfl,rfl,rfl,rfl⟩

noncomputable def tailFirstTemps (le : CC.TempEnv) (cells : CC.Block) : CC.TempEnv :=
  le.set X86_program_profile_bpf._t'258 (.Vptr cells 0)
noncomputable def tailReadTemps (le : CC.TempEnv) (cells : CC.Block) : CC.TempEnv :=
  (tailFirstTemps le cells).set X86_program_profile_bpf._t'259 (.Vlong X86ProducerPushRspStore.nextRsp)
noncomputable def tailTemps (le : CC.TempEnv) (cells : CC.Block) : CC.TempEnv :=
  (tailReadTemps le cells).set X86_program_profile_bpf.___x86_sv_at (.Vlong (40#64))

/-- The actual three tail assignments preserve the complete current memory. -/
theorem tail_setup (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (binding cells : CC.Block)
    (bound : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (header : CC.Mem.load CC.Mptr memory binding 0 = some (.Vptr cells 0))
    (rsp : CC.Mem.load CC.Mptr memory cells 64 = some (.Vlong X86ProducerPushRspStore.nextRsp)) :
    InternalRun ge 7 (.State handler tailSetup k e le memory)
      (.State handler .Sskip k e (tailTemps le cells) memory) := by
  have h1 := X86ProducerPushRspAddress.header_value e le memory binding cells bound header
  have pointer : (tailFirstTemps le cells).get X86_program_profile_bpf._t'258 = some (.Vptr cells 0) :=
    CC.PTree.gss _ _ _
  have h2 := X86ProducerPushPointerRead.scalar e (tailFirstTemps le cells) memory cells _ _ pointer rsp
  have word : (tailReadTemps le cells).get X86_program_profile_bpf._t'259 =
      some (.Vlong X86ProducerPushRspStore.nextRsp) := CC.PTree.gss _ _ _
  have index : CC.doEvalExpr ge e (tailReadTemps le cells) memory tailIndex = some (.Vlong (40#64)) := by
    simp only [tailIndex, tailParts, CC.doEvalExpr, word]
    rfl
  dsimp only [tailFirstTemps, tailReadTemps] at h2 index
  apply internalRun_of_steps
  all_goals simp only [steps, InternalPath, InternalState, CC.doStep, tail_source.2.2.1,
    tail_source.2.2.2.1, tail_source.2.2.2.2.1, tail_source.2.2.2.2.2,
    h1, h2, index, tailTemps, tailReadTemps, tailFirstTemps, CC.E0, CC.Eapp, List.nil_append, true_and]

/-- The genuine sequence and loop frames enter the actual tail setup. -/
theorem enter_tail (binding : CC.Block) (k : CC.Cont) (memory current : CC.Mem)
    (e : CC.Env) (le : CC.TempEnv) :
    InternalRun ge 3 (.State handler .Sskip (X86ProducerPushRspSource.control binding k memory) e le current)
      (.State handler tailSetup
        (.Kseq tailRest (.Kloop1 tailBody .Sbreak (X86ProducerPushRspSource.returnControl binding k memory))) e le current) := by
  apply internalRun_of_steps
  all_goals simp only [steps, InternalPath, InternalState, CC.doStep, X86ProducerPushRspSource.control,
    tail_source.1, tail_source.2.1, CC.E0, CC.Eapp, List.nil_append, true_and]

/-- Execute the original tail entry and setup with the reached current heap. -/
theorem tail_prefix (binding cells : CC.Block) (k : CC.Cont) (memory current : CC.Mem)
    (e : CC.Env) (le : CC.TempEnv)
    (bound : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (header : CC.Mem.load CC.Mptr current binding 0 = some (.Vptr cells 0))
    (rsp : CC.Mem.load CC.Mptr current cells 64 = some (.Vlong X86ProducerPushRspStore.nextRsp)) :
    InternalRun ge 11 (.State handler .Sskip (X86ProducerPushRspSource.control binding k memory) e le current)
      (.State handler tailRest (.Kloop1 tailBody .Sbreak (X86ProducerPushRspSource.returnControl binding k memory))
        e (tailTemps le cells) current) := by
  have entered := enter_tail binding k memory current e le
  have setup := tail_setup e le current
    (.Kseq tailRest (.Kloop1 tailBody .Sbreak (X86ProducerPushRspSource.returnControl binding k memory)))
    binding cells bound header rsp
  exact entered.trans (setup.trans (.step trivial (CC.doStep_sound ge _ _ _ rfl) (.refl _)))

private structure TailTagParts where
  select : CC.Stmt
  copy : CC.Stmt
  after : CC.Stmt
  call : CC.Stmt
  widen : CC.Stmt
  normalize : CC.Stmt
  rest : CC.Stmt

private noncomputable def tailTagParts : TailTagParts := by
  run_tac do
    let shape (e : Lean.Expr) (ctor : Lean.Name) (arity : Nat) := do
      let n ← Lean.Meta.withTransparency .all (Lean.Meta.whnf e)
      unless n.isAppOfArity ctor arity do throwError "actual PUSH tail tag selection changed"
      pure n
    let rest ← shape (← Lean.Elab.Term.elabTerm (← `(tailRest)) none) ``CC.Stmt.Ssequence 2
    let tag ← shape rest.getAppArgs[0]! ``CC.Stmt.Ssequence 2
    let select ← shape tag.getAppArgs[0]! ``CC.Stmt.Sifthenelse 3
    let branch ← shape select.getAppArgs[2]! ``CC.Stmt.Ssequence 2
    let after ← shape rest.getAppArgs[1]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_push_tail_tag_selection
      (← Lean.Meta.mkAppM ``TailTagParts.mk #[tag.getAppArgs[0]!, tag.getAppArgs[1]!, rest.getAppArgs[1]!,
        branch.getAppArgs[0]!, branch.getAppArgs[1]!, after.getAppArgs[0]!, after.getAppArgs[1]!])

noncomputable def tailTagCall : CC.Stmt := tailTagParts.call
noncomputable def tailTagControl (k : CC.Cont) : CC.Cont :=
  .Kseq tailTagParts.widen (.Kseq tailTagParts.copy (.Kseq tailTagParts.after k))

/-- The actual non-RSP tag selection reaches its genuine helper call. -/
theorem tail_tag_entry (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (source : le.get X86_program_profile_bpf._src = some (.Vint (3#32))) :
    InternalRun ge 4 (.State handler tailRest k e le memory)
      (.State handler tailTagCall (tailTagControl k) e le memory) := by
  have condition : CC.doEvalExpr ge e le memory
      (.Ebinop .Oeq (.Etempvar X86_program_profile_bpf._src CC.tuchar)
        (.Econst_int (CC.Integers.Int.repr 4) CC.tuint) CC.tint) = some (.Vint (0#32)) := by
    simp only [CC.doEvalExpr, source]
    rfl
  have falseCondition : CC.Cop.boolVal (.Vint (0#32)) CC.tint memory = some false := rfl
  apply internalRun_of_steps
  all_goals simp only [steps, InternalPath, InternalState, CC.doStep, tailRest, tailParts,
    tailTagCall, tailTagControl, tailTagParts, CC.typeof, condition, falseCondition, Bool.false_eq_true, ite_false,
    CC.E0, CC.Eapp, List.nil_append, true_and]
  all_goals rfl

theorem tail_tag_call_source : tailTagCall =
    X86RegisterTagSite.statement X86_program_profile_bpf._t'58 X86_program_profile_bpf._src := rfl

/-- The selected original tag helper returns the current register-3 tag and
preserves the complete heap at the actual tail continuation. -/
theorem tail_tag_execute (layout : X86RegisterReadValue.Layout ge)
    (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (binding cells helper : CC.Block) (tag : BitVec 8)
    (source : le.get X86_program_profile_bpf._src = some (.Vint (3#32)))
    (bound : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (lookup : CC.Genv.findSymbol ge.genv_genv X86_program_profile_bpf._x86_sim_inline_reg_tag = some helper ∧
      CC.Genv.findFunctPtr ge.genv_genv helper =
        some (.Internal X86_program_profile_bpf.f_x86_sim_inline_reg_tag))
    (unshadowed : e.get X86_program_profile_bpf._x86_sim_inline_reg_tag = none)
    (header : CC.Mem.load CC.Mptr memory binding 0 = some (.Vptr cells 0))
    (current : CC.Mem.load .Mint8unsigned memory cells 56 = some (X86Width.argument tag)) :
    InternalRun ge 27 (.State handler tailRest k e le memory)
      (.State handler .Sskip (tailTagControl k) e
        (le.set X86_program_profile_bpf._t'58 (X86Width.argument tag)) memory) := by
  have entered := tail_tag_entry e le memory k source
  have called := X86RegisterTagSite.execute ge layout handler e le (tailTagControl k) memory
    X86_program_profile_bpf._t'58 X86_program_profile_bpf._src (3 : Fin 16) tag
    binding cells helper 0 0 source bound lookup unshadowed header current
  rw [← tail_tag_call_source] at called
  exact entered.trans called

noncomputable def tailAfterTag : CC.Stmt := tailTagParts.rest
noncomputable def tailScalarTemps (le : CC.TempEnv) : CC.TempEnv :=
  ((le.set X86_program_profile_bpf._t'57 (.Vint 0)).set
    X86_program_profile_bpf.___x86_sv_tag (.Vint 0)).set
    X86_program_profile_bpf.___x86_sv_tag (.Vint (9#32))

/-- The actual scalar tag result is copied, narrowed and normalized to tag 9. -/
theorem tail_tag_scalar (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (read : le.get X86_program_profile_bpf._t'58 = some (.Vint 0)) :
    InternalRun ge 9 (.State handler .Sskip (tailTagControl k) e le memory)
      (.State handler tailAfterTag k e (tailScalarTemps le) memory) := by
  have widen : CC.Cop.semCast (.Vint 0) CC.tuchar CC.tuint memory = some (.Vint 0) := rfl
  have narrow : CC.Cop.semCast (.Vint 0) CC.tuint CC.tuchar memory = some (.Vint 0) := rfl
  have nine : CC.Cop.semCast (.Vint (CC.Integers.Int.repr 9)) CC.tuint CC.tuchar memory = some (.Vint (9#32)) := rfl
  have compare : CC.Cop.semBinaryOperation ge.genv_cenv .Oeq (.Vint 0) CC.tuchar
      (.Vint (CC.Integers.Int.repr 0)) CC.tuint memory = some (.Vint (1#32)) := rfl
  have selected : CC.Cop.boolVal (.Vint (1#32)) CC.tint memory = some true := rfl
  apply internalRun_of_steps
  all_goals simp only [steps, InternalPath, InternalState, CC.doStep, tailTagControl, tailTagParts,
    tailAfterTag, tailScalarTemps, CC.doEvalExpr, CC.typeof, read, CC.PTree.gss, CC.PTree.gso,
    widen, narrow, nine, compare, selected, ite_true,
    CC.E0, CC.Eapp, List.nil_append, true_and]
  all_goals rfl

/-- The exported PUSH tail reaches scalar normalization with its complete heap. -/
theorem tail_scalar_prefix (layout : X86RegisterReadValue.Layout ge)
    (binding cells helper : CC.Block) (k : CC.Cont) (frame memory : CC.Mem)
    (e : CC.Env) (le : CC.TempEnv)
    (source : le.get X86_program_profile_bpf._src = some (.Vint (3#32)))
    (bound : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (header : CC.Mem.load CC.Mptr memory binding 0 = some (.Vptr cells 0))
    (rsp : CC.Mem.load CC.Mptr memory cells 64 = some (.Vlong X86ProducerPushRspStore.nextRsp))
    (lookup : CC.Genv.findSymbol ge.genv_genv X86_program_profile_bpf._x86_sim_inline_reg_tag = some helper ∧
      CC.Genv.findFunctPtr ge.genv_genv helper =
        some (.Internal X86_program_profile_bpf.f_x86_sim_inline_reg_tag))
    (unshadowed : e.get X86_program_profile_bpf._x86_sim_inline_reg_tag = none)
    (tag : CC.Mem.load .Mint8unsigned memory cells 56 = some (X86Width.argument (0#8))) :
    InternalRun ge 47
      (.State handler .Sskip (X86ProducerPushRspSource.control binding k frame) e le memory)
      (.State handler tailAfterTag
        (.Kloop1 tailBody .Sbreak (X86ProducerPushRspSource.returnControl binding k frame)) e
        (tailScalarTemps ((tailTemps le cells).set X86_program_profile_bpf._t'58
          (X86Width.argument (0#8)))) memory) := by
  have entered := tail_prefix binding cells k frame memory e le bound header rsp
  have source' : (tailTemps le cells).get X86_program_profile_bpf._src = some (.Vint (3#32)) := by
    exact (CC.PTree.gso _ _ _ _ (by decide +kernel)).trans
      ((CC.PTree.gso _ _ _ _ (by decide +kernel)).trans
        ((CC.PTree.gso _ _ _ _ (by decide +kernel)).trans source))
  have bound' : (tailTemps le cells).get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0) := by
    exact (CC.PTree.gso _ _ _ _ (by decide +kernel)).trans
      ((CC.PTree.gso _ _ _ _ (by decide +kernel)).trans
        ((CC.PTree.gso _ _ _ _ (by decide +kernel)).trans bound))
  have called := tail_tag_execute layout e (tailTemps le cells) memory
    (.Kloop1 tailBody .Sbreak (X86ProducerPushRspSource.returnControl binding k frame))
    binding cells helper (0#8) source' bound' lookup unshadowed header tag
  have normalized := tail_tag_scalar e
    ((tailTemps le cells).set X86_program_profile_bpf._t'58 (X86Width.argument (0#8))) memory
    (.Kloop1 tailBody .Sbreak (X86ProducerPushRspSource.returnControl binding k frame))
    (by exact CC.PTree.gss ..)
  exact (entered.trans called).trans normalized

private structure TailReloadParts where
  first : CC.Stmt
  second : CC.Stmt
  guard : CC.Stmt
  choice : CC.Stmt

private noncomputable def tailReloadParts : TailReloadParts := by
  run_tac do
    let shape (e : Lean.Expr) := do
      let n ← Lean.Meta.withTransparency .all (Lean.Meta.whnf e)
      unless n.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual PUSH tail reload changed"
      pure n
    let outer ← shape (← Lean.Elab.Term.elabTerm (← `(tailAfterTag)) none)
    let reload ← shape outer.getAppArgs[0]!
    let rest ← shape reload.getAppArgs[1]!
    Lean.Elab.Tactic.closeMainGoal `actual_push_tail_reload
      (← Lean.Meta.mkAppM ``TailReloadParts.mk
        #[reload.getAppArgs[0]!, rest.getAppArgs[0]!, rest.getAppArgs[1]!, outer.getAppArgs[1]!])

noncomputable def tailRspGuard : CC.Stmt := tailReloadParts.guard
noncomputable def tailPointerChoice : CC.Stmt := tailReloadParts.choice
noncomputable def tailRspTemps (le : CC.TempEnv) (cells : CC.Block) : CC.TempEnv :=
  (le.set X86_program_profile_bpf._t'256 (.Vptr cells 0)).set
    X86_program_profile_bpf._t'257 (.Vlong X86ProducerPushRspStore.nextRsp)

theorem tail_rsp_source : tailAfterTag = .Ssequence
    (.Ssequence (.Sset X86_program_profile_bpf._t'256 X86ProducerPushRspSource.headerRead)
      (.Ssequence (.Sset X86_program_profile_bpf._t'257
        (X86ProducerPushRspAddress.pointer X86_program_profile_bpf._t'256)) tailRspGuard))
    tailPointerChoice := rfl

/-- Reload the current RSP through the original binding and register cell. -/
theorem tail_rsp_reload (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (binding cells : CC.Block)
    (bound : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (header : CC.Mem.load CC.Mptr memory binding 0 = some (.Vptr cells 0))
    (rsp : CC.Mem.load CC.Mptr memory cells 64 = some (.Vlong X86ProducerPushRspStore.nextRsp)) :
    InternalRun ge 7 (.State handler tailAfterTag k e le memory)
      (.State handler tailRspGuard (.Kseq tailPointerChoice k) e (tailRspTemps le cells) memory) := by
  have h1 := X86ProducerPushRspAddress.header_value e le memory binding cells bound header
  have pointer : (le.set X86_program_profile_bpf._t'256 (.Vptr cells 0)).get
      X86_program_profile_bpf._t'256 = some (.Vptr cells 0) := CC.PTree.gss _ _ _
  have h2 := X86ProducerPushPointerRead.scalar e
    (le.set X86_program_profile_bpf._t'256 (.Vptr cells 0)) memory cells _ _ pointer rsp
  apply internalRun_of_steps
  all_goals simp only [steps, InternalPath, InternalState, CC.doStep, tail_rsp_source, tailRspTemps,
    h1, h2, CC.E0, CC.Eapp, List.nil_append, true_and]

noncomputable def tailBound : CC.Expr :=
  match tailRspGuard with | .Sifthenelse condition _ _ => condition | _ => .Econst_int 0 CC.tint
noncomputable def tailWidthSetup : CC.Stmt :=
  match tailRspGuard with | .Sifthenelse _ yes _ => yes | _ => .Sskip
noncomputable def tailWidthAbsent : CC.Stmt :=
  match tailRspGuard with | .Sifthenelse _ _ no => no | _ => .Sskip

theorem tail_bound_source : tailRspGuard =
    .Sifthenelse tailBound tailWidthSetup tailWidthAbsent := rfl

/-- The reloaded scalar RSP satisfies the original signed interval bound. -/
theorem tail_rsp_bound (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (index : le.get X86_program_profile_bpf.___x86_sv_at = some (.Vlong (40#64)))
    (rsp : le.get X86_program_profile_bpf._t'257 = some (.Vlong X86ProducerPushRspStore.nextRsp)) :
    InternalRun ge 1 (.State handler tailRspGuard k e le memory)
      (.State handler tailWidthSetup k e le memory) := by
  have value : CC.doEvalExpr ge e le memory tailBound = some (.Vint (1#32)) := by
    simp only [tailBound, tailRspGuard, tailReloadParts, CC.doEvalExpr, index, rsp]
    rfl
  apply internalRun_of_steps
  all_goals simp only [steps, InternalPath, InternalState, CC.doStep, tail_bound_source, value]
  all_goals trivial

noncomputable def tailWidthSave : CC.Stmt :=
  match tailWidthSetup with | .Ssequence _ save => save | _ => .Sskip
noncomputable def tailWidthTemps (le : CC.TempEnv) : CC.TempEnv :=
  (le.set X86_program_profile_bpf._t'61 (.Vint (8#32))).set X86_program_profile_bpf._t'60 (.Vint (1#32))

theorem tail_width_source : tailWidthSetup = .Ssequence
    (X86ProducerEffectiveWidth.statement X86_program_profile_bpf._t'61
      X86_program_profile_bpf.___x86_l_pp_width) tailWidthSave := rfl

/-- The actual width call and comparison select the original pointer branch. -/
theorem tail_width_execute (frame memory : CC.Mem) (le : CC.TempEnv) (k : CC.Cont)
    (read : le.get X86_program_profile_bpf.___x86_l_pp_width = some (.Vint (8#32))) :
    InternalRun ge 11 (.State handler tailWidthSetup k (X86ProducerPushBody.allocation frame).1 le memory)
      (.State handler .Sskip k (X86ProducerPushBody.allocation frame).1 (tailWidthTemps le) memory) := by
  have opened : InternalRun ge 1
      (.State handler tailWidthSetup k (X86ProducerPushBody.allocation frame).1 le memory)
      (.State handler (X86ProducerEffectiveWidth.statement X86_program_profile_bpf._t'61
        X86_program_profile_bpf.___x86_l_pp_width) (.Kseq tailWidthSave k)
        (X86ProducerPushBody.allocation frame).1 le memory) := by
    rw [tail_width_source]
    exact .step trivial (CC.doStep_sound ge _ _ _ rfl) (.refl _)
  have called := X86ProducerEffectiveWidth.invoke frame memory le (.Kseq tailWidthSave k)
    X86_program_profile_bpf._t'61 X86_program_profile_bpf.___x86_l_pp_width read
  have compare : CC.Cop.semBinaryOperation ge.genv_cenv .Oeq (.Vint (8#32)) CC.tuchar
      (.Vint (CC.Integers.Int.repr 8)) CC.tuint memory = some (.Vint (1#32)) := rfl
  have cast : CC.Cop.semCast (.Vint (1#32)) CC.tint CC.tbool memory = some (.Vint (1#32)) := rfl
  have saved : InternalRun ge 2
      (.State handler .Sskip (.Kseq tailWidthSave k) (X86ProducerPushBody.allocation frame).1
        (le.set X86_program_profile_bpf._t'61 (.Vint (8#32))) memory)
      (.State handler .Sskip k (X86ProducerPushBody.allocation frame).1 (tailWidthTemps le) memory) := by
    apply internalRun_of_steps
    all_goals simp only [steps, InternalPath, InternalState, CC.doStep, tailWidthSave,
      tailWidthSetup, tailRspGuard, tailReloadParts, CC.doEvalExpr, CC.PTree.gss, CC.typeof,
      tailWidthTemps, compare, cast, CC.E0, CC.Eapp, List.nil_append, true_and]
    all_goals rfl
  exact (opened.trans called).trans saved

/-- Original RSP reload, signed guard and width call reach pointer selection. -/
theorem tail_to_pointer (frame memory : CC.Mem) (le : CC.TempEnv) (k : CC.Cont)
    (binding cells : CC.Block)
    (bound : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (header : CC.Mem.load CC.Mptr memory binding 0 = some (.Vptr cells 0))
    (rsp : CC.Mem.load CC.Mptr memory cells 64 = some (.Vlong X86ProducerPushRspStore.nextRsp))
    (index : le.get X86_program_profile_bpf.___x86_sv_at = some (.Vlong (40#64)))
    (width : le.get X86_program_profile_bpf.___x86_l_pp_width = some (.Vint (8#32))) :
    InternalRun ge 20 (.State handler tailAfterTag k (allocation frame).1 le memory)
      (.State handler tailPointerChoice k (allocation frame).1
        (tailWidthTemps (tailRspTemps le cells)) memory) := by
  have reload := tail_rsp_reload (allocation frame).1 le memory k binding cells bound header rsp
  have current : (tailRspTemps le cells).get X86_program_profile_bpf._t'257 =
      some (.Vlong X86ProducerPushRspStore.nextRsp) := CC.PTree.gss _ _ _
  have ids : X86_program_profile_bpf.___x86_sv_at ≠ X86_program_profile_bpf._t'257 ∧
      X86_program_profile_bpf.___x86_sv_at ≠ X86_program_profile_bpf._t'256 ∧
      X86_program_profile_bpf.___x86_l_pp_width ≠ X86_program_profile_bpf._t'257 ∧
      X86_program_profile_bpf.___x86_l_pp_width ≠ X86_program_profile_bpf._t'256 := by decide +kernel
  have index' : (tailRspTemps le cells).get X86_program_profile_bpf.___x86_sv_at = some (.Vlong (40#64)) := by
    exact (CC.PTree.gso _ _ _ _ (Ne.symm ids.1)).trans
      ((CC.PTree.gso _ _ _ _ (Ne.symm ids.2.1)).trans index)
  have width' : (tailRspTemps le cells).get X86_program_profile_bpf.___x86_l_pp_width = some (.Vint (8#32)) := by
    exact (CC.PTree.gso _ _ _ _ (Ne.symm ids.2.2.1)).trans
      ((CC.PTree.gso _ _ _ _ (Ne.symm ids.2.2.2)).trans width)
  have checked := tail_rsp_bound (allocation frame).1 (tailRspTemps le cells) memory (.Kseq tailPointerChoice k) index' current
  have called := tail_width_execute frame memory (tailRspTemps le cells) (.Kseq tailPointerChoice k) width'
  have entered : InternalRun ge 1
      (.State handler .Sskip (.Kseq tailPointerChoice k) (allocation frame).1
        (tailWidthTemps (tailRspTemps le cells)) memory)
      (.State handler tailPointerChoice k (allocation frame).1
        (tailWidthTemps (tailRspTemps le cells)) memory) :=
    .step trivial (CC.doStep_sound ge _ _ _ rfl) (.refl _)
  exact ((reload.trans checked).trans called).trans entered

private structure TailPointerParts where
  condition : CC.Expr
  select : CC.Stmt
  copy : CC.Stmt
  stores : CC.Stmt
  alternative : CC.Stmt

private noncomputable def tailPointerParts : TailPointerParts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual PUSH pointer selection changed"
      pure node.getAppArgs
    let choice ← peel (← Lean.Elab.Term.elabTerm (← `(tailPointerChoice)) none) ``CC.Stmt.Sifthenelse 3
    let yes ← peel choice[1]! ``CC.Stmt.Ssequence 2
    let reads ← peel yes[0]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_push_pointer_selection
      (← Lean.Meta.mkAppM ``TailPointerParts.mk #[choice[0]!,reads[0]!,reads[1]!,yes[1]!,choice[2]!])

private def cachePointerPart (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_push_pointer_part
    (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def tailPointerCondition : CC.Expr := by run_tac cachePointerPart (← `(tailPointerParts.condition))
private noncomputable def tailPointerSelect : CC.Stmt := by run_tac cachePointerPart (← `(tailPointerParts.select))
private noncomputable def tailPointerCopy : CC.Stmt := by run_tac cachePointerPart (← `(tailPointerParts.copy))
noncomputable def tailPointerStores : CC.Stmt := by run_tac cachePointerPart (← `(tailPointerParts.stores))
private noncomputable def tailPointerAlternative : CC.Stmt := by run_tac cachePointerPart (← `(tailPointerParts.alternative))

theorem tail_pointer_source : tailPointerChoice = .Sifthenelse tailPointerCondition
    (.Ssequence (.Ssequence tailPointerSelect tailPointerCopy) tailPointerStores) tailPointerAlternative := rfl

noncomputable def tailPointerTemps (le : CC.TempEnv) (cells : CC.Block) (word : BitVec 64) : CC.TempEnv :=
  (((((le.set X86_program_profile_bpf._t'252 (.Vptr cells 0)).set
    X86_program_profile_bpf._t'253 (.Vlong word)).set X86_program_profile_bpf._t'59 (.Vlong word)).set
    X86_program_profile_bpf._t'59 (.Vlong word)).set X86_program_profile_bpf.___x86_sv_pointer (.Vlong word))

/-- The original pointer branch reads source register 3 and reaches the original stores. -/
theorem tail_pointer_select (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (binding cells : CC.Block) (word : BitVec 64)
    (chosen : le.get X86_program_profile_bpf._t'60 = some (.Vint (1#32)))
    (source : le.get X86_program_profile_bpf._src = some (.Vint (3#32)))
    (bound : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (header : CC.Mem.load CC.Mptr memory binding 0 = some (.Vptr cells 0))
    (current : CC.Mem.load CC.Mptr memory cells 48 = some (.Vlong word)) :
    InternalRun ge 18 (.State handler tailPointerChoice k e le memory)
      (.State handler tailPointerStores k e (tailPointerTemps le cells word) memory) := by
  have tableAddress := X86RegisterReadValue.table_address ge X86ProducerPushReadValue.layout binding 0
  have valueAddress := X86RegisterReadValue.value_address ge X86ProducerPushReadValue.layout cells (48#64)
  have pointerAddress := X86RegisterReadValue.pointer_address ge X86ProducerPushReadValue.layout cells (48#64)
  have add := X86RegisterReadValue.cell_add ge X86ProducerPushReadValue.layout memory cells 0 (3 : Fin 16)
  change CC.lvalOfField ge (.Tstruct X86_program_profile_bpf._x86_sim_inline_bindings CC.noattr)
    X86_program_profile_bpf._cells (.Vptr binding (0#64)) = some (binding,(0#64),.Full) at tableAddress
  change CC.Cop.semAdd ge.genv_cenv (.Vptr cells (0#64))
    (.Tpointer (.Tstruct X86_program_profile_bpf._x86_sim_gpr_cell CC.noattr) CC.noattr)
    (.Vint (3#32)) CC.tuchar memory = some (.Vptr cells (48#64)) at add
  dsimp only [CC.tuchar] at add
  have structAccess (name : CC.Ident) : CC.accessMode (.Tstruct name CC.noattr) = .By_copy := rfl
  have unionAccess : CC.accessMode (.Tunion X86_program_profile_bpf._x86_sim_gpr CC.noattr) = .By_copy := rfl
  have ptrAccess (ty : CC.Ty) : CC.accessMode (.Tpointer ty CC.noattr) = .By_value CC.Mptr := rfl
  rw [tail_pointer_source]
  apply internalRun_of_steps
  all_goals simp +decide [steps, InternalPath, InternalState, CC.doStep,
    tailPointerCondition,tailPointerSelect,tailPointerCopy,tailPointerTemps,
    CC.doEvalExpr,CC.doDerefLoc,CC.typeof,CC.tptr,CC.PTree.gss,CC.PTree.gso,
    chosen,source,bound,header,current,tableAddress,valueAddress,pointerAddress,CC.Mem.loadv,
    X86RegisterReadValue.table_address ge X86ProducerPushReadValue.layout,
    X86RegisterReadValue.value_address ge X86ProducerPushReadValue.layout,
    X86RegisterReadValue.pointer_address ge X86ProducerPushReadValue.layout,
    X86RegisterReadEntry.byte_long_cast,X86RegisterReadEntry.byte_cast,
    add,structAccess,unionAccess,ptrAccess,
    CC.Cop.semBinaryOperation,CC.Cop.semCmp,CC.Cop.classifyCmp,
    CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,
    CC.Integers.Int.cmpu,CC.Integers.Int.cmp,CC.Integers.Int64.cmpu,CC.Integers.Int64.cmp,
    CC.Integers.MI.cmpu,CC.Integers.MI.cmp,CC.Integers.Ptrofs.unsigned,CC.Integers.MI.unsigned,
    CC.Integers.Int.zero_ext,CC.Integers.MI.zero_ext,
    CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,CC.Cop.castIntLong,
    CC.Cop.boolVal,CC.Cop.classifyBool,CC.typeconv,CC.removeAttributes,CC.tattr,
    CC.tuchar,CC.tuint,CC.tint,CC.tulong,CC.Integers.Int.eq,CC.Integers.MI.eq,
    CC.Integers.Int.zero,CC.Integers.MI.zero,CC.Integers.Int.one,CC.Integers.MI.one,
    CC.Integers.Int.repr,CC.Integers.MI.repr,CC.Val.ofBool,CC.Val.Vtrue,CC.Val.Vfalse,
    CC.Eapp,CC.E0]

/-- Select the original slot-5 volatile pointer write from the six store branches. -/
noncomputable def tailPointerWrite : CC.Stmt := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual PUSH pointer write changed"
      pure node.getAppArgs
    let mut rest ← Lean.Elab.Term.elabTerm (← `(tailPointerStores)) none
    for _ in [:5] do
      let seq ← peel rest ``CC.Stmt.Ssequence 2
      rest := seq[1]!
    let loop ← peel rest ``CC.Stmt.Sloop 2
    let branch ← peel loop[0]! ``CC.Stmt.Sifthenelse 3
    let body ← peel branch[1]! ``CC.Stmt.Ssequence 2
    let write ← peel body[0]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_push_pointer_write write[1]!

/-- The original pointer write stores the selected payload in the reached heap. -/
theorem tail_pointer_store (e : CC.Env) (le : CC.TempEnv)
    (before after : CC.Mem) (k : CC.Cont) (block : CC.Block)
    (offset : CC.Integers.Ptrofs) (word : BitVec 64)
    (pointer : le.get X86_program_profile_bpf._t'236 = some (.Vptr block offset))
    (payload : le.get X86_program_profile_bpf.___x86_sv_pointer = some (.Vlong word))
    (nonvolatile : ge.genv_genv.toSenv.block_is_volatile block = false)
    (written : CC.Mem.store .Mint64 before block (CC.Integers.Ptrofs.unsigned offset)
      (.Vlong word) = some after) :
    CC.Step2 ge (.State handler tailPointerWrite k e le before) CC.E0
      (.State handler .Sskip k e le after) := by
  change CC.Step2 ge (.State handler (.Sbuiltin none (.EF_vstore .Mint64)
    [CC.tptr (CC.tvolatile (CC.tptr CC.tvoid)), CC.tvolatile (CC.tptr CC.tvoid)]
    [.Eaddrof (.Ederef (.Etempvar X86_program_profile_bpf._t'236
      (CC.tptr (CC.tvolatile (CC.tptr CC.tvoid)))) (CC.tvolatile (CC.tptr CC.tvoid)))
      (CC.tptr (CC.tvolatile (CC.tptr CC.tvoid))),
     .Etempvar X86_program_profile_bpf.___x86_sv_pointer (CC.tptr CC.tvoid)]) k e le before) CC.E0
    (.State handler .Sskip k e le after)
  apply CC.Step.builtin (vargs := [.Vptr block offset, .Vlong word]) (vres := .Vundef)
  · apply CC.doEvalExprlist_sound
    simp only [CC.doEvalExprlist, CC.doEvalExpr, CC.doEvalLvalue, pointer, payload]
    rfl
  · exact CC.VolatileStoreSem.intro _ _ _ _ _ _ _
      (.nonvol _ _ _ _ _ _ nonvolatile written)

/-- Actual address selection and writable rights construct the original pointer write. -/
theorem tail_pointer_write_execute (e : CC.Env) (le : CC.TempEnv)
    (memory : CC.Mem) (k : CC.Cont) (binding block : CC.Block)
    (offset : CC.Integers.Ptrofs) (word : BitVec 64)
    (bound : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (read : CC.Mem.load CC.Mptr memory binding 56 = some (.Vptr block offset))
    (payload : le.get X86_program_profile_bpf.___x86_sv_pointer = some (.Vlong word))
    (nonvolatile : ge.genv_genv.toSenv.block_is_volatile block = false)
    (writable : CC.Mem.validAccess memory .Mint64 block
      (CC.Integers.Ptrofs.unsigned offset) .Writable = true) :
    ∃ after, CC.Mem.store .Mint64 memory block (CC.Integers.Ptrofs.unsigned offset)
      (.Vlong word) = some after ∧
    CC.Star (CC.Step2 ge)
      (.State handler X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_67 k e le memory) CC.E0
      (.State handler .Sskip k e (le.set X86_program_profile_bpf._t'236 (.Vptr block offset)) after) ∧
    CC.Mem.load .Mint64 after block (CC.Integers.Ptrofs.unsigned offset) = some (.Vlong word) := by
  obtain ⟨after, stored⟩ : ∃ after, CC.Mem.store .Mint64 memory block
      (CC.Integers.Ptrofs.unsigned offset) (.Vlong word) = some after := by
    simp only [CC.Mem.store, writable, ite_true]
    exact ⟨_, rfl⟩
  have eval := X86ProducerPushMetadataClearAddress.pointer_value e le memory binding block offset bound read
  have source : X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_67 = .Ssequence
      (.Sset X86_program_profile_bpf._t'236 X86ProducerPushMetadataClearSource.pointerExpression)
      tailPointerWrite := rfl
  have entered : InternalRun ge 3
      (.State handler X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_67 k e le memory)
      (.State handler tailPointerWrite k e
        (le.set X86_program_profile_bpf._t'236 (.Vptr block offset)) memory) := by
    rw [source]
    apply internalRun_of_steps
    all_goals simp only [steps, InternalPath, InternalState, CC.doStep, eval,
      CC.E0, CC.Eapp, List.nil_append, true_and]
  have payload' : (le.set X86_program_profile_bpf._t'236 (.Vptr block offset)).get
      X86_program_profile_bpf.___x86_sv_pointer = some (.Vlong word) := by
    simpa +decide only [CC.PTree.gso] using payload
  have written := tail_pointer_store e (le.set X86_program_profile_bpf._t'236 (.Vptr block offset))
    memory after k block offset word (CC.PTree.gss ..) payload' nonvolatile stored
  have storedRun : CC.Star (CC.Step2 ge)
      (.State handler tailPointerWrite k e (le.set X86_program_profile_bpf._t'236 (.Vptr block offset)) memory) CC.E0
      (.State handler .Sskip k e (le.set X86_program_profile_bpf._t'236 (.Vptr block offset)) after) :=
    .step _ _ _ _ _ _ written (.refl _) rfl
  exact ⟨after, stored, star_trans entered.sound storedRun, CC.Mem.load_store_same stored⟩

/-- The final assignment of the original slot-5 shared tag-word body. -/
noncomputable def tailTagWrite : CC.Stmt := by
  run_tac do
    let mut rest ← Lean.Elab.Term.elabTerm
      (← `(X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_68)) none
    for _ in [:4] do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf rest)
      unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do
        throwError "actual PUSH tag-word write changed"
      rest := node.getAppArgs[1]!
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf rest)
    unless node.isAppOfArity ``CC.Stmt.Sassign 2 do
      throwError "actual PUSH tag-word assignment changed"
    Lean.Elab.Tactic.closeMainGoal `actual_push_tag_write node

/-- The actual tag-word assignment stores the reached normalized word. -/
theorem tail_tag_store (e : CC.Env) (le : CC.TempEnv)
    (before after : CC.Mem) (k : CC.Cont) (block : CC.Block) (word : BitVec 64)
    (pointer : le.get X86_program_profile_bpf._t'234 = some (.Vptr block 0))
    (payload : le.get X86_program_profile_bpf.___x86_nb_w__11 = some (.Vlong word))
    (written : CC.Mem.store .Mint64 before block 0 (.Vlong word) = some after) :
    InternalRun ge 1 (.State handler tailTagWrite k e le before)
      (.State handler .Sskip k e le after) := by
  have source : tailTagWrite = .Sassign
      (.Ederef (.Ebinop .Oadd (.Etempvar X86_program_profile_bpf._t'234 (CC.tptr CC.tulong))
        (.Ebinop .Oshr (.Econst_int (CC.Integers.Int.repr 5) CC.tint)
          (.Econst_int (CC.Integers.Int.repr 4) CC.tint) CC.tint) (CC.tptr CC.tulong)) CC.tulong)
      (.Etempvar X86_program_profile_bpf.___x86_nb_w__11 CC.tulong) := rfl
  refine .step trivial ?_ (.refl _)
  rw [source]
  apply CC.Step.assign
  · apply CC.doEvalLvalue_sound
    simp only [CC.doEvalLvalue, CC.doEvalExpr, pointer]
    rfl
  · apply CC.doEvalExpr_sound
    exact payload
  · rfl
  · exact .value (.Vlong word) .Mint64 after rfl written

noncomputable def tailTagUpdate : CC.Stmt := by
  run_tac do
    let term ← Lean.Elab.Term.elabTerm
      (← `(X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_68)) none
    let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
    unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do
      throwError "actual PUSH tag-word update changed"
    Lean.Elab.Tactic.closeMainGoal `actual_push_tag_update node.getAppArgs[1]!

noncomputable def tailTagAfterUpdate : CC.Stmt :=
  match tailTagUpdate with | .Ssequence _ (.Ssequence _ rest) => rest | _ => .Sskip

def tailTagWord : BitVec 64 := (9#64) <<< 20
noncomputable def tailTagTemps (le : CC.TempEnv) : CC.TempEnv :=
  (le.set X86_program_profile_bpf.___x86_nb_w__11 (.Vlong 0)).set
    X86_program_profile_bpf.___x86_nb_w__11 (.Vlong tailTagWord)

/-- The original mask and insert assignments normalize the reached scalar tag to 9. -/
theorem tail_tag_normalize (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (word : le.get X86_program_profile_bpf.___x86_nb_w__11 = some (.Vlong 0))
    (tag : le.get X86_program_profile_bpf.___x86_sv_tag = some (.Vint (9#32))) :
    InternalRun ge 6 (.State handler tailTagUpdate k e le memory)
      (.State handler tailTagAfterUpdate k e (tailTagTemps le) memory) := by
  apply internalRun_of_steps
  all_goals simp +decide [steps, InternalPath, InternalState, CC.doStep,
    tailTagUpdate, tailTagAfterUpdate, tailTagTemps, CC.doEvalExpr, word, tag,
    CC.PTree.gss, CC.PTree.gso, CC.typeof,
    CC.Cop.semBinaryOperation, CC.Cop.semUnaryOperation,
    CC.Cop.semAnd, CC.Cop.semOr, CC.Cop.semShl, CC.Cop.semNotint,
    CC.Cop.semMul, CC.Cop.semShift, CC.Cop.classifyShift, CC.Cop.classifyNotint,
    CC.Cop.classifyBinarith, CC.Cop.semBinarith, CC.Cop.binarithType,
    CC.Cop.semCast, CC.Cop.classifyCast, CC.Cop.castIntInt, CC.Cop.castIntLong,
    CC.typeconv, CC.removeAttributes, CC.tattr, CC.tuchar, CC.tuint, CC.tint, CC.tulong,
    tailTagWord, CC.E0, CC.Eapp, List.nil_append, true_and]
  all_goals rfl

/-- Execute the actual tag-word body from its current header and writable storage. -/
theorem tail_tag_body_execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (k : CC.Cont) (binding block : CC.Block)
    (bound : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (header : CC.Mem.load CC.Mptr memory binding 64 = some (.Vptr block 0))
    (word : CC.Mem.load .Mint64 memory block 0 = some (.Vlong 0))
    (tag : le.get X86_program_profile_bpf.___x86_sv_tag = some (.Vint (9#32)))
    (writable : CC.Mem.validAccess memory .Mint64 block 0 .Writable = true) :
    ∃ after, CC.Mem.store .Mint64 memory block 0 (.Vlong tailTagWord) = some after ∧
    InternalRun ge 16
      (.State handler X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_68 k e le memory)
      (.State handler .Sskip k e
        ((tailTagTemps ((le.set X86_program_profile_bpf._t'235 (.Vptr block 0)).set
          X86_program_profile_bpf.___x86_nb_w__11 (.Vlong 0))).set
            X86_program_profile_bpf._t'234 (.Vptr block 0)) after) := by
  let l0 := le.set X86_program_profile_bpf._t'235 (.Vptr block 0)
  let l2 := l0.set X86_program_profile_bpf.___x86_nb_w__11 (.Vlong 0)
  let l3 := tailTagTemps l2
  let l4 := l3.set X86_program_profile_bpf._t'234 (.Vptr block 0)
  let loadExpr : CC.Expr := .Ederef
    (.Ebinop .Oadd (.Etempvar X86_program_profile_bpf._t'235 (CC.tptr CC.tulong))
      (.Ebinop .Oshr (.Econst_int (CC.Integers.Int.repr 5) CC.tint)
        (.Econst_int (CC.Integers.Int.repr 4) CC.tint) CC.tint) (CC.tptr CC.tulong)) CC.tulong
  have source : X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_68 =
      .Ssequence (.Ssequence
        (.Sset X86_program_profile_bpf._t'235 X86ProducerPushMetadataClearSource.tagExpression)
        (.Sset X86_program_profile_bpf.___x86_nb_w__11 loadExpr)) tailTagUpdate := rfl
  have eval := X86ProducerPushMetadataClearAddress.tag_value e le memory binding block 0 bound header
  have loaded : CC.doEvalExpr ge e l0 memory loadExpr = some (.Vlong 0) := by
    simp only [loadExpr, l0, CC.doEvalExpr, CC.PTree.gss]
    exact word
  have enteredBody : InternalRun ge 6
      (.State handler X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_68 k e le memory)
      (.State handler tailTagUpdate k e l2 memory) := by
    rw [source]
    apply internalRun_of_steps
    all_goals simp only [steps, InternalPath, InternalState, CC.doStep, eval,
      loaded, l0, l2, CC.E0, CC.Eapp, List.nil_append, true_and]
  have tag' : l2.get X86_program_profile_bpf.___x86_sv_tag = some (.Vint (9#32)) := by
    simpa +decide only [l2, l0, CC.PTree.gso] using tag
  have normalized := tail_tag_normalize e l2 memory k (CC.PTree.gss ..) tag'
  have bound' : l3.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0) := by
    simpa +decide only [l3, tailTagTemps, l2, l0, CC.PTree.gso] using bound
  have eval' := X86ProducerPushMetadataClearAddress.tag_value e l3 memory binding block 0 bound' header
  have afterSource : tailTagAfterUpdate = .Ssequence
      (.Sset X86_program_profile_bpf._t'234 X86ProducerPushMetadataClearSource.tagExpression)
      tailTagWrite := rfl
  have address : InternalRun ge 3 (.State handler tailTagAfterUpdate k e l3 memory)
      (.State handler tailTagWrite k e l4 memory) := by
    rw [afterSource]
    apply internalRun_of_steps
    all_goals simp only [steps, InternalPath, InternalState, CC.doStep, eval', l4,
      CC.E0, CC.Eapp, List.nil_append, true_and]
  obtain ⟨after, stored⟩ : ∃ after, CC.Mem.store .Mint64 memory block 0
      (.Vlong tailTagWord) = some after := by
    simp only [CC.Mem.store, writable, ite_true]
    exact ⟨_, rfl⟩
  have payload : l4.get X86_program_profile_bpf.___x86_nb_w__11 = some (.Vlong tailTagWord) := by
    simp +decide only [l4, l3, tailTagTemps, CC.PTree.gso, CC.PTree.gss]
  have written := tail_tag_store e l4 memory after k block tailTagWord (CC.PTree.gss ..) payload stored
  exact ⟨after, stored, ((enteredBody.trans normalized).trans address).trans written⟩

/-- The original pointer and shared tag-word stores carry their reached heap forward. -/
theorem tail_pointer_tag_execute (e : CC.Env) (le : CC.TempEnv)
    (memory : CC.Mem) (k : CC.Cont) (binding pointerBlock tagBlock : CC.Block)
    (offset : CC.Integers.Ptrofs) (word : BitVec 64)
    (bound : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (pointer : CC.Mem.load CC.Mptr memory binding 56 = some (.Vptr pointerBlock offset))
    (payload : le.get X86_program_profile_bpf.___x86_sv_pointer = some (.Vlong word))
    (nonvolatile : ge.genv_genv.toSenv.block_is_volatile pointerBlock = false)
    (pointerWritable : CC.Mem.validAccess memory .Mint64 pointerBlock
      (CC.Integers.Ptrofs.unsigned offset) .Writable = true)
    (header : CC.Mem.load CC.Mptr memory binding 64 = some (.Vptr tagBlock 0))
    (zero : CC.Mem.load .Mint64 memory tagBlock 0 = some (.Vlong 0))
    (tag : le.get X86_program_profile_bpf.___x86_sv_tag = some (.Vint (9#32)))
    (tagWritable : CC.Mem.validAccess memory .Mint64 tagBlock 0 .Writable = true)
    (notBinding : binding ≠ pointerBlock) (different : tagBlock ≠ pointerBlock) :
    ∃ middle after,
      CC.Mem.store .Mint64 memory pointerBlock (CC.Integers.Ptrofs.unsigned offset)
        (.Vlong word) = some middle ∧
      CC.Mem.store .Mint64 middle tagBlock 0 (.Vlong tailTagWord) = some after ∧
      CC.Star (CC.Step2 ge)
        (.State handler (.Ssequence X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_67
          X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_68) k e le memory) CC.E0
        (.State handler .Sskip k e
          ((tailTagTemps (((le.set X86_program_profile_bpf._t'236 (.Vptr pointerBlock offset)).set
            X86_program_profile_bpf._t'235 (.Vptr tagBlock 0)).set
            X86_program_profile_bpf.___x86_nb_w__11 (.Vlong 0))).set
            X86_program_profile_bpf._t'234 (.Vptr tagBlock 0)) after) ∧
      after.access = memory.access ∧ after.nextblock = memory.nextblock := by
  let le' := le.set X86_program_profile_bpf._t'236 (.Vptr pointerBlock offset)
  let tagBody := X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_68
  obtain ⟨middle, pointerStored, pointerRun, pointerRead⟩ :=
    tail_pointer_write_execute e le memory (.Kseq tagBody k) binding pointerBlock offset word
      bound pointer payload nonvolatile pointerWritable
  have header' := (CC.Mem.load_store_other pointerStored CC.Mptr binding 64 (.inl notBinding)).trans header
  have zero' := (CC.Mem.load_store_other pointerStored .Mint64 tagBlock 0 (.inl different)).trans zero
  have bound' : le'.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0) := by
    simpa +decide only [le', CC.PTree.gso] using bound
  have tag' : le'.get X86_program_profile_bpf.___x86_sv_tag = some (.Vint (9#32)) := by
    simpa +decide only [le', CC.PTree.gso] using tag
  have writable' := (CC.Mem.validAccess_store_eq pointerStored .Mint64 tagBlock 0 .Writable).trans tagWritable
  obtain ⟨after, tagStored, tagRun⟩ := tail_tag_body_execute e le' middle k binding tagBlock
    bound' header' zero' tag' writable'
  have enter : InternalRun ge 1
      (.State handler (.Ssequence X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_67 tagBody) k e le memory)
      (.State handler X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_67 (.Kseq tagBody k) e le memory) := by
    apply internalRun_of_steps
    all_goals simp only [steps, InternalPath, InternalState, CC.doStep, CC.E0, CC.Eapp, List.nil_append, true_and]
  have next : InternalRun ge 1
      (.State handler .Sskip (.Kseq tagBody k) e le' middle)
      (.State handler tagBody k e le' middle) := by
    apply internalRun_of_steps
    all_goals simp only [steps, InternalPath, InternalState, CC.doStep, CC.E0, CC.Eapp, List.nil_append, true_and]
  exact ⟨middle, after, pointerStored, tagStored,
    star_trans (star_trans enter.sound pointerRun) (star_trans next.sound tagRun.sound),
    (CC.Mem.store_access tagStored).trans (CC.Mem.store_access pointerStored),
    (CC.Mem.store_nextblock tagStored).trans (CC.Mem.store_nextblock pointerStored)⟩

noncomputable def tailSlotFive : CC.Stmt := by
  run_tac do
    let mut term ← Lean.Elab.Term.elabTerm (← `(tailPointerStores)) none
    for _ in [:5] do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do
        throwError "original PUSH pointer-store sequence changed"
      term := node.getAppArgs[1]!
    Lean.Elab.Tactic.closeMainGoal `actual_push_slot_five term

private noncomputable def tailSlotCondition (slot : Int) : CC.Expr :=
  .Ebinop .Oeq (.Etempvar X86_program_profile_bpf.___x86_sv_at CC.tulong)
    (.Ebinop .Omul (.Ecast (.Econst_int (CC.Integers.Int.repr slot) CC.tint) CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 8) CC.tuint) CC.tulong) CC.tint

private theorem skip_slot (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (condition : CC.Expr) (typed : CC.typeof condition = CC.tint) (body rest : CC.Stmt)
    (test : CC.doEvalExpr ge e le memory condition = some (.Vint 0)) :
    InternalRun ge 6
      (.State handler (.Ssequence (.Sloop (.Sifthenelse condition body .Sskip) .Sbreak) rest) k e le memory)
      (.State handler rest k e le memory) := by
  refine .step trivial (CC.doStep_sound ge _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound ge _ _ _ rfl) ?_
  refine .step (mid := .State handler .Sskip
    (.Kloop1 (.Sifthenelse condition body .Sskip) .Sbreak (.Kseq rest k)) e le memory)
    trivial (CC.doStep_sound ge _ _ _ ?_) ?_
  . simp only [CC.doStep,test,typed]
    rfl
  refine .step trivial (CC.doStep_sound ge _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound ge _ _ _ rfl) ?_
  exact .step trivial (CC.doStep_sound ge _ _ _ rfl) (.refl _)

theorem tail_skip_pointer_slots (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (index : le.get X86_program_profile_bpf.___x86_sv_at = some (.Vlong (40#64))) :
    InternalRun ge 30 (.State handler tailPointerStores k e le memory)
      (.State handler tailSlotFive k e le memory) := by
  have test0 : CC.doEvalExpr ge e le memory (tailSlotCondition 0) = some (.Vint 0) := by
    simp only [tailSlotCondition,CC.doEvalExpr,index]
    rfl
  have test1 : CC.doEvalExpr ge e le memory (tailSlotCondition 1) = some (.Vint 0) := by
    simp only [tailSlotCondition,CC.doEvalExpr,index]
    rfl
  have test2 : CC.doEvalExpr ge e le memory (tailSlotCondition 2) = some (.Vint 0) := by
    simp only [tailSlotCondition,CC.doEvalExpr,index]
    rfl
  have test3 : CC.doEvalExpr ge e le memory (tailSlotCondition 3) = some (.Vint 0) := by
    simp only [tailSlotCondition,CC.doEvalExpr,index]
    rfl
  have test4 : CC.doEvalExpr ge e le memory (tailSlotCondition 4) = some (.Vint 0) := by
    simp only [tailSlotCondition,CC.doEvalExpr,index]
    rfl
  refine (skip_slot e le memory k (tailSlotCondition 0) rfl _ _ test0).trans (m := 24) ?_
  refine (skip_slot e le memory k (tailSlotCondition 1) rfl _ _ test1).trans (m := 18) ?_
  refine (skip_slot e le memory k (tailSlotCondition 2) rfl _ _ test2).trans (m := 12) ?_
  refine (skip_slot e le memory k (tailSlotCondition 3) rfl _ _ test3).trans (m := 6) ?_
  exact skip_slot e le memory k (tailSlotCondition 4) rfl _ _ test4

/-- Compose the actual scalar-tag normalization, width selection and five
unselected pointer slots up to the original slot-5 pointer/tag stores. -/
theorem tail_scalar_to_slot (layout : X86RegisterReadValue.Layout ge)
    (binding cells helper : CC.Block) (k : CC.Cont) (frame memory : CC.Mem)
    (le : CC.TempEnv) (word : BitVec 64)
    (source : le.get X86_program_profile_bpf._src = some (.Vint (3#32)))
    (bound : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (header : CC.Mem.load CC.Mptr memory binding 0 = some (.Vptr cells 0))
    (rsp : CC.Mem.load CC.Mptr memory cells 64 = some (.Vlong X86ProducerPushRspStore.nextRsp))
    (lookup : CC.Genv.findSymbol ge.genv_genv X86_program_profile_bpf._x86_sim_inline_reg_tag = some helper ∧
      CC.Genv.findFunctPtr ge.genv_genv helper =
        some (.Internal X86_program_profile_bpf.f_x86_sim_inline_reg_tag))
    (unshadowed : (allocation frame).1.get X86_program_profile_bpf._x86_sim_inline_reg_tag = none)
    (tag : CC.Mem.load .Mint8unsigned memory cells 56 = some (X86Width.argument (0#8)))
    (width : le.get X86_program_profile_bpf.___x86_l_pp_width = some (.Vint (8#32)))
    (current : CC.Mem.load CC.Mptr memory cells 48 = some (.Vlong word)) :
    InternalRun ge 115
      (.State handler .Sskip (X86ProducerPushRspSource.control binding k frame) (allocation frame).1 le memory)
      (.State handler tailSlotFive
        (.Kloop1 tailBody .Sbreak (X86ProducerPushRspSource.returnControl binding k frame))
        (allocation frame).1
        (tailPointerTemps
          (tailWidthTemps (tailRspTemps
            (tailScalarTemps ((tailTemps le cells).set X86_program_profile_bpf._t'58
              (X86Width.argument (0#8)))) cells)) cells word) memory) := by
  let scalarLe := tailScalarTemps ((tailTemps le cells).set X86_program_profile_bpf._t'58
    (X86Width.argument (0#8)))
  let control := CC.Cont.Kloop1 tailBody .Sbreak (X86ProducerPushRspSource.returnControl binding k frame)
  have first := tail_scalar_prefix layout binding cells helper k frame memory (allocation frame).1 le
    source bound header rsp lookup unshadowed tag
  have boundScalar : scalarLe.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0) := by
    simpa +decide only [scalarLe,tailScalarTemps,tailTemps,tailReadTemps,tailFirstTemps,CC.PTree.gso] using bound
  have indexScalar : scalarLe.get X86_program_profile_bpf.___x86_sv_at = some (.Vlong (40#64)) := by
    simp +decide only [scalarLe,tailScalarTemps,tailTemps,CC.PTree.gso,CC.PTree.gss]
  have widthScalar : scalarLe.get X86_program_profile_bpf.___x86_l_pp_width = some (.Vint (8#32)) := by
    simpa +decide only [scalarLe,tailScalarTemps,tailTemps,tailReadTemps,tailFirstTemps,CC.PTree.gso] using width
  have toPointer := tail_to_pointer frame memory scalarLe control binding cells boundScalar header rsp indexScalar widthScalar
  let chosenLe := tailWidthTemps (tailRspTemps scalarLe cells)
  have chosen : chosenLe.get X86_program_profile_bpf._t'60 = some (.Vint (1#32)) := CC.PTree.gss ..
  have sourceChosen : chosenLe.get X86_program_profile_bpf._src = some (.Vint (3#32)) := by
    simpa +decide only [chosenLe,tailWidthTemps,tailRspTemps,scalarLe,tailScalarTemps,
      tailTemps,tailReadTemps,tailFirstTemps,CC.PTree.gso] using source
  have boundChosen : chosenLe.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0) := by
    simpa +decide only [chosenLe,tailWidthTemps,tailRspTemps,CC.PTree.gso] using boundScalar
  have select := tail_pointer_select (allocation frame).1 chosenLe memory control binding cells word
    chosen sourceChosen boundChosen header current
  have indexChosen : (tailPointerTemps chosenLe cells word).get X86_program_profile_bpf.___x86_sv_at =
      some (.Vlong (40#64)) := by
    simpa +decide only [tailPointerTemps,chosenLe,tailWidthTemps,tailRspTemps,CC.PTree.gso] using indexScalar
  have skipped := tail_skip_pointer_slots (allocation frame).1 (tailPointerTemps chosenLe cells word) memory control indexChosen
  exact ((first.trans toPointer).trans select).trans skipped

/-- The original slot-5 condition and both store loops reach their post-store heap. -/
theorem tail_slot_five_execute (e : CC.Env) (le : CC.TempEnv)
    (memory : CC.Mem) (k : CC.Cont) (binding pointerBlock tagBlock : CC.Block)
    (offset : CC.Integers.Ptrofs) (word : BitVec 64)
    (bound : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (pointer : CC.Mem.load CC.Mptr memory binding 56 = some (.Vptr pointerBlock offset))
    (payload : le.get X86_program_profile_bpf.___x86_sv_pointer = some (.Vlong word))
    (nonvolatile : ge.genv_genv.toSenv.block_is_volatile pointerBlock = false)
    (pointerWritable : CC.Mem.validAccess memory .Mint64 pointerBlock
      (CC.Integers.Ptrofs.unsigned offset) .Writable = true)
    (header : CC.Mem.load CC.Mptr memory binding 64 = some (.Vptr tagBlock 0))
    (zero : CC.Mem.load .Mint64 memory tagBlock 0 = some (.Vlong 0))
    (tag : le.get X86_program_profile_bpf.___x86_sv_tag = some (.Vint (9#32)))
    (tagWritable : CC.Mem.validAccess memory .Mint64 tagBlock 0 .Writable = true)
    (index : le.get X86_program_profile_bpf.___x86_sv_at = some (.Vlong (40#64)))
    (notBinding : binding ≠ pointerBlock) (different : tagBlock ≠ pointerBlock) :
    ∃ middle after,
      CC.Mem.store .Mint64 memory pointerBlock (CC.Integers.Ptrofs.unsigned offset)
        (.Vlong word) = some middle ∧
      CC.Mem.store .Mint64 middle tagBlock 0 (.Vlong tailTagWord) = some after ∧
      CC.Star (CC.Step2 ge)
        (.State handler tailSlotFive k e le memory) CC.E0
        (.State handler .Sskip k e
          ((tailTagTemps (((le.set X86_program_profile_bpf._t'236 (.Vptr pointerBlock offset)).set
            X86_program_profile_bpf._t'235 (.Vptr tagBlock 0)).set
            X86_program_profile_bpf.___x86_nb_w__11 (.Vlong 0))).set
            X86_program_profile_bpf._t'234 (.Vptr tagBlock 0)) after) ∧
      after.access = memory.access ∧ after.nextblock = memory.nextblock := by
  let le' := le.set X86_program_profile_bpf._t'236 (.Vptr pointerBlock offset)
  let tagBody := X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_68
  let loopBody := CC.Stmt.Sifthenelse (tailSlotCondition 5)
    (.Ssequence X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_67 (.Sloop tagBody .Sbreak)) .Sskip
  let outer := CC.Cont.Kloop1 loopBody .Sbreak k
  have test : CC.doEvalExpr ge e le memory (tailSlotCondition 5) = some (.Vint 1) := by
    simp only [tailSlotCondition, CC.doEvalExpr, index]
    rfl
  obtain ⟨middle, pointerStored, pointerRun, pointerRead⟩ :=
    tail_pointer_write_execute e le memory (.Kseq (.Sloop tagBody .Sbreak) outer) binding pointerBlock offset word
      bound pointer payload nonvolatile pointerWritable
  have header' := (CC.Mem.load_store_other pointerStored CC.Mptr binding 64 (.inl notBinding)).trans header
  have zero' := (CC.Mem.load_store_other pointerStored .Mint64 tagBlock 0 (.inl different)).trans zero
  have bound' : le'.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0) := by
    simpa +decide only [le', CC.PTree.gso] using bound
  have tag' : le'.get X86_program_profile_bpf.___x86_sv_tag = some (.Vint (9#32)) := by
    simpa +decide only [le', CC.PTree.gso] using tag
  have writable' := (CC.Mem.validAccess_store_eq pointerStored .Mint64 tagBlock 0 .Writable).trans tagWritable
  obtain ⟨after, tagStored, tagRun⟩ := tail_tag_body_execute e le' middle (.Kloop1 tagBody .Sbreak outer) binding tagBlock
    bound' header' zero' tag' writable'
  have enter : InternalRun ge 3
      (.State handler tailSlotFive k e le memory)
      (.State handler X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_67
        (.Kseq (.Sloop tagBody .Sbreak) outer) e le memory) := by
    have source : tailSlotFive = .Sloop loopBody .Sbreak := rfl
    rw [source]
    refine .step trivial (CC.doStep_sound ge _ _ _ rfl) ?_
    refine .step (mid := .State handler (.Ssequence X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_67
      (.Sloop tagBody .Sbreak)) outer e le memory) trivial (CC.doStep_sound ge _ _ _ ?_) ?_
    · simp only [CC.doStep, loopBody]
      rw [test]
      rfl
    exact .step trivial (CC.doStep_sound ge _ _ _ rfl) (.refl _)
  have next : InternalRun ge 2
      (.State handler .Sskip (.Kseq (.Sloop tagBody .Sbreak) outer) e le' middle)
      (.State handler tagBody (.Kloop1 tagBody .Sbreak outer) e le' middle) := by
    apply internalRun_of_steps
    all_goals simp only [steps, InternalPath, InternalState, CC.doStep, CC.E0, CC.Eapp, List.nil_append, true_and]
  have finish : InternalRun ge 4
      (.State handler .Sskip (.Kloop1 tagBody .Sbreak outer) e
        ((tailTagTemps ((le'.set X86_program_profile_bpf._t'235 (.Vptr tagBlock 0)).set
          X86_program_profile_bpf.___x86_nb_w__11 (.Vlong 0))).set
            X86_program_profile_bpf._t'234 (.Vptr tagBlock 0)) after)
      (.State handler .Sskip k e
        ((tailTagTemps ((le'.set X86_program_profile_bpf._t'235 (.Vptr tagBlock 0)).set
          X86_program_profile_bpf.___x86_nb_w__11 (.Vlong 0))).set
            X86_program_profile_bpf._t'234 (.Vptr tagBlock 0)) after) := by
    apply internalRun_of_steps
    all_goals simp only [steps, InternalPath, InternalState, CC.doStep, outer,
      CC.E0, CC.Eapp, List.nil_append, true_and]
  exact ⟨middle, after, pointerStored, tagStored,
    star_trans (star_trans enter.sound pointerRun) (star_trans next.sound (star_trans tagRun.sound finish.sound)),
    (CC.Mem.store_access tagStored).trans (CC.Mem.store_access pointerStored),
    (CC.Mem.store_nextblock tagStored).trans (CC.Mem.store_nextblock pointerStored)⟩

def chain : List CC.Stmt → CC.Cont → CC.Cont
  | [], k => k
  | body :: rest, k => .Kloop1 body .Sbreak (chain rest k)

/-- Cache only the original enclosing loop frames, stopping at the supplied
actual caller continuation. A changed increment/continuation shape fails. -/
noncomputable def bodies (binding : CC.Block) (k : CC.Cont) (memory : CC.Mem) : List CC.Stmt := by
  run_tac Lean.Elab.Tactic.withMainContext do
    let context ← Lean.getLCtx
    let arguments ← #[`binding,`k,`memory].mapM fun name => do
      let some argument := context.findFromUserName? name | throwError "missing actual PUSH exit argument"
      pure (Lean.mkFVar argument.fvarId)
    let mut current ← Lean.Meta.mkAppM ``X86ProducerPushRspSource.returnControl arguments
    let mut rows : Array Lean.Expr := #[]
    let stop ← Lean.Elab.Term.elabTerm (← `(CC.Stmt.Sbreak)) none
    while true do
      if ← Lean.Meta.isDefEq current arguments[1]! then break
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf current)
      unless node.isAppOfArity ``CC.Cont.Kloop1 3 do throwError "original PUSH enclosing exit is not a loop frame: {node.getAppFn}"
      unless ← Lean.Meta.isDefEq node.getAppArgs[1]! stop do throwError "original PUSH enclosing increment is not its break"
      rows := rows.push node.getAppArgs[0]!
      current := node.getAppArgs[2]!
    Lean.Elab.Tactic.closeMainGoal `original_x86_push_exit_frames
      (← Lean.Meta.mkListLit (Lean.mkConst ``CC.Stmt) rows.toList)

theorem source (binding : CC.Block) (k : CC.Cont) (memory : CC.Mem) :
    X86ProducerPushRspSource.returnControl binding k memory = chain (bodies binding k memory) k := rfl

theorem finish_loop (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (body : CC.Stmt) (k : CC.Cont) :
    InternalRun ge 2 (.State handler .Sskip (.Kloop1 body .Sbreak k) e le memory)
      (.State handler .Sskip k e le memory) := by
  apply internalRun_of_steps
  all_goals simp only [steps, InternalPath, InternalState, CC.doStep, CC.E0, CC.Eapp, List.nil_append, true_and]

theorem finish (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (rows : List CC.Stmt) (k : CC.Cont) :
    InternalRun ge (2 * rows.length) (.State handler .Sskip (chain rows k) e le memory)
      (.State handler .Sskip k e le memory) := by
  induction rows with
  | nil => exact .refl _
  | cons body rest ih =>
    simpa only [chain, List.length_cons, Nat.mul_succ, Nat.add_comm] using (finish_loop e le memory body (chain rest k)).trans ih

/-- The actual slot-5 heap and temporaries survive every remaining original loop exit. -/
theorem tail_slot_five_finish (e : CC.Env) (le : CC.TempEnv)
    (frame memory : CC.Mem) (k : CC.Cont) (binding pointerBlock tagBlock : CC.Block)
    (offset : CC.Integers.Ptrofs) (word : BitVec 64)
    (bound : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (pointer : CC.Mem.load CC.Mptr memory binding 56 = some (.Vptr pointerBlock offset))
    (payload : le.get X86_program_profile_bpf.___x86_sv_pointer = some (.Vlong word))
    (nonvolatile : ge.genv_genv.toSenv.block_is_volatile pointerBlock = false)
    (pointerWritable : CC.Mem.validAccess memory .Mint64 pointerBlock
      (CC.Integers.Ptrofs.unsigned offset) .Writable = true)
    (header : CC.Mem.load CC.Mptr memory binding 64 = some (.Vptr tagBlock 0))
    (zero : CC.Mem.load .Mint64 memory tagBlock 0 = some (.Vlong 0))
    (tag : le.get X86_program_profile_bpf.___x86_sv_tag = some (.Vint (9#32)))
    (tagWritable : CC.Mem.validAccess memory .Mint64 tagBlock 0 .Writable = true)
    (index : le.get X86_program_profile_bpf.___x86_sv_at = some (.Vlong (40#64)))
    (notBinding : binding ≠ pointerBlock) (different : tagBlock ≠ pointerBlock) :
    ∃ middle after,
      CC.Mem.store .Mint64 memory pointerBlock (CC.Integers.Ptrofs.unsigned offset)
        (.Vlong word) = some middle ∧
      CC.Mem.store .Mint64 middle tagBlock 0 (.Vlong tailTagWord) = some after ∧
      CC.Star (CC.Step2 ge)
        (.State handler tailSlotFive
          (.Kloop1 tailBody .Sbreak (X86ProducerPushRspSource.returnControl binding k frame)) e le memory) CC.E0
        (.State handler .Sskip k e
          ((tailTagTemps (((le.set X86_program_profile_bpf._t'236 (.Vptr pointerBlock offset)).set
            X86_program_profile_bpf._t'235 (.Vptr tagBlock 0)).set
            X86_program_profile_bpf.___x86_nb_w__11 (.Vlong 0))).set
            X86_program_profile_bpf._t'234 (.Vptr tagBlock 0)) after) ∧
      after.access = memory.access ∧ after.nextblock = memory.nextblock := by
  let route := X86ProducerPushRspSource.returnControl binding k frame
  obtain ⟨middle, after, pointerStored, tagStored, run, access, frontier⟩ :=
    tail_slot_five_execute e le memory (.Kloop1 tailBody .Sbreak route)
      binding pointerBlock tagBlock offset word bound pointer payload nonvolatile pointerWritable
      header zero tag tagWritable index notBinding different
  let finalLe := ((tailTagTemps (((le.set X86_program_profile_bpf._t'236 (.Vptr pointerBlock offset)).set
    X86_program_profile_bpf._t'235 (.Vptr tagBlock 0)).set
    X86_program_profile_bpf.___x86_nb_w__11 (.Vlong 0))).set
    X86_program_profile_bpf._t'234 (.Vptr tagBlock 0))
  have first := finish_loop e finalLe after tailBody route
  have last := finish e finalLe after (bodies binding k frame) k
  rw [← source] at last
  exact ⟨middle, after, pointerStored, tagStored,
    star_trans run (star_trans first.sound last.sound), access, frontier⟩


/-- The original scalar tail and slot-five stores compose from the same heap.
The final heap retains its access map and allocation frontier. -/
theorem tail_scalar_finish (layout : X86RegisterReadValue.Layout ge)
    (binding cells helper : CC.Block) (k : CC.Cont) (frame memory : CC.Mem)
    (le : CC.TempEnv) (word : BitVec 64)
    (source : le.get X86_program_profile_bpf._src = some (.Vint (3#32)))
    (bound : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (header : CC.Mem.load CC.Mptr memory binding 0 = some (.Vptr cells 0))
    (rsp : CC.Mem.load CC.Mptr memory cells 64 = some (.Vlong X86ProducerPushRspStore.nextRsp))
    (lookup : CC.Genv.findSymbol ge.genv_genv X86_program_profile_bpf._x86_sim_inline_reg_tag = some helper ∧
      CC.Genv.findFunctPtr ge.genv_genv helper =
        some (.Internal X86_program_profile_bpf.f_x86_sim_inline_reg_tag))
    (unshadowed : (allocation frame).1.get X86_program_profile_bpf._x86_sim_inline_reg_tag = none)
    (tag : CC.Mem.load .Mint8unsigned memory cells 56 = some (X86Width.argument (0#8)))
    (width : le.get X86_program_profile_bpf.___x86_l_pp_width = some (.Vint (8#32)))
    (current : CC.Mem.load CC.Mptr memory cells 48 = some (.Vlong word))
    (pointerBlock tagBlock : CC.Block) (offset : CC.Integers.Ptrofs)
    (pointer : CC.Mem.load CC.Mptr memory binding 56 = some (.Vptr pointerBlock offset))
    (nonvolatile : ge.genv_genv.toSenv.block_is_volatile pointerBlock = false)
    (pointerWritable : CC.Mem.validAccess memory .Mint64 pointerBlock
      (CC.Integers.Ptrofs.unsigned offset) .Writable = true)
    (tagHeader : CC.Mem.load CC.Mptr memory binding 64 = some (.Vptr tagBlock 0))
    (zero : CC.Mem.load .Mint64 memory tagBlock 0 = some (.Vlong 0))
    (tagWritable : CC.Mem.validAccess memory .Mint64 tagBlock 0 .Writable = true)
    (notBinding : binding ≠ pointerBlock) (different : tagBlock ≠ pointerBlock) :
    ∃ middle after finalLe,
      CC.Mem.store .Mint64 memory pointerBlock (CC.Integers.Ptrofs.unsigned offset)
        (.Vlong word) = some middle ∧
      CC.Mem.store .Mint64 middle tagBlock 0 (.Vlong tailTagWord) = some after ∧
      CC.Star (CC.Step2 ge)
        (.State handler .Sskip (X86ProducerPushRspSource.control binding k frame)
          (allocation frame).1 le memory) CC.E0
        (.State handler .Sskip k (allocation frame).1 finalLe after) ∧
      after.access = memory.access ∧ after.nextblock = memory.nextblock := by
  let reached := tailPointerTemps
    (tailWidthTemps (tailRspTemps
      (tailScalarTemps ((tailTemps le cells).set X86_program_profile_bpf._t'58
        (X86Width.argument (0#8)))) cells)) cells word
  have scalar := tail_scalar_to_slot layout binding cells helper k frame memory le word
    source bound header rsp lookup unshadowed tag width current
  have reachedBound : reached.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0) := by
    simpa +decide [reached, tailPointerTemps, tailWidthTemps, tailRspTemps, tailScalarTemps,
      tailTemps, tailReadTemps, tailFirstTemps, CC.PTree.gso] using bound
  have payload : reached.get X86_program_profile_bpf.___x86_sv_pointer = some (.Vlong word) := by
    exact CC.PTree.gss _ _ _
  have reachedTag : reached.get X86_program_profile_bpf.___x86_sv_tag = some (.Vint (9#32)) := by
    simp +decide [reached, tailPointerTemps, tailWidthTemps, tailRspTemps, tailScalarTemps,
      CC.PTree.gss, CC.PTree.gso]
  have index : reached.get X86_program_profile_bpf.___x86_sv_at = some (.Vlong (40#64)) := by
    simp +decide [reached, tailPointerTemps, tailWidthTemps, tailRspTemps, tailScalarTemps,
      tailTemps, tailReadTemps, tailFirstTemps, CC.PTree.gss, CC.PTree.gso]
  obtain ⟨middle, after, pointerStored, tagStored, suffix, access, frontier⟩ :=
    tail_slot_five_finish (allocation frame).1 reached frame memory k binding pointerBlock tagBlock
      offset word reachedBound pointer payload nonvolatile pointerWritable tagHeader zero reachedTag
      tagWritable index notBinding different
  exact ⟨middle, after, _, pointerStored, tagStored,
    by simpa only [CC.E0, CC.Eapp, List.nil_append] using star_trans scalar.sound suffix,
    access, frontier⟩

end KProgFormal.ClightRefinement.X86ProducerPushExitSource
