import KProgFormal.ClightRefinement.Arm64CiliumCallerStoreSuccessor

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedWidthEntry
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerHeaderTailValues (Storage)
open Arm64CiliumCallerEntryScalars (Locals)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)
open Arm64CiliumCallerSPPreindex (delta)

private theorem resolved :
    (CC.Genv.findSymbol ge.genv_genv _arm64_width_effective).bind
      (CC.Genv.findFunctPtr ge.genv_genv) = some (.Internal f_arm64_width_effective) := by
  run_tac do
    let goal ← Lean.Elab.Tactic.getMainGoal
    let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
    goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
    Lean.Elab.Tactic.replaceMainGoal []

theorem callee_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv _arm64_width_effective = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal f_arm64_width_effective) :=
  (Option.bind_eq_some_iff (x := CC.Genv.findSymbol ge.genv_genv _arm64_width_effective)
    (f := CC.Genv.findFunctPtr ge.genv_genv) (b := .Internal f_arm64_width_effective)).mp resolved

noncomputable def resultEnv (le : CC.TempEnv) : CC.TempEnv :=
  Arm64CiliumCallerSPAlignment.resultEnv
    (Arm64CiliumCallerOperandGuard.resultEnv (Arm64CiliumCallerWidthPrefix.resultEnv le))

/-- Execute the actual source width helper and the two original guards in the
linked world, retaining the same heap and original enclosing continuations. -/
theorem execute {m before : CC.Mem} (scalars : Locals m)
    (reads : ∀ i : Fin 2,CC.Mem.load (Arm64CiliumCallerEntryScalars.chunk i)
      before (scalars.block i) 0 = some (Arm64CiliumCallerEntryScalars.value i))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 46
      (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 le before)
      (.State procedure Arm64CiliumCallerSPAlignment.tail
        (.Kloop1 Arm64CiliumCallerSPAlignment.body .Sbreak
          (.Kseq Arm64CiliumCallerMemOffsetPrefix.stage (Arm64CiliumCallerStoreSuccessor.continuation k)))
        (allocation m).1 (resultEnv le) before) := by
  let outer := CC.Cont.Kloop1 Arm64CiliumCallerWidthPrefix.body .Sbreak
    (.Kseq Arm64CiliumCallerWidthPrefix.rest k)
  have widthRun := Arm64CiliumCallerWidthPrefix.execute_in ge callee_lookup (m := m) (memory := before) le k
  have guardRun := Arm64CiliumCallerOperandGuard.execute_in ge (allocation m).1
    (Arm64CiliumCallerWidthPrefix.resultEnv le) before outer
  have alignmentRun := Arm64CiliumCallerSPAlignment.execute_in ge scalars reads
    (Arm64CiliumCallerOperandGuard.resultEnv (Arm64CiliumCallerWidthPrefix.resultEnv le))
    (Arm64CiliumCallerStoreSuccessor.continuation k)
  exact widthRun.trans (guardRun.trans alignmentRun)

/-- The real helper's returned uchar and source assignment derive width8. -/
theorem width_value (le : CC.TempEnv) :
    (resultEnv le).get ___a64_l_width = some (.Vint (8#32)) := by
  simp +decide only [resultEnv,Arm64CiliumCallerSPAlignment.resultEnv,
    Arm64CiliumCallerOperandGuard.resultEnv,Arm64CiliumCallerWidthPrefix.resultEnv,CC.PTree.gso,CC.PTree.gss]

/-- The original width call supplies the writer width, rather than a new width
premise. The same provider outcome, stores, trace and final reads are retained. -/
theorem outcomes {m before : CC.Mem} (header : Header m) (sources : Sources m)
    (storage : Storage m) (scalars : Locals m)
    (words : Table false m) (tags : Table true m) (wordCells : Cells false m) (tagCells : Cells true m)
    (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs) (inputs : Fin 30 → BitVec 64)
    (slots : ∀ i : Fin 31, CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) =
      some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31, CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) =
      some (.Vptr (tagCells.block i) 0))
    (current : Arm64CiliumCallerContextEntry.CurrentGPR m before ctx ctxOfs inputs)
    (access : before.access = (allocation m).2.access)
    (pointers : Arm64CiliumCallerHeaderSequence.Initialized header sources before 12)
    (reads : ∀ i : Fin 2, CC.Mem.load (Arm64CiliumCallerEntryScalars.chunk i)
      before (scalars.block i) 0 = some (Arm64CiliumCallerEntryScalars.value i))
    (locals : Arm64CiliumCallerDefaults.Locals m)
    (zero : CC.Mem.load .Mint8unsigned before (locals.block 5) 0 = some (.Vint (0#32)))
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ spResult : Arm64CiliumCallerSPWriteMemory.Store (before := before) header sources scalars,
      Arm64EntryMemory.borrowed spResult.after.nextblock .Mint64 spResult.after (.Vptr header.block 0)
        Arm64Program._sp = some (.Vlong delta) ∧
      ∀ (base original : BitVec 64) (trace : CC.Trace) (supplied : CC.Mem),
        CC.externalCall Arm64OriginCache.inputEF (CC.Genv.toSenv ge.genv_genv)
          [.Vint (3#32)] spResult.after trace (.Vlong base) supplied →
        supplied.access = (allocation m).2.access →
        CC.Mem.load .Mint64 supplied (scalars.block 0) 0 = some (.Vlong delta) →
        CC.Mem.load .Mint8unsigned supplied (storage.block 6) 0 = some (.Vint (1#32)) →
        CC.Mem.load .Mint64 supplied tags.block 240 = some (.Vptr (tagCells.block ⟨30,by decide⟩) 0) →
        CC.Mem.load .Mint8unsigned supplied (tagCells.block ⟨30,by decide⟩) 0 = some (.Vint (10#32)) →
        CC.Mem.load .Mint64 supplied (storage.block 2) 0 = some (.Vlong original) →
        ∃ cache : Arm64CiliumCallerReturnMemory.Store (supplied := supplied) locals base,
          ∃ word : Arm64CiliumCallerMemoryWriterWord.Store (before := cache.after) storage base,
            ∃ payload : Arm64CiliumCallerMemoryWriterPayload.Store (before := word.after) storage,
              ∃ tag : Arm64CiliumCallerMemoryWriterTag.Store (before := payload.after) storage original,
                CC.Star (CC.Step2 ge)
                  (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 le before)
                  trace (.State procedure Arm64CiliumCallerWidthPrefix.rest k (allocation m).1
                    (Arm64CiliumCallerPostindex.resultEnv (Arm64CiliumCallerMemoryWriterTail.resultEnv
                      (Arm64CiliumCallerMemoryWriterTail.incomingEnv storage wordCells tagCells (resultEnv le) base original)))
                    tag.after) ∧
                CC.Mem.load .Mint64 tag.after (storage.block 0) 0 = some (.Vlong base) ∧
                CC.Mem.load .Mint64 tag.after (storage.block 1) 0 = some (.Vlong (0#64)) ∧
                CC.Mem.load .Mint64 tag.after (storage.block 2) 0 =
                  some (.Vlong (Arm64CiliumCallerMemoryWriterTag.updated original)) ∧
                CC.Mem.load .Mint64 tag.after (scalars.block 0) 0 = some (.Vlong delta) := by
  obtain ⟨spResult,spRead,returned⟩ := Arm64CiliumCallerStoreSuccessor.outcomes
    header sources storage scalars words tags wordCells tagCells ctx ctxOfs inputs slots tagSlots
    current access pointers reads locals zero (resultEnv le) (width_value le) k
  refine ⟨spResult,spRead,?_⟩
  intro base original trace supplied provider suppliedAccess suppliedSP abi slot suppliedTag tagword
  obtain ⟨cache,word,payload,tag,run,dataRead,payloadRead,tagRead,spFinal⟩ :=
    returned base original trace supplied provider suppliedAccess suppliedSP abi slot suppliedTag tagword
  refine ⟨cache,word,payload,tag,?_,dataRead,payloadRead,tagRead,spFinal⟩
  simpa only [CC.Eapp,CC.E0,List.nil_append] using star_trans (execute scalars reads le k).sound run

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedWidthEntry
