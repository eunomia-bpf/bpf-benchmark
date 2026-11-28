import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedABIEntry
import KProgFormal.ClightRefinement.Arm64CiliumCallerContextGPR

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedContextGPR
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerContextGPR
  (name allocType assignType chunk value lhs rhs row after source Storage separate)

/-- Extract only the composite DATA from the already checked actual binding. -/
private noncomputable def composite : CC.Composite := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerLinkedGPR.layout
    let body ← Lean.Meta.whnf info.type
    let lookup := body.getAppArgs[0]!
    unless lookup.isAppOfArity ``Eq 3 do throwError "linked GPR lookup certificate changed"
    let rhs := lookup.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "linked GPR composite absent"
    Lean.Elab.Tactic.closeMainGoal `actual_linked_gpr_composite_data rhs.getAppArgs[1]!

/-- Check the actual imported composite members once, outside elaborator reduction. -/
private theorem composite_members : composite.co_members =
    [.Member_plain _ptr (CC.tptr CC.tvoid),.Member_plain _x CC.tulong,
      .Member_plain _w CC.tuint] := by decide +kernel

/-- The union pointer-member offset is independent of the composite map. -/
private theorem pointer_offset (env : CC.CompositeEnv) :
    CC.unionFieldOffset env _ptr composite.co_members = .OK (0,.Full) := by
  rw [composite_members]
  rfl

theorem pointer_layout :
    ge.genv_cenv.get _arm64_sim_gpr = some composite ∧
    CC.unionFieldOffset ge.genv_cenv _ptr composite.co_members = .OK (0,.Full) :=
  ⟨Arm64CiliumCallerLinkedGPR.layout.1,pointer_offset ge.genv_cenv⟩

private theorem cases3 : ∀ i : Fin 3,i=0 ∨ i=1 ∨ i=2 := by decide +kernel
/-- Permissions belong to the same original concrete allocation, already
proved equal to the actual linked allocation. Only memory data is reused. -/
private theorem modes : ∀ i : Fin 3,CC.accessMode (assignType i) = .By_value (chunk i) ∧
    CC.sizeof Arm64CiliumCallerLink.ge.genv_cenv (allocType i) =
      CC.sizeChunk (chunk i) := by decide +kernel

private theorem writable {m before : CC.Mem} (resource : Storage m) (i : Fin 3)
    (access : before.access = (allocation m).2.access) :
    CC.Mem.validAccess before (chunk i) (resource.block i) 0 .Writable = true := by
  have owned := ((allocated_local_storage (Arm64CiliumCallerLink.allocated m)).1 _ _ (resource.binding i)).2.2
  rw [(modes i).2] at owned
  simp only [CC.Mem.validAccess,Bool.and_eq_true]
  refine ⟨?_,?_⟩
  · apply CC.Mem.rangePerm_intro
    intro o lower upper
    have permission := CC.Mem.perm_implies
      (CC.Mem.rangePerm_perm _ _ _ _ _ _ owned o lower (by simpa only [Int.zero_add] using upper))
      (by decide : CC.permOrder .Freeable .Writable = true)
    simpa only [CC.Mem.perm,access] using permission
  · rcases cases3 i with rfl | rfl | rfl <;> decide

private theorem lhs_eval {m : CC.Mem} (resource : Storage m) (le : CC.TempEnv) (before : CC.Mem) (i : Fin 3) :
    CC.doEvalLvalue ge (allocation m).1 le before (lhs i) = some (resource.block i,0,.Full)  := by
  have b0 : (allocation m).1.get ___a64_x0 =
      some (resource.block 0,.Tunion _arm64_sim_gpr CC.noattr) := resource.binding 0
  have b1 : (allocation m).1.get ___a64_x30_tag = some (resource.block 1,CC.tuchar) := resource.binding 1
  have b2 : (allocation m).1.get ___a64_x0_tag = some (resource.block 2,CC.tuchar) := resource.binding 2
  rcases cases3 i with rfl | rfl | rfl
  all_goals simp [lhs,name,allocType,CC.doEvalLvalue,CC.doEvalExpr,CC.lvalOfVar,
    b0,b1,b2,CC.lvalOfField,CC.doDerefLoc,CC.accessMode,CC.typeof,
    pointer_layout.1,pointer_layout.2,CC.Integers.Ptrofs.zero,CC.Integers.Ptrofs.add,
    CC.Integers.Ptrofs.repr,CC.Integers.MI.zero,CC.Integers.MI.add,CC.Integers.MI.repr]
  all_goals rfl

private theorem lhs_type : ∀ i : Fin 3,CC.typeof (lhs i) = assignType i := by decide +kernel

private theorem casts (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (before : CC.Mem) :
    ∀ i : Fin 3,
      CC.Cop.semCast (value ctx ofs i) (CC.typeof (rhs i)) (assignType i) before = some (value ctx ofs i) ∧
      CC.Val.loadResult (chunk i) (value ctx ofs i) = value ctx ofs i := by
  simp only [Fin.forall_fin_succ,Fin.forall_fin_zero]
  repeat' apply And.intro
  all_goals first | rfl | trivial

theorem store_row {m before : CC.Mem} (resource : Storage m) (i : Fin 3)
    (access : before.access = (allocation m).2.access) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (le : CC.TempEnv) (k : CC.Cont) (input : le.get _ctx = some (.Vptr ctx ofs)) :
    ∃ afterMem,
      InternalRun ge 1 (.State procedure (row i) k (allocation m).1 le before)
        (.State procedure .Sskip k (allocation m).1 le afterMem) ∧
      CC.Mem.load (chunk i) afterMem (resource.block i) 0 = some (value ctx ofs i) ∧
      (∀ b,b ≠ resource.block i → ∀ c o,CC.Mem.load c afterMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before afterMem ∧ afterMem.access = before.access ∧
      afterMem.nextblock = before.nextblock := by
  have valid := writable resource i access
  obtain ⟨afterMem,stored⟩ : ∃ afterMem,CC.Mem.store (chunk i) before (resource.block i) 0
      (value ctx ofs i) = some afterMem := by
    simp only [CC.Mem.store,valid,ite_true];exact ⟨_,rfl⟩
  have assigned : CC.doAssignLoc ge.genv_cenv (assignType i) before (resource.block i) 0 .Full
      (value ctx ofs i) = some afterMem := by
    simp only [CC.doAssignLoc,(modes i).1];exact stored
  have evalRhs : CC.doEvalExpr ge (allocation m).1 le before (rhs i) = some (value ctx ofs i) := by
    rcases cases3 i with rfl | rfl | rfl
    all_goals simp [rhs,value,CC.doEvalExpr,input,CC.Cop.semCast,CC.Cop.classifyCast,CC.typeof,CC.tptr]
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
  have fresh := ((allocated_local_storage (Arm64CiliumCallerLink.allocated m)).1 _ _ (resource.binding i)).1
  exact ⟨afterMem,.step internal step (.refl _),read,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩

private theorem visit {m before : CC.Mem} (resource : Storage m) (i : Fin 3)
    (access : before.access = (allocation m).2.access) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) (input : le.get _ctx = some (.Vptr ctx ofs)) :
    ∃ afterMem,
      InternalRun ge 3 (.State procedure (.Ssequence (row i) rest) k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le afterMem) ∧
      CC.Mem.load (chunk i) afterMem (resource.block i) 0 = some (value ctx ofs i) ∧
      (∀ b,b ≠ resource.block i → ∀ c o,CC.Mem.load c afterMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before afterMem ∧ afterMem.access = before.access ∧
      afterMem.nextblock = before.nextblock := by
  obtain ⟨afterMem,assigned,read,other,frame,rights,frontier⟩ :=
    store_row resource i access ctx ofs le (.Kseq rest k) input
  refine ⟨afterMem,?_,read,other,frame,rights,frontier⟩
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (assigned.trans (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))

/-- Actual R0 pointer, R30 tag10, R0 tag1 stores; all other blocks retain their loads. -/
theorem execute {m before : CC.Mem} (resource : Storage m)
    (access : before.access = (allocation m).2.access) (ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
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
  obtain ⟨first,r0Run,r0Read,r0Other,r0Frame,r0Access,r0Next⟩ :=
    visit resource 0 access ctx ofs le k rest1 input
  obtain ⟨second,r30Run,r30Read,r30Other,r30Frame,r30Access,r30Next⟩ :=
    visit resource 1 (r0Access.trans access) ctx ofs le k rest2 input
  obtain ⟨finalMem,tagRun,tagRead,tagOther,tagFrame,tagAccess,tagNext⟩ :=
    visit resource 2 (r30Access.trans (r0Access.trans access)) ctx ofs le k after input
  have r0Current := (tagOther (resource.block 0) (separate resource (by decide : (0 : Fin 3) ≠ 2)) (chunk 0) 0).trans
    ((r30Other (resource.block 0) (separate resource (by decide : (0 : Fin 3) ≠ 1)) (chunk 0) 0).trans r0Read)
  have r30Current := (tagOther (resource.block 1) (separate resource (by decide : (1 : Fin 3) ≠ 2)) (chunk 1) 0).trans r30Read
  refine ⟨finalMem,?_,?_,?_,(r0Frame.trans r30Frame).trans tagFrame,
    tagAccess.trans (r30Access.trans r0Access),tagNext.trans (r30Next.trans r0Next)⟩
  · rw [source]
    exact (r0Run.trans r30Run).trans tagRun
  · intro i
    rcases cases3 i with rfl | rfl | rfl
    · exact r0Current
    · exact r30Current
    · exact tagRead
  · intro b different c o
    exact (tagOther b (different 2) c o).trans ((r30Other b (different 1) c o).trans (r0Other b (different 0) c o))

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedContextGPR
