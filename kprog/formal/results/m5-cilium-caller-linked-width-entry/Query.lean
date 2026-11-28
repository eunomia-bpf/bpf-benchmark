import KProgFormal
#check KProgFormal.ClightRefinement.Arm64CiliumCallerStoreSuccessor.break_source
#print axioms KProgFormal.ClightRefinement.Arm64CiliumCallerStoreSuccessor.break_source
#check KProgFormal.ClightRefinement.Arm64CiliumCallerStoreSuccessor.leave
#print axioms KProgFormal.ClightRefinement.Arm64CiliumCallerStoreSuccessor.leave
#check KProgFormal.ClightRefinement.Arm64CiliumCallerStoreSuccessor.finish
#print axioms KProgFormal.ClightRefinement.Arm64CiliumCallerStoreSuccessor.finish
#check KProgFormal.ClightRefinement.Arm64CiliumCallerStoreSuccessor.outcomes
#print axioms KProgFormal.ClightRefinement.Arm64CiliumCallerStoreSuccessor.outcomes
#check KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedWidthEntry.callee_lookup
#print axioms KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedWidthEntry.callee_lookup
#check KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedWidthEntry.execute
#print axioms KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedWidthEntry.execute
#check KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedWidthEntry.width_value
#print axioms KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedWidthEntry.width_value
#check KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedWidthEntry.outcomes
#print axioms KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedWidthEntry.outcomes
#check KProgFormal.ClightRefinement.Arm64CiliumCallerWidthPrefix.call_ready_in
#print axioms KProgFormal.ClightRefinement.Arm64CiliumCallerWidthPrefix.call_ready_in
#check KProgFormal.ClightRefinement.Arm64CiliumCallerWidthPrefix.helper_in
#print axioms KProgFormal.ClightRefinement.Arm64CiliumCallerWidthPrefix.helper_in
#check KProgFormal.ClightRefinement.Arm64CiliumCallerWidthPrefix.execute_in
#print axioms KProgFormal.ClightRefinement.Arm64CiliumCallerWidthPrefix.execute_in
#check KProgFormal.ClightRefinement.Arm64CiliumCallerOperandGuard.condition_value_in
#print axioms KProgFormal.ClightRefinement.Arm64CiliumCallerOperandGuard.condition_value_in
#check KProgFormal.ClightRefinement.Arm64CiliumCallerOperandGuard.guard_execute_in
#print axioms KProgFormal.ClightRefinement.Arm64CiliumCallerOperandGuard.guard_execute_in
#check KProgFormal.ClightRefinement.Arm64CiliumCallerOperandGuard.execute_in
#print axioms KProgFormal.ClightRefinement.Arm64CiliumCallerOperandGuard.execute_in
#check KProgFormal.ClightRefinement.Arm64CiliumCallerSPAlignment.sp_value_in
#print axioms KProgFormal.ClightRefinement.Arm64CiliumCallerSPAlignment.sp_value_in
#check KProgFormal.ClightRefinement.Arm64CiliumCallerSPAlignment.alignment_execute_in
#print axioms KProgFormal.ClightRefinement.Arm64CiliumCallerSPAlignment.alignment_execute_in
#check KProgFormal.ClightRefinement.Arm64CiliumCallerSPAlignment.execute_in
#print axioms KProgFormal.ClightRefinement.Arm64CiliumCallerSPAlignment.execute_in

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerWidthPrefix
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure ge allocation)

example {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 6
      (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 le memory)
      (.Callstate (.Internal f_arm64_width_effective) [.Vint (8#32)] (callContinuation (m := m) le k) memory) := call_ready le k

example (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 6
      (.Callstate (.Internal f_arm64_width_effective) [.Vint (8#32)] k memory)
      (.Returnstate (.Vint (8#32)) (CC.callCont k) memory) := helper memory k

example {m memory : CC.Mem} (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 16
      (.State procedure Arm64CiliumCallerVectorPointerLoopSource.after k (allocation m).1 le memory)
      (.State procedure next (.Kloop1 body .Sbreak (.Kseq rest k)) (allocation m).1 (resultEnv le) memory) := execute le k

end KProgFormal.ClightRefinement.Arm64CiliumCallerWidthPrefix

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerOperandGuard
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure ge allocation)

example (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory condition = some (.Vint (1#32)) := condition_value e le memory

example (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 12 (.State procedure guard k e le memory)
      (.State procedure .Sskip k e (resultEnv le) memory) := guard_execute e le memory k

example (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 15 (.State procedure Arm64CiliumCallerWidthPrefix.next k e le memory)
      (.State procedure after
        (.Kloop1 s_trusted_arm64_arm64_sim_xdp_150 s_trusted_arm64_arm64_sim_xdp_151 k)
        e (resultEnv le) memory) := execute e le memory k

end KProgFormal.ClightRefinement.Arm64CiliumCallerOperandGuard

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerSPAlignment
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure ge allocation)
open Arm64CiliumCallerEntryScalars (Locals chunk value)

example {m memory : CC.Mem} (scalars : Locals m)
    (reads : ∀ i : Fin 2,CC.Mem.load (chunk i) memory (scalars.block i) 0 = some (value i))
    (le : CC.TempEnv) :
    CC.doEvalExpr ge (allocation m).1 le memory (.Evar ___a64_sp CC.tlong) = some (.Vlong (0#64)) := sp_value scalars reads le

example {m memory : CC.Mem} (scalars : Locals m)
    (reads : ∀ i : Fin 2,CC.Mem.load (chunk i) memory (scalars.block i) 0 = some (value i))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 11 (.State procedure alignment k (allocation m).1 le memory)
      (.State procedure .Sskip k (allocation m).1 (resultEnv le) memory) := alignment_execute scalars reads le k

example {m memory : CC.Mem} (scalars : Locals m)
    (reads : ∀ i : Fin 2,CC.Mem.load (chunk i) memory (scalars.block i) 0 = some (value i))
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 15
      (.State procedure Arm64CiliumCallerOperandGuard.after k (allocation m).1 le memory)
      (.State procedure tail (.Kloop1 body .Sbreak (.Kseq afterGroup k))
        (allocation m).1 (resultEnv le) memory) := execute scalars reads le k

end KProgFormal.ClightRefinement.Arm64CiliumCallerSPAlignment
