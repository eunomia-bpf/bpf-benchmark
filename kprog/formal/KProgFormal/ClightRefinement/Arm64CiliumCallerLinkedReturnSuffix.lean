import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedEntrySPPrefix
import KProgFormal.ClightRefinement.Arm64CiliumCallerReturnProvider

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedReturnSuffix
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerEntryScalars (Locals)
open Arm64CiliumCallerTables (Table)
open Arm64CiliumCallerInitializers (Cells)

noncomputable def groupCont (k : CC.Cont) : CC.Cont :=
  .Kloop1 (.Ssequence Arm64CiliumCallerR30Word.reader Arm64CiliumCallerR30Word.afterWord) .Sbreak
    (.Kseq Arm64CiliumCallerR30Word.rest (Arm64CiliumCallerStoreSuccessor.continuation k))
noncomputable def resultEnv {m : CC.Mem} (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) : CC.TempEnv :=
  Arm64CiliumCallerReturnProvider.resultEnv (Arm64CiliumCallerR30Tag.resultEnv tagCells
    (Arm64CiliumCallerR30Word.resultEnv wordCells (Arm64CiliumCallerMemOffset.resultEnv le)))
noncomputable def continuation {m : CC.Mem} (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall (some _t'157) procedure (allocation m).1 (resultEnv wordCells tagCells le)
    (Arm64CiliumCallerReturnProvider.continuation (groupCont k))

/-- Resume the EXACT supplied SPStore, not a freshly chosen preindex result.
All143 source steps preserve its after-heap and reach the original kind3
external boundary. No external return, existence or purity is assumed. -/
theorem resume {m before : CC.Mem} {header : Header m} {sources : Sources m} {scalars : Locals m}
    (result : Arm64CiliumCallerSPWriteMemory.Store (before := before) header sources scalars)
    (words : Table false m) (tags : Table true m) (wordCells : Cells false m) (tagCells : Cells true m)
    (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs) (inputs : Fin 30 → BitVec 64)
    (slots : ∀ i : Fin 31,CC.Mem.load .Mint64 before words.block (8*(i.val : Int)) =
      some (.Vptr (wordCells.block i) 0))
    (tagSlots : ∀ i : Fin 31,CC.Mem.load .Mint64 before tags.block (8*(i.val : Int)) =
      some (.Vptr (tagCells.block i) 0))
    (current : Arm64CiliumCallerContextEntry.CurrentGPR m before ctx ctxOfs inputs)
    (locals : Arm64CiliumCallerDefaults.Locals m)
    (zero : CC.Mem.load .Mint8unsigned before (locals.block 5) 0 = some (.Vint (0#32)))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 143
      (.State procedure .Sskip (Arm64CiliumCallerLinkedEntrySPPrefix.continuation k) (allocation m).1 le result.after)
      (.Callstate Arm64OriginCache.inputFunction [.Vint (3#32)]
        (continuation wordCells tagCells le k) result.after) := by
  let baseK := Arm64CiliumCallerStoreSuccessor.continuation k
  let offsetK := CC.Cont.Kloop1 Arm64CiliumCallerMemOffsetPrefix.body .Sbreak
    (.Kseq Arm64CiliumCallerMemOffsetPrefix.rest baseK)
  let numericEnv := Arm64CiliumCallerMemOffset.resultEnv le
  let wordEnv := Arm64CiliumCallerR30Word.resultEnv wordCells numericEnv
  let tagEnv := Arm64CiliumCallerR30Tag.resultEnv tagCells wordEnv
  have bridge : InternalRun ge 3
      (.State procedure .Sskip (Arm64CiliumCallerLinkedEntrySPPrefix.continuation k) (allocation m).1 le result.after)
      (.State procedure Arm64CiliumCallerMemOffsetPrefix.stage baseK (allocation m).1 le result.after) := by
    apply internalRun_of_steps
    all_goals simp only [steps,InternalPath,InternalState,CC.doStep,
      Arm64CiliumCallerLinkedEntrySPPrefix.continuation,baseK,CC.E0,CC.Eapp,List.nil_append] <;> trivial
  have offsetRun := Arm64CiliumCallerMemOffsetPrefix.execute ge (allocation m).1 le result.after baseK
  have numeric := Arm64CiliumCallerMemOffset.execute ge (allocation m).1 le result.after offsetK
  have wordBridge : InternalRun ge 6
      (.State procedure .Sskip offsetK (allocation m).1 numericEnv result.after)
      (.State procedure Arm64CiliumCallerR30Word.reader
        (.Kseq Arm64CiliumCallerR30Word.afterWord (groupCont k)) (allocation m).1 numericEnv result.after) := by
    apply internalRun_of_steps
    all_goals simp only [steps,InternalPath,InternalState,CC.doStep,offsetK,baseK,groupCont,
      Arm64CiliumCallerR30Word.stage,Arm64CiliumCallerR30Word.source,CC.E0,CC.Eapp,List.nil_append] <;> trivial
  have wordRun := Arm64CiliumCallerR30Word.execute result words wordCells tagCells ctx ctxOfs inputs
    slots current numericEnv (.Kseq Arm64CiliumCallerR30Word.afterWord (groupCont k))
  have tagBridge : InternalRun ge 2
      (.State procedure .Sskip (.Kseq Arm64CiliumCallerR30Word.afterWord (groupCont k)) (allocation m).1 wordEnv result.after)
      (.State procedure Arm64CiliumCallerR30Tag.reader (.Kseq Arm64CiliumCallerR30Tag.after (groupCont k))
        (allocation m).1 wordEnv result.after) := by
    change InternalRun ge 2
      (.State procedure .Sskip (.Kseq Arm64CiliumCallerR30Tag.stage (groupCont k)) (allocation m).1 wordEnv result.after)
      (.State procedure Arm64CiliumCallerR30Tag.reader (.Kseq Arm64CiliumCallerR30Tag.after (groupCont k))
        (allocation m).1 wordEnv result.after)
    rw [Arm64CiliumCallerR30Tag.source]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))
  have tagRun := Arm64CiliumCallerR30Tag.execute result tags wordCells tagCells ctx ctxOfs inputs
    tagSlots current wordEnv (.Kseq Arm64CiliumCallerR30Tag.after (groupCont k))
  have leave : InternalRun ge 1
      (.State procedure .Sskip (.Kseq Arm64CiliumCallerR30Tag.after (groupCont k)) (allocation m).1 tagEnv result.after)
      (.State procedure Arm64CiliumCallerReturnProvider.stage (groupCont k) (allocation m).1 tagEnv result.after) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have values := Arm64CiliumCallerR30Tag.values wordCells tagCells numericEnv
  have materialize := Arm64CiliumCallerReturnProvider.execute locals
    (Arm64CiliumCallerReturnProvider.valid_frame result locals zero) tagEnv values.1 values.2 (groupCont k)
  have call := Arm64CiliumCallerReturnProvider.call_ready (m := m) (resultEnv wordCells tagCells le)
    result.after (Arm64CiliumCallerReturnProvider.continuation (groupCont k))
  exact (((((((((bridge.trans offsetRun).trans numeric).trans wordBridge).trans wordRun).trans tagBridge).trans
    tagRun).trans leave).trans materialize).trans call)

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedReturnSuffix
