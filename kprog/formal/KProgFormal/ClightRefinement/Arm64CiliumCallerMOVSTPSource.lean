import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPStores

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPSource
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerSPPreindex (delta)

noncomputable def incomingEnv (le : CC.TempEnv) : CC.TempEnv :=
  Arm64CiliumCallerMOVSTPAlignment.resultEnv
    (Arm64CiliumCallerMOVSTPGuards.resultEnv
      (Arm64CiliumCallerMOVSTPPrefix.dispatchEnv (Arm64CiliumCallerMOVSTPPrefix.widthEnv le)))

private noncomputable def key (i : Fin 4) : CC.Ident :=
  if i.val = 0 then ___a64_pm_load else if i.val = 1 then ___a64_pm_slots
  else if i.val = 2 then ___a64_pm_hi else ___a64_l_width__1

private theorem control_frame (le : CC.TempEnv) (i : Fin 4) :
    (incomingEnv le).get (key i) =
      (Arm64CiliumCallerMOVSTPPrefix.dispatchEnv (Arm64CiliumCallerMOVSTPPrefix.widthEnv le)).get (key i) := by
  unfold incomingEnv
  rw [Arm64CiliumCallerMOVSTPAlignment.temp_frame _ (key i) (by exact (by decide +kernel : ∀ j : Fin 4, _t'13873 ≠ key j) i) (by exact (by decide +kernel : ∀ j : Fin 4, _t'244 ≠ key j) i) (by exact (by decide +kernel : ∀ j : Fin 4, _t'245 ≠ key j) i) (by exact (by decide +kernel : ∀ j : Fin 4, ___a64_l_pp__2 ≠ key j) i),
    Arm64CiliumCallerMOVSTPGuards.temp_frame _ (key i) (by exact (by decide +kernel : ∀ j : Fin 4, _t'215 ≠ key j) i) (by exact (by decide +kernel : ∀ j : Fin 4, _t'216 ≠ key j) i) (by exact (by decide +kernel : ∀ j : Fin 4, _t'217 ≠ key j) i) (by exact (by decide +kernel : ∀ j : Fin 4, _t'219 ≠ key j) i) (by exact (by decide +kernel : ∀ j : Fin 4, _t'220 ≠ key j) i)]

private theorem dispatch_width (le : CC.TempEnv) :
    (Arm64CiliumCallerMOVSTPPrefix.dispatchEnv (Arm64CiliumCallerMOVSTPPrefix.widthEnv le)).get ___a64_l_width__1 =
      some (.Vint (8#32)) := by
  unfold Arm64CiliumCallerMOVSTPPrefix.dispatchEnv
  rw [CC.PTree.gso ___a64_pm_hi ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso ___a64_pm_slots ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso ___a64_pm_load ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso ___a64_pm_access ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso _t'214 ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso ___a64_pm_index ___a64_l_width__1 _ _ (by decide +kernel),
    CC.PTree.gso ___kprog_a64_pair_idx ___a64_l_width__1 _ _ (by decide +kernel)]
  exact CC.PTree.gss _ _ _

/-- Derive all store control inputs from the original width and dispatch. -/
theorem incoming_values (le : CC.TempEnv) :
    (incomingEnv le).get ___a64_pm_load = some (.Vint (0#32)) ∧
    (incomingEnv le).get ___a64_pm_slots = some (.Vint (2#32)) ∧
    (incomingEnv le).get ___a64_pm_hi = some (.Vint (8#32)) ∧
    (incomingEnv le).get ___a64_l_width__1 = some (.Vint (8#32)) :=
  ⟨(control_frame le 0).trans (Arm64CiliumCallerMOVSTPPrefix.values _).2.2.1,
    (control_frame le 1).trans (Arm64CiliumCallerMOVSTPPrefix.values _).2.2.2.1,
    (control_frame le 2).trans (Arm64CiliumCallerMOVSTPPrefix.values _).2.2.2.2,
    (control_frame le 3).trans (dispatch_width le)⟩

/-- Original label4 width helper, dispatch, guards and alignment on the same heap. -/
theorem prefix_run {m before : CC.Mem} (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (le : CC.TempEnv) (sp : CC.Mem.load .Mint64 before (scalars.block 0) 0 = some (.Vlong delta))
    (k : CC.Cont) :
    InternalRun ge 110 (.State procedure Arm64CiliumCallerWidthPrefix.rest k (allocation m).1 le before)
      (.State procedure Arm64CiliumCallerMOVSTPAlignment.after (Arm64CiliumCallerMOVSTPPrefix.guardCont k)
        (allocation m).1 (incomingEnv le) before) :=
  (Arm64CiliumCallerMOVSTPGuards.from_first_str (m := m) (memory := before) le k).trans
    (Arm64CiliumCallerMOVSTPAlignment.execute (allocation m).1 _ before (scalars.block 0)
      (scalars.binding 0) sp (Arm64CiliumCallerMOVSTPPrefix.guardCont k))

/-- Exit the actual dispatch and width loops and reach the original successor. -/
theorem loop_exit (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 5
      (.State procedure .Sskip (Arm64CiliumCallerMOVSTPPrefix.guardCont k) e le memory)
      (.State procedure Arm64CiliumCallerMOVSTPPrefix.rest k e le memory) := by
  apply internalRun_of_steps
  all_goals
    simp only [Arm64CiliumCallerMOVSTPPrefix.guardCont,Arm64CiliumCallerMOVSTPPrefix.continuation,
      steps,InternalPath,InternalState,CC.doStep,CC.E0,CC.Eapp,List.nil_append] <;> trivial

noncomputable def resultEnv {m : CC.Mem} (header : Storage m)
    (wordCells : Cells false m) (tagCells : Cells true m) (le : CC.TempEnv)
    (value20 value19 original : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerMOVSTPStores.resultEnv header wordCells tagCells (incomingEnv le) value20 value19 original

/-- Execute original label4 STP to its actual successor using four derived stores. -/
theorem execute {m before : CC.Mem} (header : Storage m)
    (scalars : Arm64CiliumCallerEntryScalars.Locals m)
    (words : Table false m) (tags : Table true m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) (value20 value19 original : BitVec 64)
    (wordSlot20 : CC.Mem.load .Mint64 before words.block 160 = some (.Vptr (wordCells.block 20) 0))
    (word20 : CC.Mem.load .Mint64 before (wordCells.block 20) 0 = some (.Vlong value20))
    (tagSlot20 : CC.Mem.load .Mint64 before tags.block 160 = some (.Vptr (tagCells.block 20) 0))
    (tag20 : CC.Mem.load .Mint8unsigned before (tagCells.block 20) 0 = some (.Vint (0#32)))
    (wordSlot19 : CC.Mem.load .Mint64 before words.block 152 = some (.Vptr (wordCells.block 19) 0))
    (word19 : CC.Mem.load .Mint64 before (wordCells.block 19) 0 = some (.Vlong value19))
    (tagSlot19 : CC.Mem.load .Mint64 before tags.block 152 = some (.Vptr (tagCells.block 19) 0))
    (tag19 : CC.Mem.load .Mint8unsigned before (tagCells.block 19) 0 = some (.Vint (0#32)))
    (abi : CC.Mem.load .Mint8unsigned before (header.block 6) 0 = some (.Vint (1#32)))
    (sp : CC.Mem.load .Mint64 before (scalars.block 0) 0 = some (.Vlong delta))
    (write16 : CC.Mem.validAccess before .Mint64 (header.block 0) 16 .Writable = true)
    (write24 : CC.Mem.validAccess before .Mint64 (header.block 0) 24 .Writable = true)
    (writeTag : CC.Mem.validAccess before .Mint64 (header.block 2) 0 .Writable = true)
    (currentTag : CC.Mem.load .Mint64 before (header.block 2) 0 = some (.Vlong original))
    (k : CC.Cont) :
    ∃ firstWord : Arm64CiliumCallerMOVSTPWriterWord20.Store (before := before) header value20,
      ∃ firstTag : Arm64CiliumCallerMOVSTPWriterTag20.Store (before := firstWord.after) header original,
        ∃ secondWord : Arm64CiliumCallerMOVSTPWriterWord19.Store (before := firstTag.after) header value19,
          ∃ secondTag : Arm64CiliumCallerMOVSTPWriterTag19.Store (before := secondWord.after) header
              (Arm64CiliumCallerMOVSTPWriterTag20.updated original),
            CC.Star (CC.Step2 ge)
              (.State procedure Arm64CiliumCallerWidthPrefix.rest k (allocation m).1 le before)
              CC.E0 (.State procedure Arm64CiliumCallerMOVSTPPrefix.rest k (allocation m).1
                (resultEnv header wordCells tagCells le value20 value19 original) secondTag.after) := by
  have prefixRun := prefix_run scalars le sp k
  have inputs := incoming_values le
  obtain ⟨firstWord,firstTag,secondWord,secondTag,stores⟩ := Arm64CiliumCallerMOVSTPStores.execute
    header scalars words tags wordCells tagCells (incomingEnv le) value20 value19 original
    inputs.1 inputs.2.1 inputs.2.2.1 inputs.2.2.2
    wordSlot20 word20 tagSlot20 tag20 wordSlot19 word19 tagSlot19 tag19
    abi sp write16 write24 writeTag currentTag (Arm64CiliumCallerMOVSTPPrefix.guardCont k)
  have exit := loop_exit (allocation m).1
    (Arm64CiliumCallerMOVSTPStores.resultEnv header wordCells tagCells (incomingEnv le) value20 value19 original)
    secondTag.after k
  refine ⟨firstWord,firstTag,secondWord,secondTag,?_⟩
  simpa only [resultEnv,CC.Eapp,CC.E0,List.nil_append] using
    star_trans prefixRun.sound (star_trans stores exit.sound)

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSTPSource
