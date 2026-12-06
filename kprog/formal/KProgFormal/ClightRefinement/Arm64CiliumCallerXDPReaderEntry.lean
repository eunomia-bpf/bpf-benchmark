import KProgFormal.ClightRefinement.Arm64CiliumCallerXDPReaderReturn

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerXDPReaderEntry
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64MemcpyReadCall (reader)

/-- These are the actual seven arguments for the retained R19 pair reader,
not the earlier memcpy R1/width1 arguments. Each half has offset0 or8. -/
def arguments (entry : CC.Block) (extra : BitVec 64) : List CC.Val :=
  [.Vptr entry 0,.Vlong 19,.Vlong 255,.Vint 255,.Vlong 0,.Vlong extra,.Vint 8]

private noncomputable def undefTemps : CC.TempEnv := CC.createUndefTemps reader.fn_temps

noncomputable def initialTemps (entry : CC.Block) (extra : BitVec 64) : CC.TempEnv :=
  (((((((undefTemps.set Arm64Program._entry (.Vptr entry 0)).set Arm64Program._base (.Vlong 19)).set
    Arm64Program._index (.Vlong 255)).set Arm64Program._aux (.Vint 255)).set
    Arm64Program._imm (.Vlong 0)).set Arm64Program._extra (.Vlong extra)).set
    Arm64Program._width (.Vint 8))

/-- The SAME actual allocator and linked composite environment are used by
entry, offset execution, and later return. No second reader entry is chosen. -/
noncomputable def allocation (before : CC.Mem) : CC.Env × CC.Mem :=
  CC.doAllocVariables ge.genv_cenv CC.emptyEnv before reader.fn_vars

theorem allocated (before : CC.Mem) :
    CC.AllocVariables ge.genv_cenv CC.emptyEnv before reader.fn_vars (allocation before).1 (allocation before).2 :=
  CC.doAllocVariables_sound _ _ _ _ _ _ (Prod.eta (allocation before)).symm

theorem entry_valid (before : CC.Mem) (entry : CC.Block) (extra : BitVec 64) :
    CC.FunctionEntry2 ge reader (arguments entry extra) before
      (allocation before).1 (initialTemps entry extra) (allocation before).2 := by
  apply CC.FunctionEntry2.intro
  · decide +kernel
  · decide +kernel
  · have chunks :
        CC.listDisjoint (CC.varNames reader.fn_params)
          (CC.varNames Arm64Program.l_kprog_arm64_program_memory_read_temps_0) ∧
        CC.listDisjoint (CC.varNames reader.fn_params)
          (CC.varNames Arm64Program.l_kprog_arm64_program_memory_read_temps_1) := by
      constructor <;> decide +kernel
    intro id present other
    change id ∈ CC.varNames
      (Arm64Program.l_kprog_arm64_program_memory_read_temps_0 ++
       Arm64Program.l_kprog_arm64_program_memory_read_temps_1) at other
    simp only [CC.varNames,List.map_append,List.mem_append] at other
    exact other.elim (chunks.1 id present) (chunks.2 id present)
  · exact allocated before
  · rfl

/-- Entry allocates the original thirteen locals and follows the actual
sequence/loop decomposition in four real transitions. -/
theorem enter (before : CC.Mem) (entry : CC.Block) (extra : BitVec 64) (k : CC.Cont) :
    InternalRun ge 4
      (.Callstate (.Internal reader) (arguments entry extra) k before)
      (.State reader Arm64MemcpyReadSource.offset (Arm64MemcpyReadSource.continuation k)
        (allocation before).1 (initialTemps entry extra) (allocation before).2) := by
  refine .step trivial (.internal_function _ _ _ _ _ _ _ (entry_valid before entry extra)) ?_
  rw [Arm64MemcpyReadSource.source.1]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [Arm64MemcpyReadSource.source.2.1]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [Arm64MemcpyReadSource.source.2.2]
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

structure Inputs (entry : CC.Block) (extra : BitVec 64) (le : CC.TempEnv) : Prop where
  entryRead : le.get Arm64Program._entry = some (.Vptr entry 0)
  base : le.get Arm64Program._base = some (.Vlong 19)
  width : le.get Arm64Program._width = some (.Vint 8)
  offsetRead : le.get Arm64Program.___a64_memory_off = some (.Vlong extra)

/-- The SAME actual temp setters preserve the R19/width8 call inputs while
the original offset setter establishes the requested half offset. -/
theorem inputs (entry : CC.Block) (extra : BitVec 64) :
    Inputs entry extra (Arm64MemcpyReadOffset.temps (initialTemps entry extra) extra) := by
  have initial :
      (initialTemps entry extra).get Arm64Program._entry = some (.Vptr entry 0) ∧
      (initialTemps entry extra).get Arm64Program._base = some (.Vlong 19) ∧
      (initialTemps entry extra).get Arm64Program._width = some (.Vint 8) := by
    simp +decide only [initialTemps,CC.PTree.gso,CC.PTree.gss]
  refine ⟨?_,?_,?_,CC.PTree.gss _ _ _⟩
  · simpa +decide only [Arm64MemcpyReadOffset.temps,CC.PTree.gso] using
      (Arm64MemcpyReadOffset.kept (initialTemps entry extra) Arm64Program._entry (by decide +kernel)).trans initial.1
  · simpa +decide only [Arm64MemcpyReadOffset.temps,CC.PTree.gso] using
      (Arm64MemcpyReadOffset.kept (initialTemps entry extra) Arm64Program._base (by decide +kernel)).trans initial.2.1
  · simpa +decide only [Arm64MemcpyReadOffset.temps,CC.PTree.gso] using
      (Arm64MemcpyReadOffset.kept (initialTemps entry extra) Arm64Program._width (by decide +kernel)).trans initial.2.2

/-- The original call reaches its actual tag loop in78 real steps. The
original linked allocation, argument temp bindings and caller frame are kept;
no whole-reader-success or final tag/read relation is supplied. -/
theorem execute (before : CC.Mem) (entry : CC.Block) (extra : BitVec 64) (k : CC.Cont) :
    InternalRun ge 78
      (.Callstate (.Internal reader) (arguments entry extra) k before)
      (.State reader Arm64MemcpyReadOffset.tagRest (Arm64MemcpyReadSource.outerCont k)
        (allocation before).1 (Arm64MemcpyReadOffset.temps (initialTemps entry extra) extra)
        (allocation before).2) ∧
    Inputs entry extra (Arm64MemcpyReadOffset.temps (initialTemps entry extra) extra) ∧
    CC.FunctionEntry2 ge reader (arguments entry extra) before
      (allocation before).1 (initialTemps entry extra) (allocation before).2 ∧
    FrameBelow before.nextblock before (allocation before).2 := by
  have indexRead : (initialTemps entry extra).get Arm64Program._index = some (.Vlong 255) := by
    simp +decide only [initialTemps,CC.PTree.gso,CC.PTree.gss]
  have immRead : (initialTemps entry extra).get Arm64Program._imm = some (.Vlong 0) := by
    simp +decide only [initialTemps,CC.PTree.gso,CC.PTree.gss]
  have auxRead : (initialTemps entry extra).get Arm64Program._aux = some (.Vint 255) := by
    simp +decide only [initialTemps,CC.PTree.gso,CC.PTree.gss]
  have extraRead : (initialTemps entry extra).get Arm64Program._extra = some (.Vlong extra) := by
    simp +decide only [initialTemps,CC.PTree.gso,CC.PTree.gss]
  have offsetRun := Arm64MemcpyReadOffset.to_tag (world := ge) (allocation before).1
    (initialTemps entry extra) (allocation before).2 (Arm64MemcpyReadSource.outerCont k)
    extra indexRead immRead auxRead extraRead
  refine ⟨(enter before entry extra k).trans offsetRun,inputs entry extra,entry_valid before entry extra,?_⟩
  exact (FrameBelow.allocVariables (allocated before) before.nextblock (Nat.le_refl _)).2

end KProgFormal.ClightRefinement.Arm64CiliumCallerXDPReaderEntry
