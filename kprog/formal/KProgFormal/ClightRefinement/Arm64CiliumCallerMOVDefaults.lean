import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVCB
import KProgFormal.ClightRefinement.Arm64CiliumCallerDefaults

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVDefaults
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerContext (ABI)
open Arm64CiliumCallerDefaults
  (row after name ty rhs chunk value inputValue source row_source Locals declared names_distinct not_abi)

/-- Materialize the actual nine bindings using the CURRENT allocator. -/
theorem local_storage (m : CC.Mem) : Nonempty (Locals m) := by
  have names : CC.listNorepet (CC.varNames procedure.fn_vars) := by
    cases Arm64CiliumCallerMOVAllocation.entry_valid m .Vundef with
    | intro hn _ _ _ _ => exact hn
  have witness : ∀ i,∃ block,(allocation m).1.get (name i) = some (block,ty i) :=
    fun i => allocated_local_binding (Arm64CiliumCallerMOVAllocation.allocated m) names (declared i)
  exact ⟨⟨fun i => Classical.choose (witness i),fun i => Classical.choose_spec (witness i)⟩⟩

private theorem locals_separate {m : CC.Mem} (locals : Locals m) {i j : Fin 9} (different : i ≠ j) :
    locals.block i ≠ locals.block j :=
  (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _ (locals.binding i) (locals.binding j) (names_distinct i j different)

private theorem abi_separate {m : CC.Mem} (abi : ABI m) (locals : Locals m) (i : Fin 9) :
    abi.block ≠ locals.block i :=
  (Arm64CiliumCallerMOVAllocation.storage m).2 _ _ _ _ abi.binding (locals.binding i) (not_abi i).symm

private theorem right_transport {before after : CC.Mem} (access : after.access = before.access)
    (c : CC.Chunk) (b : CC.Block) (o : Int) :
    CC.Mem.validAccess after c b o .Writable = CC.Mem.validAccess before c b o .Writable := by
  unfold CC.Mem.validAccess
  have range : CC.Mem.rangePerm after b o (o+CC.sizeChunk c) .Cur .Writable =
      CC.Mem.rangePerm before b o (o+CC.sizeChunk c) .Cur .Writable :=
    CC.Mem.rangePerm_congr (fun position => by simp only [CC.Mem.perm,access])
  rw [range]

private theorem access_modes : ∀ i : Fin 9,
    CC.accessMode (ty i) = .By_value (chunk i) := by decide +kernel

private theorem constants (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) : ∀ i : Fin 9,
    CC.doEvalExpr ge e le m (rhs i) = some (inputValue i) ∧
    CC.Cop.semCast (inputValue i) (CC.typeof (rhs i)) (ty i) m = some (value i) ∧
    CC.Val.loadResult (chunk i) (value i) = value i := by
  simp only [Fin.forall_fin_succ,Fin.forall_fin_zero]
  repeat' apply And.intro
  all_goals first | rfl | trivial

/-- Each original default executes in the current world from the actual
local write permission, preserving other actual blocks. -/
theorem store_row {m before : CC.Mem} (locals : Locals m) (i : Fin 9)
    (writable : CC.Mem.validAccess before (chunk i) (locals.block i) 0 .Writable = true) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ finalMem,
      InternalRun ge 1 (.State procedure (row i) k (allocation m).1 le before)
        (.State procedure .Sskip k (allocation m).1 le finalMem) ∧
      CC.Mem.store (chunk i) before (locals.block i) 0 (value i) = some finalMem ∧
      CC.Mem.load (chunk i) finalMem (locals.block i) 0 = some (value i) ∧
      (∀ b,b ≠ locals.block i → ∀ c o,CC.Mem.load c finalMem b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧
      finalMem.nextblock = before.nextblock := by
  have valid := writable
  obtain ⟨finalMem,stored⟩ : ∃ finalMem,CC.Mem.store (chunk i) before (locals.block i) 0
      (value i) = some finalMem := by
    simp only [CC.Mem.store,valid,ite_true]
    exact ⟨_,rfl⟩
  have assigned : CC.doAssignLoc ge.genv_cenv (ty i) before (locals.block i) 0 .Full (value i) =
      some finalMem := by
    simp only [CC.doAssignLoc,access_modes i]
    exact stored
  have step : CC.Step2 ge (.State procedure (row i) k (allocation m).1 le before) CC.E0
      (.State procedure .Sskip k (allocation m).1 le finalMem) := by
    rw [row_source]
    apply CC.Step.assign
    · exact .Evar_local _ _ _ (locals.binding i)
    · exact CC.doEvalExpr_sound _ _ _ _ _ _ (constants (allocation m).1 le before i).1
    · exact (constants (allocation m).1 le before i).2.1
    · exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ assigned
  have internal : InternalState (.State procedure (row i) k (allocation m).1 le before) := by
    rw [row_source];trivial
  have fresh := ((Arm64CiliumCallerMOVAllocation.storage m).1 _ _ (locals.binding i)).1
  have read : CC.Mem.load (chunk i) finalMem (locals.block i) 0 = some (value i) := by
    have h := CC.Mem.load_store_same stored
    rw [(constants (allocation m).1 le before i).2.2] at h
    exact h
  exact ⟨finalMem,.step internal step (.refl _),stored,read,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩


/-- Each actual local is distinct from every other default and from ABI.
All nine original sequence/store/skip steps therefore retain earlier reads. -/
theorem run_rows {m before : CC.Mem} (abi : ABI m) (locals : Locals m)
    (rows : List (Fin 9)) (rights : ∀ i : Fin 9,CC.Mem.validAccess before (chunk i) (locals.block i) 0 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) (rest : CC.Stmt) :
    ∃ finalMem,
      InternalRun ge (3*rows.length)
        (.State procedure (rows.foldr (fun i next => .Ssequence (row i) next) rest)
          k (allocation m).1 le before)
        (.State procedure rest k (allocation m).1 le finalMem) ∧
      (∀ i ∈ rows,CC.Mem.load (chunk i) finalMem (locals.block i) 0 = some (value i)) ∧
      (∀ i ∉ rows,CC.Mem.load (chunk i) finalMem (locals.block i) 0 =
        CC.Mem.load (chunk i) before (locals.block i) 0) ∧
      (∀ c o,CC.Mem.load c finalMem abi.block o = CC.Mem.load c before abi.block o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧
      finalMem.nextblock = before.nextblock := by
  induction rows generalizing before with
  | nil =>
    refine ⟨before,.refl _,?_,?_,?_,FrameBelow.refl _ _,rfl,rfl⟩
    · intro i member;cases member
    · intro i absent;rfl
    · intro c o;rfl
  | cons head tail ih =>
    let next := tail.foldr (fun i next => .Ssequence (row i) next) rest
    obtain ⟨middle,headRun,stored,headRead,headOther,headFrame,headAccess,headNext⟩ :=
      store_row locals head (rights head) le (.Kseq next k)
    have first : InternalRun ge 3
        (.State procedure (.Ssequence (row head) next) k (allocation m).1 le before)
        (.State procedure next k (allocation m).1 le middle) :=
      .step trivial (CC.doStep_sound _ _ _ _ rfl)
        (headRun.trans (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))
    obtain ⟨finalMem,tailRun,tailRead,tailOther,tailABI,tailFrame,tailAccess,tailNext⟩ :=
      ih (fun i => (CC.Mem.validAccess_store_eq stored (chunk i) (locals.block i) 0 .Writable).trans (rights i))
    have distinct (i : Fin 9) (different : i ≠ head) :
        CC.Mem.load (chunk i) middle (locals.block i) 0 =
          CC.Mem.load (chunk i) before (locals.block i) 0 :=
      headOther (locals.block i) (locals_separate locals different) (chunk i) 0
    refine ⟨finalMem,?_,?_,?_,?_,headFrame.trans tailFrame,
      tailAccess.trans headAccess,tailNext.trans headNext⟩
    · simpa only [List.foldr_cons,List.length_cons,Nat.mul_add,Nat.mul_one,Nat.add_comm,next]
        using first.trans tailRun
    · intro i member
      by_cases later : i ∈ tail
      · exact tailRead i later
      · have same : i = head := (List.mem_cons.mp member).resolve_right later
        subst i
        exact (tailOther head later).trans headRead
    · intro i absent
      have ne : i ≠ head := by intro same;apply absent;simp only [same,List.mem_cons_self]
      have notTail : i ∉ tail := fun member => absent (List.mem_cons_of_mem _ member)
      exact (tailOther i notTail).trans (distinct i ne)
    · intro c o
      exact (tailABI c o).trans (headOther abi.block (abi_separate abi locals head) c o)

theorem execute {m before : CC.Mem} (abi : ABI m) (locals : Locals m)
    (rights : ∀ i : Fin 9,CC.Mem.validAccess before (chunk i) (locals.block i) 0 .Writable = true) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ finalMem,
      InternalRun ge 27
        (.State procedure Arm64CiliumCallerCB.after k (allocation m).1 le before)
        (.State procedure after k (allocation m).1 le finalMem) ∧
      (∀ i,CC.Mem.load (chunk i) finalMem (locals.block i) 0 = some (value i)) ∧
      (∀ c o,CC.Mem.load c finalMem abi.block o = CC.Mem.load c before abi.block o) ∧
      FrameBelow m.nextblock before finalMem ∧ finalMem.access = before.access ∧
      finalMem.nextblock = before.nextblock := by
  obtain ⟨finalMem,run,reads,_,abiReads,frame,access,next⟩ :=
    run_rows abi locals (List.finRange 9) rights le k after
  refine ⟨finalMem,?_,(fun i => reads i (by simp)),abiReads,frame,access,next⟩
  rw [source,List.foldr_map]
  simpa only [List.length_finRange] using run

/-- Continue the actual callback/CB heap with all nine original defaults.
Current local rights are transported through real CB stores; no initial
allocator-access equality or provider frame is supplied. -/
theorem from_callbacks {m supplied : CC.Mem} {abi : ABI m} {ctx : CC.Block} {ctxOfs : CC.Integers.Ptrofs}
    {result : CC.Block} {ofs : CC.Integers.Ptrofs} {trace : CC.Trace} {k : CC.Cont}
    (locals : Locals m)
    (first : Arm64CiliumCallerMOVContextPrefix.First m abi ctx ctxOfs result ofs trace supplied k)
    {resultSecond : CC.Block} {ofsSecond : CC.Integers.Ptrofs} {traceSecond : CC.Trace} {suppliedSecond : CC.Mem}
    (outcome : Arm64CiliumCallerMOVContextPrefix.Final first resultSecond ofsSecond traceSecond suppliedSecond)
    (cbRights : ∀ i : Fin 5,CC.Mem.validAccess outcome.after .Mint32 abi.block (Arm64CiliumCallerCB.offset i) .Writable = true)
    (rights : ∀ i : Fin 9,CC.Mem.validAccess outcome.after (chunk i) (locals.block i) 0 .Writable = true) :
    ∃ finalMem,
      CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m) (CC.Eapp trace traceSecond)
        (.State procedure after k (allocation m).1
          (Arm64CiliumCallerMOVContextPrefix.secondTemps ctx ctxOfs result ofs resultSecond ofsSecond) finalMem) ∧
      (∀ i,CC.Mem.load (chunk i) finalMem (locals.block i) 0 = some (value i)) ∧
      (∀ i,CC.Mem.load .Mint32 finalMem abi.block (Arm64CiliumCallerCB.offset i) = some (.Vint (0#32))) ∧
      CC.Mem.load .Mint64 finalMem abi.block 0 = CC.Mem.load .Mint64 suppliedSecond abi.block 0 ∧
      CC.Mem.load .Mint64 finalMem abi.block 8 = some (.Vptr resultSecond ofsSecond) ∧
      FrameBelow m.nextblock suppliedSecond finalMem ∧ finalMem.access = suppliedSecond.access ∧
      finalMem.nextblock = suppliedSecond.nextblock := by
  obtain ⟨cbHeap,cbRun,cbReads,dataRead,endRead,cbFrame,cbAccess,cbNext⟩ :=
    Arm64CiliumCallerMOVCB.from_callbacks first outcome cbRights
  have currentAccess : cbHeap.access = outcome.after.access := cbAccess.trans outcome.access.symm
  have currentRights : ∀ i : Fin 9,CC.Mem.validAccess cbHeap (chunk i) (locals.block i) 0 .Writable = true :=
    fun i => (right_transport currentAccess (chunk i) (locals.block i) 0).trans (rights i)
  obtain ⟨finalMem,run,reads,abiReads,frame,access,frontier⟩ := execute abi locals currentRights
    (Arm64CiliumCallerMOVContextPrefix.secondTemps ctx ctxOfs result ofs resultSecond ofsSecond) k
  have full := star_trans cbRun run.sound
  refine ⟨finalMem,?_,reads,(fun i => (abiReads .Mint32 (Arm64CiliumCallerCB.offset i)).trans (cbReads i)),
    (abiReads .Mint64 0).trans dataRead,(abiReads .Mint64 8).trans endRead,cbFrame.trans frame,
    access.trans cbAccess,frontier.trans cbNext⟩
  simpa only [CC.Eapp,CC.E0,List.append_nil] using full

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVDefaults
