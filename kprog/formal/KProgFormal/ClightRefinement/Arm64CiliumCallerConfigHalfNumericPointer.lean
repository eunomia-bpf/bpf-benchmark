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


/-- The following label34 ADD uses unsigned-long arithmetic. A pointer-valued
left operand has no result in that imported arithmetic relation. -/
theorem pointer_add34_has_no_sum (cenv : CC.CompositeEnv) (b : CC.Block)
    (ofs : CC.Integers.Ptrofs) (memory : CC.Mem) :
    CC.Cop.semBinaryOperation cenv .Oadd (.Vptr b ofs) CC.tulong (.Vlong 34) CC.tulong memory = none := by
  simp [CC.Cop.semBinaryOperation,CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semBinarith,
    CC.Cop.classifyBinarith,CC.Cop.binarithType,CC.Cop.semCast,CC.Cop.classifyCast,
    CC.tulong,CC.typeconv,CC.removeAttributes,CC.tattr,CC.Archi.ptr64]

/-- Numeric X9 values execute the following unsigned-long ADD by 34. -/
theorem numeric_add34 (cenv : CC.CompositeEnv) (x : BitVec 64) (memory : CC.Mem) :
    CC.Cop.semBinaryOperation cenv .Oadd (.Vlong x) CC.tulong (.Vlong 34) CC.tulong memory =
      some (.Vlong (x + 34)) := by
  simp [CC.Cop.semBinaryOperation,CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semBinarith,
    CC.Cop.classifyBinarith,CC.Cop.binarithType,CC.Cop.semCast,CC.Cop.classifyCast,
    CC.tulong,CC.typeconv,CC.removeAttributes,CC.tattr]
  rfl


/-- On the imported 64-bit target, the C pointer-to-unsigned-long cast
preserves block identity and the complete offset. It supplies no numeric address. -/
theorem pointer_to_unsigned_long (memory : CC.Mem) (block : CC.Block)
    (offset : CC.Integers.Ptrofs) :
    CC.Cop.semCast (.Vptr block offset) (CC.tptr CC.tvoid) CC.tulong memory =
      some (.Vptr block offset) := rfl

/-- A subsequent unsigned-long cast preserves the same abstract pointer. -/
theorem unsigned_long_pointer_cast (memory : CC.Mem) (block : CC.Block)
    (offset : CC.Integers.Ptrofs) :
    CC.Cop.semCast (.Vptr block offset) CC.tulong CC.tulong memory =
      some (.Vptr block offset) := rfl

/-- The C integer-cast path therefore reaches the same missing arithmetic
case: the imported Clight Ebinop rule cannot supply a value for the ADD. -/
theorem cast_pointer_add34_has_no_sum (cenv : CC.CompositeEnv) (memory : CC.Mem)
    (block : CC.Block) (offset : CC.Integers.Ptrofs) :
    (CC.Cop.semCast (.Vptr block offset) (CC.tptr CC.tvoid) CC.tulong memory).bind
      (fun lhs => CC.Cop.semBinaryOperation cenv .Oadd lhs CC.tulong
        (.Vlong 34) CC.tulong memory) = none := by
  rw [pointer_to_unsigned_long]
  exact pointer_add34_has_no_sum cenv block offset memory

/-- An integer cast cannot discharge an invocation's numeric-address premise. -/
theorem pointer_cast_is_not_numeric (memory : CC.Mem) (block : CC.Block)
    (offset : CC.Integers.Ptrofs) (address : BitVec 64) :
    CC.Cop.semCast (.Vptr block offset) (CC.tptr CC.tvoid) CC.tulong memory ≠
      some (.Vlong address) := by
  rw [pointer_to_unsigned_long]
  intro impossible
  cases impossible

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfNumericPointer
