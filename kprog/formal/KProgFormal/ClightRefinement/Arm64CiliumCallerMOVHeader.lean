import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContextGPR
import KProgFormal.ClightRefinement.Arm64CiliumCallerHeaderSequence

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVHeader
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources headerType declaration lhs rhs row pointerOffset)
open Arm64CiliumCallerHeaderMemory (Store)
open Arm64CiliumCallerHeaderSequence (Initialized)

private noncomputable def composite : CC.Composite := by
  run_tac do
    let info ← Lean.getConstInfo ``Arm64CiliumCallerHeaderSource.layout
    let lookup := info.type.getAppArgs[0]!
    unless lookup.isAppOfArity ``Eq 3 do throwError "original header lookup certificate changed"
    let rhs := lookup.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "original header composite absent"
    Lean.Elab.Tactic.closeMainGoal `current_header_composite rhs.getAppArgs[1]!

/-- Independently kernel-check current header lookup, all12offsets and size bound. -/
theorem layout :
    ge.genv_cenv.get _kprog_arm64_entry = some composite ∧
    (∀ i : Fin 12,CC.fieldOffset ge.genv_cenv (declaration i).field composite.co_members =
      .OK (8*(i.val : Int),.Full)) ∧
    96 ≤ CC.sizeof ge.genv_cenv headerType := by decide +kernel

private theorem allocated_names (m : CC.Mem) : CC.listNorepet (CC.varNames procedure.fn_vars) := by
  cases Arm64CiliumCallerMOVAllocation.entry_valid m .Vundef with
  | intro hn _ _ _ _ => exact hn

theorem header_resources (m : CC.Mem) : Nonempty (Header m) := by
  obtain ⟨block,binding⟩ := allocated_local_binding (Arm64CiliumCallerMOVAllocation.allocated m) (allocated_names m) Arm64CiliumCallerHeaderSource.declared.1
  have owned := (Arm64CiliumCallerMOVAllocation.storage m).1 _ _ binding
  refine ⟨⟨block,binding,owned.1,?_⟩⟩
  apply CC.Mem.rangePerm_intro
  intro o lower upper
  have hi : o < CC.sizeof ge.genv_cenv headerType := by
    have bound : (96 : Int) ≤ CC.sizeof ge.genv_cenv headerType := layout.2.2
    omega
  exact CC.Mem.perm_implies
    (CC.Mem.rangePerm_perm _ _ _ _ _ _ owned.2.2 o lower hi)
    (by decide : CC.permOrder .Freeable .Writable = true)

theorem source_resources (m : CC.Mem) : Nonempty (Sources m) := by
  have witness : ∀ i,∃ block,(allocation m).1.get (declaration i).sourceName =
      some (block,(declaration i).sourceType) :=
    fun i => allocated_local_binding (Arm64CiliumCallerMOVAllocation.allocated m) (allocated_names m) (Arm64CiliumCallerHeaderSource.declared.2 i)
  exact ⟨⟨fun i => Classical.choose (witness i),fun i => Classical.choose_spec (witness i)⟩⟩

theorem source_values {m : CC.Mem} (sources : Sources m) (le : CC.TempEnv) (before : CC.Mem) :
    ∀ i : Fin 12,CC.doEvalExpr ge (allocation m).1 le before (rhs i) =
      some (.Vptr (sources.block i) 0) := by
  intro i
  unfold rhs
  cases address : (declaration i).address with
  | true =>
    simp only [address,ite_true,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,sources.binding i,ite_true]
    rfl
  | false =>
    have mode := Arm64CiliumCallerHeaderSource.source_modes i address
    simp only [address,Bool.false_eq_true,ite_false,CC.doEvalExpr,CC.lvalOfVar,sources.binding i,ite_true,CC.doDerefLoc,mode]
    rfl

theorem target_locations {m : CC.Mem} (header : Header m) (le : CC.TempEnv) (before : CC.Mem) :
    ∀ i : Fin 12,CC.doEvalLvalue ge (allocation m).1 le before (lhs i) =
      some (header.block,pointerOffset i,.Full) := by
  intro i
  have bound : (allocation m).1.get ___a64_entry =
      some (header.block,.Tstruct _kprog_arm64_entry CC.noattr) := header.binding
  simp [lhs,headerType,CC.doEvalLvalue,CC.doEvalExpr,CC.lvalOfVar,bound,
    CC.doDerefLoc,CC.accessMode,CC.typeof,CC.lvalOfField,layout.1,layout.2.1 i,pointerOffset]

theorem store {m supplied : CC.Mem} (header : Header m) (sources : Sources m) (i : Fin 12)
    (writable : CC.Mem.validAccess supplied .Mint64 header.block (8*(i.val : Int)) .Writable = true) :
    Nonempty (Store header sources supplied i) := by
  obtain ⟨after,stored⟩ : ∃ after,CC.Mem.store .Mint64 supplied header.block
      (8*(i.val : Int)) (.Vptr (sources.block i) 0) = some after := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  have read := CC.Mem.load_store_same stored
  have result : CC.Val.loadResult .Mint64 (.Vptr (sources.block i) 0) =
      .Vptr (sources.block i) 0 := rfl
  rw [result] at read
  refine ⟨⟨after,stored,read,?_,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store header.fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩⟩
  intro j different
  have ne : j.val ≠ i.val := fun h => different (Fin.ext h)
  have separate : 8*(j.val : Int)+8 ≤ 8*(i.val : Int) ∨
      8*(i.val : Int)+8 ≤ 8*(j.val : Int) := by omega
  exact CC.Mem.load_store_other stored .Mint64 header.block (8*(j.val : Int)) (.inr separate)

theorem visit {m before : CC.Mem} (header : Header m) (sources : Sources m) (i : Fin 12)
    (writable : CC.Mem.validAccess before .Mint64 header.block (8*(i.val : Int)) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) :
    ∃ writes : Store header sources before i,
      InternalRun ge 3 (.State procedure (.Ssequence (row i) rest) k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le writes.after) := by
  obtain ⟨writes⟩ := store header sources i writable
  have assigned : CC.doAssignLoc ge.genv_cenv (declaration i).ty before
      header.block (pointerOffset i) .Full (.Vptr (sources.block i) 0) = some writes.after := by
    simpa only [CC.doAssignLoc,(Arm64CiliumCallerHeaderSource.modes (sources.block i) before i).1,
      CC.Mem.storev,Arm64CiliumCallerHeaderSource.offsets] using writes.stored
  have step : CC.Step2 ge (.State procedure (row i) (.Kseq rest k) (allocation m).1 le before) CC.E0
      (.State procedure .Sskip (.Kseq rest k) (allocation m).1 le writes.after) := by
    apply CC.Step.assign
    · exact CC.doEvalLvalue_sound _ _ _ _ _ _ _ _
        (target_locations header le before i)
    · exact CC.doEvalExpr_sound _ _ _ _ _ _
        (source_values sources le before i)
    · exact (Arm64CiliumCallerHeaderSource.modes (sources.block i) before i).2
    · exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ assigned
  have internal : InternalState (.State procedure (row i) (.Kseq rest k) (allocation m).1 le before) := by
    unfold row;trivial
  refine ⟨writes,?_⟩
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step internal step (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))

/-- Twelve actual stores transport remaining slot rights and retain preceding pointer values. -/
theorem run_rows {m before : CC.Mem} (header : Header m) (sources : Sources m) (rows : List (Fin 12))
    (rights : ∀ i : Fin 12,CC.Mem.validAccess before .Mint64 header.block (8*(i.val : Int)) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) :
    ∃ after,InternalRun ge (3*rows.length)
        (.State procedure (rows.foldr (fun i next => .Ssequence (row i) next) rest) k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le after) ∧
      (∀ i ∈ rows,CC.Mem.load .Mint64 after header.block (8*(i.val : Int)) = some (.Vptr (sources.block i) 0)) ∧
      (∀ i ∉ rows,CC.Mem.load .Mint64 after header.block (8*(i.val : Int)) =
        CC.Mem.load .Mint64 before header.block (8*(i.val : Int))) ∧
      (∀ b,b ≠ header.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧ after.nextblock = before.nextblock := by
  induction rows generalizing before with
  | nil =>
    refine ⟨before,.refl _,?_,?_,?_,FrameBelow.refl _ _,rfl,rfl⟩
    · intro i member;cases member
    · intro i _;rfl
    · intro b _ c o;rfl
  | cons head tail ih =>
    obtain ⟨writes,headRun⟩ := visit header sources head (rights head) le k
      (tail.foldr (fun i next => .Ssequence (row i) next) rest)
    obtain ⟨after,tailRun,tailReads,tailOther,tailBlocks,tailFrame,tailAccess,tailNext⟩ :=
      ih (fun i => (CC.Mem.validAccess_store_eq writes.stored .Mint64 header.block (8*(i.val : Int)) .Writable).trans (rights i))
    refine ⟨after,?_,?_,?_,?_,writes.frame.trans tailFrame,tailAccess.trans writes.access,tailNext.trans writes.frontier⟩
    · simpa only [List.foldr_cons,List.length_cons,Nat.mul_add,Nat.mul_one,Nat.add_comm] using headRun.trans tailRun
    · intro i member
      by_cases later : i ∈ tail
      · exact tailReads i later
      · have same : i = head := (List.mem_cons.mp member).resolve_right later
        subst i
        exact (tailOther head later).trans writes.read
    · intro i absent
      have notHead : i ≠ head := by intro same;apply absent;simp [same]
      have notTail : i ∉ tail := fun member => absent (List.mem_cons_of_mem _ member)
      exact (tailOther i notTail).trans (writes.otherFields i notHead)
    · intro b different c o
      exact (tailBlocks b different c o).trans (writes.otherBlocks b different c o)

/-- Original twelve header-pointer assignments, on the actual supplied heap. -/
theorem execute {m before : CC.Mem} (header : Header m) (sources : Sources m)
    (rights : ∀ i : Fin 12,CC.Mem.validAccess before .Mint64 header.block (8*(i.val : Int)) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ after,InternalRun ge 36
        (.State procedure Arm64CiliumCallerContextGPR.after k (allocation m).1 le before)
        (.State procedure Arm64CiliumCallerHeaderSource.after k (allocation m).1 le after) ∧
      Initialized header sources after 12 ∧
      (∀ b,b ≠ header.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧ after.nextblock = before.nextblock := by
  obtain ⟨after,run,reads,_,blocks,frame,access,frontier⟩ :=
    run_rows header sources (List.finRange 12) rights le k Arm64CiliumCallerHeaderSource.after
  refine ⟨after,?_,(fun i _ => reads i (List.mem_finRange i)),blocks,frame,access,frontier⟩
  have mapped : List.ofFn row = (List.finRange 12).map row := by
    simp only [List.finRange,List.map_ofFn,Function.comp_def]
  rw [Arm64CiliumCallerHeaderSource.source]
  simpa only [List.length_finRange,mapped,List.foldr_map] using run

/-- Continue the SAME three real context/GPR stores with12originalheader stores. -/
theorem from_context {m before : CC.Mem} (resource : Arm64CiliumCallerContextGPR.Storage m)
    (header : Header m) (sources : Sources m)
    (contextRights : ∀ i : Fin 3,CC.Mem.validAccess before (Arm64CiliumCallerContextGPR.chunk i) (resource.block i) 0 .Writable = true)
    (rights : ∀ i : Fin 12,CC.Mem.validAccess before .Mint64 header.block (8*(i.val : Int)) .Writable = true)
    (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (le : CC.TempEnv) (k : CC.Cont)
    (input : le.get _ctx = some (.Vptr ctx ofs)) :
    ∃ after,InternalRun ge 45
        (.State procedure Arm64CiliumCallerABIBase.after k (allocation m).1 le before)
        (.State procedure Arm64CiliumCallerHeaderSource.after k (allocation m).1 le after) ∧
      Initialized header sources after 12 ∧
      (∀ i : Fin 3,CC.Mem.load (Arm64CiliumCallerContextGPR.chunk i) after (resource.block i) 0 =
        some (Arm64CiliumCallerContextGPR.value ctx ofs i)) ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧ after.nextblock = before.nextblock := by
  obtain ⟨middle,contextRun,contextReads,contextBlocks,contextFrame,contextAccess,contextNext⟩ :=
    Arm64CiliumCallerMOVContextGPR.execute resource contextRights ctx ofs le k input
  have currentRights : ∀ i : Fin 12,CC.Mem.validAccess middle .Mint64 header.block (8*(i.val : Int)) .Writable = true := by
    intro i
    unfold CC.Mem.validAccess
    have range : CC.Mem.rangePerm middle header.block (8*(i.val : Int)) (8*(i.val : Int)+CC.sizeChunk .Mint64) .Cur .Writable =
        CC.Mem.rangePerm before header.block (8*(i.val : Int)) (8*(i.val : Int)+CC.sizeChunk .Mint64) .Cur .Writable :=
      CC.Mem.rangePerm_congr (fun position => by simp only [CC.Mem.perm,contextAccess])
    rw [range]
    exact rights i
  obtain ⟨after,run,initialized,blocks,frame,access,frontier⟩ := execute header sources currentRights le k
  have names : ∀ i : Fin 3,Arm64CiliumCallerContextGPR.name i ≠ ___a64_entry := by decide +kernel
  have separate (i : Fin 3) := (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _
    (resource.binding i) header.binding (names i)
  exact ⟨after,contextRun.trans run,initialized,
    (fun i => (blocks (resource.block i) (separate i) _ 0).trans (contextReads i)),
    contextFrame.trans frame,access.trans contextAccess,frontier.trans contextNext⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVHeader
