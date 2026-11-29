import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVSPInitializer
import KProgFormal.ClightRefinement.Arm64CiliumCallerMemOffset

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemOffset
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerMOVInitializerPrefix (Resources Rights)

/-- Leave the exact original preindex/alignment loops after the actual writer return. -/
theorem exit (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 5
      (.State procedure .Sskip (Arm64CiliumCallerMOVSPInitializer.continuation k) e le memory)
      (.State procedure Arm64CiliumCallerMemOffsetPrefix.stage
        (Arm64CiliumCallerStoreSuccessor.continuation k) e le memory) := by
  apply internalRun_of_steps
  all_goals
    simp only [Arm64CiliumCallerMOVSPInitializer.continuation,steps,InternalPath,
      InternalState,CC.doStep,CC.E0,CC.Eapp,List.nil_append] <;> trivial

/-- Original loop exits and numeric memory-offset code retain the complete current heap. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 77
      (.State procedure .Sskip (Arm64CiliumCallerMOVSPInitializer.continuation k) e le memory)
      (.State procedure Arm64CiliumCallerMemOffsetPrefix.rest
        (Arm64CiliumCallerStoreSuccessor.continuation k) e (Arm64CiliumCallerMemOffset.resultEnv le) memory) := by
  let outer := Arm64CiliumCallerStoreSuccessor.continuation k
  let inner := CC.Cont.Kloop1 Arm64CiliumCallerMemOffsetPrefix.body .Sbreak
    (.Kseq Arm64CiliumCallerMemOffsetPrefix.rest outer)
  have offsetPrefix := Arm64CiliumCallerMemOffsetPrefix.execute ge e le memory outer
  have numeric := Arm64CiliumCallerMemOffset.execute ge e le memory inner
  have leave : InternalRun ge 3
      (.State procedure .Sskip inner e (Arm64CiliumCallerMemOffset.resultEnv le) memory)
      (.State procedure Arm64CiliumCallerMemOffsetPrefix.rest outer e
        (Arm64CiliumCallerMemOffset.resultEnv le) memory) := by
    apply internalRun_of_steps
    all_goals
      simp only [inner,steps,InternalPath,InternalState,CC.doStep,CC.E0,CC.Eapp,List.nil_append] <;> trivial
  exact (exit e le memory k).trans (offsetPrefix.trans (numeric.trans leave))

theorem offset_zero (le : CC.TempEnv) :
    (Arm64CiliumCallerMemOffset.resultEnv le).get ___a64_store_off = some (.Vlong (0#64)) :=
  (Arm64CiliumCallerMemOffset.values le).2.2.2.2

/-- Same constructive suffix/writer and numeric code reach the original first-STR source. -/
theorem initialized {m before : CC.Mem} (r : Resources m) (rights : Rights r before)
    (ctx : CC.Block) (ofs : CC.Integers.Ptrofs) (le : CC.TempEnv) (k : CC.Cont)
    (input : le.get _ctx = some (.Vptr ctx ofs)) :
    ∃ initialized finalLe,∃ written : Arm64CiliumCallerSPWriteMemory.Store
        (before := initialized) r.header r.sources r.scalars,
      InternalRun ge 863
        (.State procedure Arm64CiliumCallerVectorSource.after k (allocation m).1 le before)
        (.State procedure Arm64CiliumCallerMemOffsetPrefix.rest
          (Arm64CiliumCallerStoreSuccessor.continuation k) (allocation m).1
          (Arm64CiliumCallerMemOffset.resultEnv (Arm64CiliumCallerMOVSPInitializer.resultEnv finalLe)) written.after) ∧
      (Arm64CiliumCallerMemOffset.resultEnv (Arm64CiliumCallerMOVSPInitializer.resultEnv finalLe)).get
        ___a64_store_off = some (.Vlong (0#64)) ∧
      Arm64CiliumCallerHeaderSequence.Initialized r.header r.sources written.after 12 ∧
      Arm64EntryMemory.borrowed written.after.nextblock .Mint64 written.after (.Vptr r.header.block 0)
        Arm64Program._sp = some (.Vlong Arm64CiliumCallerSPPreindex.delta) ∧
      FrameBelow m.nextblock before written.after ∧ written.after.access = before.access ∧
      written.after.nextblock = before.nextblock := by
  obtain ⟨initialized,finalLe,written,run,index,context,ptrs,tail,header,sp,xdp,borrowed,frame,access,frontier⟩ :=
    Arm64CiliumCallerMOVSPInitializer.execute r rights ctx ofs le k input
  exact ⟨initialized,finalLe,written,
    run.trans (execute (allocation m).1 (Arm64CiliumCallerMOVSPInitializer.resultEnv finalLe) written.after k),
    offset_zero _,header,borrowed,frame,access,frontier⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVMemOffset
