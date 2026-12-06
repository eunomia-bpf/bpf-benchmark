import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondPost

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondProvider
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

/-- Compose the current second-byte tag6 pointer resolution, non-null comparison,
and data continuation on the same heap. -/
theorem execute {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    (memory : CC.Mem) (table wordTable cell word target : CC.Block)
    (tableBinding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 64 = some (.Vptr cell 0))
    (tag : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint 6))
    (wordBinding : e.get ___a64_cells = some (wordTable,CC.tarray (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (wordSlot : CC.Mem.load .Mint64 memory wordTable 64 = some (.Vptr word 0))
    (stored : CC.Mem.load .Mint64 memory word 0 = some (.Vptr target 0))
    (valid : CC.Val.weakValidPtr (CC.Mem.validPointer memory) target 0 = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    CC.Star (CC.Step2 ge)
      (.State procedure Arm64CiliumCallerConfigByteCBZContinue.fallCall
        (Arm64CiliumCallerConfigByteCBZContinue.fallCont k) e le memory) CC.E0
      (.State procedure Arm64CiliumCallerConfigByteSecondExit.data
        (Arm64CiliumCallerConfigByteSecondExit.continuation k) e
        (Arm64CiliumCallerConfigByteSecondExit.resultEnv le cell word target) memory) := by
  have «prefix» := Arm64CiliumCallerConfigByteSecondFault.from_fallthrough entered memory table wordTable cell word target
    tableBinding slot tag wordBinding wordSlot stored le k
  have resolved := Arm64CiliumCallerConfigByteSecondInput.leave e le cell word target k memory valid
  have exits := Arm64CiliumCallerConfigByteSecondExit.execute e le cell word target k memory
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using
    star_trans «prefix».sound (star_trans resolved.sound exits.sound)

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondProvider
