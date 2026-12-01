import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondPost

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondProvider
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

/-- The original second-byte width/tag/guard prefix, actual kind6 external
execution and both original fault exits compose with the FULL callee trace and
arbitrary returned heap. Current pre-call observations justify this boundary;
post-call resources are established on the returned heap by the caller of the
subsequent data proof. No purity, heap identity or selected answer is assumed. -/
theorem execute {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    (before supplied : CC.Mem) (table cell xdp : CC.Block)
    (tableBinding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 before table 64 = some (.Vptr cell 0))
    (tag : CC.Mem.load .Mint8unsigned before cell 0 = some (.Vint 6))
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdp,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned before xdp 0 = some (.Vint 1))
    (le : CC.TempEnv) (k : CC.Cont) (trace : CC.Trace) (answer : BitVec 64)
    (external : CC.externalCall Arm64OriginCache.inputEF (CC.Genv.toSenv ge.genv_genv)
      [.Vint 6] before trace (.Vlong answer) supplied) :
    CC.Star (CC.Step2 ge)
      (.State procedure Arm64CiliumCallerConfigByteCBZContinue.fallCall
        (Arm64CiliumCallerConfigByteCBZContinue.fallCont k) e le before) trace
      (if answer = (0#64) then
        .State procedure Arm64CiliumCallerConfigByteSecondExit.data
          (Arm64CiliumCallerConfigByteSecondExit.continuation k) e
          (Arm64CiliumCallerConfigByteSecondExit.resultEnv le cell answer) supplied
       else
        .State procedure Arm64CiliumCallerConfigByteSecondExit.writeFault
          (Arm64CiliumCallerConfigByteSecondExit.faultContinuation k) e
          (Arm64CiliumCallerConfigByteSecondExit.resultEnv le cell answer) supplied) := by
  have «prefix» := Arm64CiliumCallerConfigByteSecondFault.from_fallthrough entered before table cell xdp
    tableBinding slot tag xdpBinding xdpRead le k
  have returned := Arm64CiliumCallerConfigByteSecondInput.execute e le cell k before supplied trace answer external
  have exits := Arm64CiliumCallerConfigByteSecondExit.execute e le cell k supplied answer
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using
    star_trans «prefix».sound (star_trans returned exits.sound)

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondProvider
