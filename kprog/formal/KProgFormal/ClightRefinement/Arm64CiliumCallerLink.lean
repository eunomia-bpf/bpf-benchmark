import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkEntry

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLink
open Arm64CiliumCallerUnit

structure LRLocal (m : CC.Mem) where
  block : CC.Block
  binding : (allocation m).1.get ___a64_lr = some (block,CC.tulong)
  fresh : m.nextblock.toNat ≤ block.toNat
  owned : block.toNat < (allocation m).2.nextblock.toNat
  live : CC.Mem.rangePerm (allocation m).2 block 0 8 .Cur .Freeable = true

theorem lr_local (m : CC.Mem) : Nonempty (LRLocal m) := by
  have member : (___a64_lr,CC.tulong) ∈ procedure.fn_vars := by
    run_tac do
      let info ← Lean.getConstInfo ``Arm64CiliumCallerUnit.f_trusted_arm64_arm64_sim_xdp
      let source := info.value!
      unless source.isAppOfArity ``CC.Function.mk 6 do throwError "actual caller function changed"
      let mut rows := source.getAppArgs[3]!
      let mut earlier : Array Lean.Expr := #[]
      let mut selected : Option Lean.Expr := none
      let target ← Lean.Meta.mkAppM ``Prod.mk #[Lean.mkConst ``Arm64CiliumCallerUnit.___a64_lr,Lean.mkConst ``CC.tulong]
      while selected.isNone do
        let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf rows)
        unless node.isAppOfArity ``List.cons 3 do throwError "actual LR declaration absent"
        let args := node.getAppArgs
        let pair ← Lean.Meta.withTransparency .all (Lean.Meta.whnf args[1]!)
        unless pair.isAppOfArity ``Prod.mk 4 do throwError "actual local declaration changed"
        if pair.getAppArgs[2]!.isConstOf ``Arm64CiliumCallerUnit.___a64_lr then
          let pairType ← Lean.Meta.inferType target
          selected := some (Lean.mkAppN (Lean.mkConst ``List.mem_cons_self [Lean.Level.zero])
            #[pairType,target,args[2]!])
        else
          earlier := earlier.push args[1]!
          rows := args[2]!
      let some initial := selected | throwError "actual LR declaration absent"
      let mut proof := initial
      for head in earlier.reverse do
        proof ← Lean.Meta.mkAppM ``List.mem_cons_of_mem #[head,proof]
      let goal ← Lean.Elab.Tactic.getMainGoal
      goal.assign proof
      Lean.Elab.Tactic.replaceMainGoal []
  obtain ⟨block,binding⟩ := allocated_local_binding (allocated m) vars_norepet member
  have live := (allocated_local_storage (allocated m)).1 _ _ binding
  exact ⟨⟨block,binding,live.1,live.2.1,live.2.2⟩⟩

/-- Four actual source steps from one real LINK site. The current permission
is an original lr resource;successful store,final LR and caller frame
are derived. Reaching this site from entry remains a separate obligation. -/

theorem begin_link {m before : CC.Mem} (lr : LRLocal m)
    (le : CC.TempEnv) (k : CC.Cont)
    (live : CC.Mem.rangePerm before lr.block 0 8 .Cur .Freeable = true) :
    ∃ after,
      InternalRun ge 4
        (.State procedure site k (allocation m).1 le before)
        (.State procedure writer
          (.Kloop1 (.Ssequence lrStatement writer) .Sbreak k)
          (allocation m).1 le after) ∧
      CC.Mem.store .Mint64 before lr.block 0 (.Vlong token) = some after ∧
      CC.Mem.load .Mint64 after lr.block 0 = some (.Vlong token) ∧
      FrameBelow m.nextblock before after ∧
      after.access = before.access ∧ after.nextblock = before.nextblock := by
  have range := CC.Mem.rangePerm_implies live (by decide : CC.permOrder .Freeable .Writable = true)
  have writable : CC.Mem.validAccess before .Mint64 lr.block 0 .Writable = true := by
    change (CC.Mem.rangePerm before lr.block 0 8 .Cur .Writable && true) = true
    rw [range]
    rfl
  obtain ⟨after,stored⟩ : ∃ after,
      CC.Mem.store .Mint64 before lr.block 0 (.Vlong token) = some after := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  have step : CC.Step2 ge
      (.State procedure lrStatement
        (.Kseq writer (.Kloop1 (.Ssequence lrStatement writer) .Sbreak k))
        (allocation m).1 le before) CC.E0
      (.State procedure .Sskip
        (.Kseq writer (.Kloop1 (.Ssequence lrStatement writer) .Sbreak k))
        (allocation m).1 le after) := by
    exact CC.Step.assign procedure (.Evar ___a64_lr CC.tulong) (.Econst_long token CC.tulong)
      (.Kseq writer (.Kloop1 (.Ssequence lrStatement writer) .Sbreak k))
      (allocation m).1 le before lr.block 0 .Full (.Vlong token) (.Vlong token) after
      (.Evar_local ___a64_lr lr.block CC.tulong lr.binding) (.Econst_long token CC.tulong)
      rfl (.value (.Vlong token) .Mint64 after rfl stored)
  refine ⟨after,?_,stored,CC.Mem.load_store_same stored,
    FrameBelow.store lr.fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩
  rw [site_source]
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial step (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))))

/-- The same LR write leaves every differently named real caller local
unchanged,including the original register and tag pointer tables. -/
theorem preserves_other_locals {m before after : CC.Mem} (lr : LRLocal m)
    (stored : CC.Mem.store .Mint64 before lr.block 0 (.Vlong token) = some after)
    (id : CC.Ident) (ty : CC.Ty) (block : CC.Block)
    (binding : (allocation m).1.get id = some (block,ty))
    (different : id ≠ ___a64_lr) (chunk : CC.Chunk) (offset : CC.Z) :
    CC.Mem.load chunk after block offset = CC.Mem.load chunk before block offset := by
  have separate := (allocated_local_storage (allocated m)).2
    id ___a64_lr (block,ty) (lr.block,CC.tulong) binding lr.binding different
  exact CC.Mem.load_store_other stored chunk block offset (.inl separate)

/-- At the original allocated memory the genuine allocator supplies the
current permission automatically,without a live-resource hypothesis. -/

theorem begin_allocated (m : CC.Mem) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ lr : LRLocal m, ∃ after,
      InternalRun ge 4
        (.State procedure site k (allocation m).1 le (allocation m).2)
        (.State procedure writer
          (.Kloop1 (.Ssequence lrStatement writer) .Sbreak k)
          (allocation m).1 le after) ∧
      CC.Mem.load .Mint64 after lr.block 0 = some (.Vlong token) ∧
      FrameBelow m.nextblock (allocation m).2 after := by
  obtain ⟨lr⟩ := lr_local m
  obtain ⟨after,run,stored,read,frame,access,next⟩ := begin_link lr le k lr.live
  exact ⟨lr,after,run,read,frame⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerLink
