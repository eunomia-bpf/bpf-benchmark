import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVABIBase
import KProgFormal.ClightRefinement.Arm64CiliumCallerContextGPR

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContextGPR
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerContextGPR (Storage name allocType assignType chunk value lhs rhs row after)

private noncomputable def composite : CC.Composite := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerContextGPR.pointer_layout
    let lookup := info.type.getAppArgs[0]!
    unless lookup.isAppOfArity ``Eq 3 do throwError "original context GPR lookup certificate changed"
    let rhs ← pure lookup.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "original context GPR composite absent"
    Lean.Elab.Tactic.closeMainGoal `current_context_gpr_composite rhs.getAppArgs[1]!

/-- Current linked union pointer layout, independently checked from the record DATA. -/
theorem pointer_layout :
    ge.genv_cenv.get _arm64_sim_gpr = some composite ∧
    CC.unionFieldOffset ge.genv_cenv _ptr composite.co_members = .OK (0,.Full) := by decide +kernel

private theorem modes : ∀ i : Fin 3,CC.accessMode (assignType i) = .By_value (chunk i) := by decide +kernel
private theorem cases3 : ∀ i : Fin 3,i=0 ∨ i=1 ∨ i=2 := by decide +kernel

theorem resources (m : CC.Mem) : Nonempty (Storage m) :=
  Arm64CiliumCallerContextGPR.storage m

theorem separate {m : CC.Mem} (resource : Storage m) {i j : Fin 3} (different : i ≠ j) :
    resource.block i ≠ resource.block j :=
  (Arm64CiliumCallerMOVAllocation.storage m).2
    _ _ _ _ (resource.binding i) (resource.binding j) (Arm64CiliumCallerContextGPR.names_distinct i j different)

private theorem lhs_eval_at (e : CC.Env) (blocks : Fin 3 → CC.Block)
    (bindings : ∀ i,e.get (name i) = some (blocks i,allocType i)) (le : CC.TempEnv) (before : CC.Mem) (i : Fin 3) :
    CC.doEvalLvalue ge e le before (lhs i) = some (blocks i,0,.Full)  := by
  have b0 : e.get ___a64_x0 =
      some (blocks 0,.Tunion _arm64_sim_gpr CC.noattr) := bindings 0
  have b1 : e.get ___a64_x30_tag = some (blocks 1,CC.tuchar) := bindings 1
  have b2 : e.get ___a64_x0_tag = some (blocks 2,CC.tuchar) := bindings 2
  rcases cases3 i with rfl | rfl | rfl
  all_goals simp [lhs,name,allocType,CC.doEvalLvalue,CC.doEvalExpr,CC.lvalOfVar,
    b0,b1,b2,CC.lvalOfField,CC.doDerefLoc,CC.accessMode,CC.typeof,
    pointer_layout.1,pointer_layout.2,CC.Integers.Ptrofs.zero,CC.Integers.Ptrofs.add,
    CC.Integers.Ptrofs.repr,CC.Integers.MI.zero,CC.Integers.MI.add,CC.Integers.MI.repr]
  all_goals rfl

private theorem lhs_eval {m : CC.Mem} (resource : Storage m) (le : CC.TempEnv) (before : CC.Mem) (i : Fin 3) :
    CC.doEvalLvalue ge (allocation m).1 le before (lhs i) = some (resource.block i,0,.Full)  := by
  exact lhs_eval_at (allocation m).1 resource.block resource.binding le before i

private theorem lhs_type : ∀ i : Fin 3,CC.typeof (lhs i) = assignType i := by decide +kernel

private theorem casts (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (before : CC.Mem) :
    ∀ i : Fin 3,
      CC.Cop.semCast (value ctx ofs i) (CC.typeof (rhs i)) (assignType i) before = some (value ctx ofs i) ∧
      CC.Val.loadResult (chunk i) (value ctx ofs i) = value ctx ofs i := by
  simp only [Fin.forall_fin_succ,Fin.forall_fin_zero]
  repeat' apply And.intro
  all_goals first | rfl | trivial

private theorem rhs_eval_at (e : CC.Env) (le : CC.TempEnv) (before : CC.Mem)
    (i : Fin 3) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (input : le.get _ctx = some (.Vptr ctx ofs)) :
    CC.doEvalExpr ge e le before (rhs i) = some (value ctx ofs i) := by
  rcases cases3 i with rfl | rfl | rfl
  all_goals simp [rhs,value,CC.doEvalExpr,input,CC.Cop.semCast,CC.Cop.classifyCast,CC.typeof,CC.tptr]

theorem store_row {m before : CC.Mem} (resource : Storage m) (i : Fin 3)
    (writable : CC.Mem.validAccess before (chunk i) (resource.block i) 0 .Writable = true) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (le : CC.TempEnv) (k : CC.Cont) (input : le.get _ctx = some (.Vptr ctx ofs)) :
    ∃ afterMem,
      InternalRun ge 1 (.State procedure (row i) k (allocation m).1 le before)
        (.State procedure .Sskip k (allocation m).1 le afterMem) ∧
      CC.Mem.store (chunk i) before (resource.block i) 0 (value ctx ofs i) = some afterMem ∧
      CC.Mem.load (chunk i) afterMem (resource.block i) 0 = some (value ctx ofs i) ∧
      (∀ b,b ≠ resource.block i → ∀ c o,CC.Mem.load c afterMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before afterMem ∧ afterMem.access = before.access ∧
      afterMem.nextblock = before.nextblock := by
  have valid := writable
  obtain ⟨afterMem,stored⟩ : ∃ afterMem,CC.Mem.store (chunk i) before (resource.block i) 0
      (value ctx ofs i) = some afterMem := by
    simp only [CC.Mem.store,valid,ite_true];exact ⟨_,rfl⟩
  have assigned : CC.doAssignLoc ge.genv_cenv (assignType i) before (resource.block i) 0 .Full
      (value ctx ofs i) = some afterMem := by
    simp only [CC.doAssignLoc,modes i];exact stored
  have evalRhs := rhs_eval_at (allocation m).1 le before i ctx ofs input
  have step : CC.Step2 ge (.State procedure (row i) k (allocation m).1 le before) CC.E0
      (.State procedure .Sskip k (allocation m).1 le afterMem) := by
    apply CC.Step.assign
    · exact CC.doEvalLvalue_sound _ _ _ _ _ _ _ _ (lhs_eval resource le before i)
    · exact CC.doEvalExpr_sound _ _ _ _ _ _ evalRhs
    · rw [lhs_type];exact (casts ctx ofs before i).1
    · rw [lhs_type];exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ assigned
  have read := CC.Mem.load_store_same stored
  rw [(casts ctx ofs before i).2] at read
  have internal : InternalState (.State procedure (row i) k (allocation m).1 le before) := by
    unfold row;trivial
  have fresh := ((Arm64CiliumCallerMOVAllocation.storage m).1 _ _ (resource.binding i)).1
  exact ⟨afterMem,.step internal step (.refl _),stored,read,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩

private theorem visit {m before : CC.Mem} (resource : Storage m) (i : Fin 3)
    (writable : CC.Mem.validAccess before (chunk i) (resource.block i) 0 .Writable = true) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) (input : le.get _ctx = some (.Vptr ctx ofs)) :
    ∃ afterMem,
      InternalRun ge 3 (.State procedure (.Ssequence (row i) rest) k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le afterMem) ∧
      CC.Mem.store (chunk i) before (resource.block i) 0 (value ctx ofs i) = some afterMem ∧
      CC.Mem.load (chunk i) afterMem (resource.block i) 0 = some (value ctx ofs i) ∧
      (∀ b,b ≠ resource.block i → ∀ c o,CC.Mem.load c afterMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before afterMem ∧ afterMem.access = before.access ∧
      afterMem.nextblock = before.nextblock := by
  obtain ⟨afterMem,assigned,stored,read,other,frame,rights,frontier⟩ :=
    store_row resource i writable ctx ofs le (.Kseq rest k) input
  refine ⟨afterMem,?_,stored,read,other,frame,rights,frontier⟩
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (assigned.trans (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))

/-- Actual R0 pointer, R30 tag10, R0 tag1 stores; all other blocks retain their loads. -/
theorem execute {m before : CC.Mem} (resource : Storage m)
    (rights : ∀ i : Fin 3,CC.Mem.validAccess before (chunk i) (resource.block i) 0 .Writable = true) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (le : CC.TempEnv) (k : CC.Cont) (input : le.get _ctx = some (.Vptr ctx ofs)) :
    ∃ finalMem,
      InternalRun ge 9 (.State procedure Arm64CiliumCallerABIBase.after k (allocation m).1 le before)
        (.State procedure after k (allocation m).1 le finalMem) ∧
      (∀ i : Fin 3,CC.Mem.load (chunk i) finalMem (resource.block i) 0 = some (value ctx ofs i)) ∧
      (∀ b,(∀ i : Fin 3,b ≠ resource.block i) → ∀ c o,
        CC.Mem.load c finalMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧
      finalMem.nextblock = before.nextblock := by
  let rest1 := CC.Stmt.Ssequence (row 1) (.Ssequence (row 2) after)
  let rest2 := CC.Stmt.Ssequence (row 2) after
  obtain ⟨first,r0Run,r0Stored,r0Read,r0Other,r0Frame,r0Access,r0Next⟩ :=
    visit resource 0 (rights 0) ctx ofs le k rest1 input
  obtain ⟨second,r30Run,r30Stored,r30Read,r30Other,r30Frame,r30Access,r30Next⟩ :=
    visit resource 1 ((CC.Mem.validAccess_store_eq r0Stored (chunk 1) (resource.block 1) 0 .Writable).trans (rights 1)) ctx ofs le k rest2 input
  obtain ⟨finalMem,tagRun,tagStored,tagRead,tagOther,tagFrame,tagAccess,tagNext⟩ :=
    visit resource 2 ((CC.Mem.validAccess_store_eq r30Stored (chunk 2) (resource.block 2) 0 .Writable).trans
      ((CC.Mem.validAccess_store_eq r0Stored (chunk 2) (resource.block 2) 0 .Writable).trans (rights 2))) ctx ofs le k after input
  have r0Current := (tagOther (resource.block 0) (separate resource (by decide : (0 : Fin 3) ≠ 2)) (chunk 0) 0).trans
    ((r30Other (resource.block 0) (separate resource (by decide : (0 : Fin 3) ≠ 1)) (chunk 0) 0).trans r0Read)
  have r30Current := (tagOther (resource.block 1) (separate resource (by decide : (1 : Fin 3) ≠ 2)) (chunk 1) 0).trans r30Read
  refine ⟨finalMem,?_,?_,?_,(r0Frame.trans r30Frame).trans tagFrame,
    tagAccess.trans (r30Access.trans r0Access),tagNext.trans (r30Next.trans r0Next)⟩
  · rw [Arm64CiliumCallerContextGPR.source]
    exact (r0Run.trans r30Run).trans tagRun
  · intro i
    rcases cases3 i with rfl | rfl | rfl
    · exact r0Current
    · exact r30Current
    · exact tagRead
  · intro b different c o
    exact (tagOther b (different 2) c o).trans ((r30Other b (different 1) c o).trans (r0Other b (different 0) c o))


/-- Compose the SAME real ABI-base store with all three context/GPR assignments. -/
theorem from_abi {m before : CC.Mem} (base : Arm64CiliumCallerABIBase.Storage m)
    (abi : Arm64CiliumCallerContext.ABI m) (resource : Storage m)
    (baseRight : CC.Mem.validAccess before .Mint64 base.block 0 .Writable = true)
    (rights : ∀ i : Fin 3,CC.Mem.validAccess before (chunk i) (resource.block i) 0 .Writable = true)
    (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (le : CC.TempEnv) (k : CC.Cont)
    (input : le.get _ctx = some (.Vptr ctx ofs)) :
    ∃ finalMem,InternalRun ge 12
        (.State procedure s_trusted_arm64_arm64_sim_xdp_9298 k (allocation m).1 le before)
        (.State procedure after k (allocation m).1 le finalMem) ∧
      (∀ i : Fin 3,CC.Mem.load (chunk i) finalMem (resource.block i) 0 = some (value ctx ofs i)) ∧
      CC.Mem.load .Mint64 finalMem base.block 0 = some (.Vptr abi.block 0) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧ finalMem.nextblock = before.nextblock := by
  obtain ⟨middle,baseRun,stored,read,baseBlocks,baseFrame,baseAccess,baseNext⟩ :=
    Arm64CiliumCallerMOVABIBase.execute base abi baseRight le k
  have currentRights : ∀ i : Fin 3,CC.Mem.validAccess middle (chunk i) (resource.block i) 0 .Writable = true :=
    fun i => (CC.Mem.validAccess_store_eq stored (chunk i) (resource.block i) 0 .Writable).trans (rights i)
  obtain ⟨finalMem,run,reads,blocks,frame,access,frontier⟩ := execute resource currentRights ctx ofs le k input
  have names : ∀ i : Fin 3,___a64_sim_helper_abi_base ≠ name i := by decide +kernel
  have separate (i : Fin 3) := (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _
    base.binding (resource.binding i) (names i)
  exact ⟨finalMem,baseRun.trans run,reads,(blocks base.block separate .Mint64 0).trans read,
    baseFrame.trans frame,access.trans baseAccess,frontier.trans baseNext⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContextGPR
