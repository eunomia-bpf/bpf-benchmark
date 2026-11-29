import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVFlags

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVLRPlaceholder
open Arm64CiliumCallerLink (procedure allocation LRLocal)
open Arm64CiliumCallerLinkedMOVProgram (ge)

/-- The actual source LR-local binding/range comes from the current allocator.
It is distinct from a claim about architectural X30 or a materialized return address. -/
theorem resources (m : CC.Mem) : Nonempty (LRLocal m) := by
  have names : CC.listNorepet (CC.varNames procedure.fn_vars) := by
    cases Arm64CiliumCallerMOVAllocation.entry_valid m .Vundef with
    | intro hn _ _ _ _ => exact hn
  have member : (Arm64CiliumCallerUnit.___a64_lr,CC.tulong) ∈ procedure.fn_vars := by decide +kernel
  obtain ⟨block,binding⟩ := allocated_local_binding (Arm64CiliumCallerMOVAllocation.allocated m) names member
  have live := (Arm64CiliumCallerMOVAllocation.storage m).1 _ _ binding
  have size : CC.sizeof ge.genv_cenv CC.tulong = 8 := rfl
  exact ⟨⟨block,binding,live.1,live.2.1,by simpa only [size] using live.2.2⟩⟩

/-- Three original sequence/assignment/skip transitions store the actual
source placeholder0, deriving success from its current local Mint64 right. -/
theorem execute {m before : CC.Mem} (lr : LRLocal m)
    (writable : CC.Mem.validAccess before .Mint64 lr.block 0 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ after,
      InternalRun ge 3 (.State procedure Arm64CiliumCallerFlags.after k (allocation m).1 le before)
        (.State procedure Arm64CiliumCallerFlags.vectorStart k (allocation m).1 le after) ∧
      CC.Mem.store .Mint64 before lr.block 0 (.Vlong (0#64)) = some after ∧
      CC.Mem.load .Mint64 after lr.block 0 = some (.Vlong (0#64)) ∧
      (∀ b,b ≠ lr.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c before b o) ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧ after.nextblock = before.nextblock := by
  obtain ⟨after,stored⟩ : ∃ after,CC.Mem.store .Mint64 before lr.block 0 (.Vlong (0#64)) = some after := by
    simp only [CC.Mem.store,writable,ite_true]
    exact ⟨_,rfl⟩
  have assigned : CC.doAssignLoc ge.genv_cenv CC.tulong before lr.block (0#64) .Full (.Vlong (0#64)) = some after := stored
  have cast : CC.Cop.semCast (.Vint (0#32)) CC.tint CC.tulong before = some (.Vlong (0#64)) := rfl
  have step : CC.Step2 ge
      (.State procedure (.Sassign (.Evar Arm64CiliumCallerUnit.___a64_lr CC.tulong) (.Econst_int (0#32) CC.tint))
        (.Kseq Arm64CiliumCallerFlags.vectorStart k) (allocation m).1 le before) CC.E0
      (.State procedure .Sskip (.Kseq Arm64CiliumCallerFlags.vectorStart k) (allocation m).1 le after) := by
    apply CC.Step.assign
    · exact .Evar_local _ _ _ lr.binding
    · exact .Econst_int _ _
    · exact cast
    · exact CC.doAssignLoc_sound _ _ _ _ _ _ _ _ assigned
  have run : InternalRun ge 3 (.State procedure Arm64CiliumCallerFlags.after k (allocation m).1 le before)
      (.State procedure Arm64CiliumCallerFlags.vectorStart k (allocation m).1 le after) := by
    rw [Arm64CiliumCallerFlags.after_source]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial step (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)))
  exact ⟨after,run,stored,CC.Mem.load_store_same stored,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store lr.fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩

/-- Continue the SAME actual four-flag chain to vector callback0, retaining
its exact supplied effects and trace; no _i initialization or native LR0 is asserted. -/
theorem from_flags {m before beforeLR : CC.Mem} {inputs : Fin 4 → BitVec 64} {trace : CC.Trace}
    (flags : Arm64CiliumCallerMOVFlags.Chain m inputs 0 4 before trace beforeLR) (lr : LRLocal m)
    (writable : CC.Mem.validAccess beforeLR .Mint64 lr.block 0 .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ after,
      CC.Star (CC.Step2 ge) (.State procedure Arm64CiliumCallerInitializers.afterTables k (allocation m).1 le before) trace
        (.State procedure Arm64CiliumCallerFlags.vectorStart k (allocation m).1
          (Arm64CiliumCallerFlagSequence.finalTemps inputs 0 4 le) after) ∧
      CC.Mem.load .Mint64 after lr.block 0 = some (.Vlong (0#64)) ∧
      (∀ b,b ≠ lr.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c beforeLR b o) ∧
      FrameBelow m.nextblock beforeLR after ∧ after.access = beforeLR.access ∧ after.nextblock = beforeLR.nextblock := by
  obtain ⟨after,run,stored,read,blocks,frame,access,frontier⟩ := execute lr writable
    (Arm64CiliumCallerFlagSequence.finalTemps inputs 0 4 le) k
  have full := star_trans (Arm64CiliumCallerMOVFlags.whole flags le k) run.sound
  refine ⟨after,?_,read,blocks,frame,access,frontier⟩
  simpa only [CC.E0,CC.Eapp,List.append_nil] using full

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVLRPlaceholder
