import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedReturnSuffix
import KProgFormal.ClightRefinement.Arm64CiliumCallerReturnOutcomes
import KProgFormal.ClightRefinement.Arm64CiliumCallerNativeStackMemory

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedReturnOutcomes
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64CiliumCallerInitializers (Cells)

noncomputable def incomingEnv {m : CC.Mem} (wordCells : Cells false m)
    (tagCells : Cells true m) (le : CC.TempEnv) : CC.TempEnv :=
  Arm64CiliumCallerR30Tag.resultEnv tagCells
    (Arm64CiliumCallerR30Word.resultEnv wordCells (Arm64CiliumCallerMemOffset.resultEnv le))
noncomputable def resultEnv {m : CC.Mem} (wordCells : Cells false m)
    (tagCells : Cells true m) (le : CC.TempEnv) (base : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerReturnOutcomes.resultEnv (incomingEnv wordCells tagCells le) base

/-- Resume each actual outcome at the exact linked-entry continuation. Cache
writes and frames concern the complete supplied heap; no provider is chosen. -/
theorem resume {m before supplied : CC.Mem}
    (locals : Arm64CiliumCallerDefaults.Locals m)
    (wordCells : Cells false m) (tagCells : Cells true m)
    (le : CC.TempEnv) (k : CC.Cont) (base : BitVec 64) (trace : CC.Trace)
    (provider : CC.externalCall Arm64OriginCache.inputEF (CC.Genv.toSenv ge.genv_genv)
      [.Vint (3#32)] before trace (.Vlong base) supplied)
    (access : supplied.access = (allocation m).2.access) :
    ∃ cache : Arm64CiliumCallerReturnMemory.Store (supplied := supplied) locals base,
      CC.Star (CC.Step2 ge)
        (.Callstate Arm64OriginCache.inputFunction [.Vint (3#32)]
          (Arm64CiliumCallerLinkedReturnSuffix.continuation wordCells tagCells le k) before)
        trace (.State procedure .Sskip (Arm64CiliumCallerLinkedReturnSuffix.groupCont k)
          (allocation m).1 (resultEnv wordCells tagCells le base) cache.after) ∧
      (resultEnv wordCells tagCells le base).get ___a64_store_value = some (.Vlong base) ∧
      (resultEnv wordCells tagCells le base).get ___a64_mat_value__1 = some (.Vlong base) := by
  obtain ⟨cache,run,value⟩ := Arm64CiliumCallerReturnOutcomes.provider_returns locals base trace
    provider access (incomingEnv wordCells tagCells le) (Arm64CiliumCallerLinkedReturnSuffix.groupCont k)
  exact ⟨cache,run,value,(Arm64CiliumCallerReturnOutcomes.values
    (incomingEnv wordCells tagCells le) base).2⟩

/-- The two cache stores preserve a separately established supplied-memory
region on any other allocated local, including the fresh private stack. -/
theorem cache_region {m supplied : CC.Mem} {locals : Arm64CiliumCallerDefaults.Locals m}
    {base : BitVec 64} (cache : Arm64CiliumCallerReturnMemory.Store (supplied := supplied) locals base)
    {id : CC.Ident} {ty : CC.Ty} {block : CC.Block}
    (binding : (allocation m).1.get id = some (block,ty))
    (notReturn : id ≠ Arm64CiliumCallerDefaults.name 3)
    (notValid : id ≠ Arm64CiliumCallerDefaults.name 5)
    (native : Reference.Memory) (offset : Int) (origin : BitVec 64) (size : Nat)
    (region : Arm64CiliumCallerNativeMemory.Region supplied native block offset origin size) :
    Arm64CiliumCallerNativeMemory.Region cache.after native block offset origin size :=
  Arm64CiliumCallerNativeStackMemory.transport block cache.access
    (Arm64CiliumCallerReturnMemory.bound_frame cache binding notReturn notValid)
    native offset origin size region

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedReturnOutcomes
