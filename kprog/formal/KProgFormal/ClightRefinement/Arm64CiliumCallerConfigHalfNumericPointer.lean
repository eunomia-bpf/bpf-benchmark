import CCLib.Cop
import CCLib.Events

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfNumericPointer

/-- The packet reader's pointer cast retains a numeric provider value. -/
theorem numeric_pointer_cast (memory : CC.Mem) (x : BitVec 64) :
    CC.Cop.semCast (.Vlong x) (CC.tptr CC.tvoid) (CC.tptr (CC.tvolatile CC.tuchar)) memory =
      some (.Vlong x) := rfl

/-- Adding the label30 offset 12 to a numeric pointer keeps a numeric value. -/
theorem numeric_packet_address (cenv : CC.CompositeEnv) (memory : CC.Mem) (x : BitVec 64) :
    CC.Cop.semBinaryOperation cenv .Oadd (.Vlong x) (CC.tptr CC.tuchar)
      (.Vlong 12) CC.tlong memory = some (.Vlong (x + 12)) := by
  simp [CC.Cop.semBinaryOperation,CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semAddPtrLong,
    CC.tptr,CC.tuchar,CC.tlong,CC.typeconv,CC.removeAttributes,CC.tattr,
    CC.Archi.ptr64,CC.sizeof,CC.Integers.Int64.add,CC.Integers.Int64.mul,
    CC.Integers.Int64.repr,CC.Integers.MI.add,CC.Integers.MI.mul,CC.Integers.MI.repr]

/-- The imported memcpy relation requires a block pointer as its source.
A numeric packet address has no two-byte memcpy execution. -/
theorem numeric_memcpy_impossible (ge : CC.Senv) (dst : CC.Block) (address : BitVec 64)
    (before after : CC.Mem) (trace : CC.Trace) (result : CC.Val) :
    ¬ CC.externalCall (.EF_memcpy 2 1) ge [.Vptr dst 0,.Vlong address] before trace result after := by
  intro call
  cases call

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfNumericPointer
