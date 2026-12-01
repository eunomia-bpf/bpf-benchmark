import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddOperands

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddStuck
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLinkedMOVProgram (ge)

/-- The ALU result `__a64_alu_lhs + __a64_alu_rhs` of the label24 ADD is a sum of two
`unsigned long` values. When the left value read from register 9 is a pointer value
(the packet-data pointer returned by the context provider), the exported Clight
semantics gives no result: the program is stuck at the original result switch. -/
theorem pointer_lhs_has_no_sum (cenv : CC.CompositeEnv) (b : CC.Block) (o : CC.Integers.Ptrofs) (m : CC.Mem) :
    CC.Cop.semBinaryOperation cenv CC.Binop.Oadd (CC.Val.Vptr b o) CC.tulong (CC.Val.Vlong 14) CC.tulong m = none := by
  simp [CC.Cop.semBinaryOperation,CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semBinarith,CC.Cop.classifyBinarith,
    CC.Cop.binarithType,CC.Cop.semCast,CC.Cop.classifyCast,CC.tulong,CC.typeconv,CC.removeAttributes,CC.tattr]

/-- Control: a numeric left value has its sum. -/
theorem scalar_lhs_sum (cenv : CC.CompositeEnv) (x : BitVec 64) (m : CC.Mem) :
    CC.Cop.semBinaryOperation cenv CC.Binop.Oadd (CC.Val.Vlong x) CC.tulong (CC.Val.Vlong 14) CC.tulong m =
      some (CC.Val.Vlong (x + 14)) := by
  simp [CC.Cop.semBinaryOperation,CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semBinarith,CC.Cop.classifyBinarith,
    CC.Cop.binarithType,CC.Cop.semCast,CC.Cop.classifyCast,CC.tulong,CC.typeconv,CC.removeAttributes,CC.tattr]
  rfl

/-- The same for the original expression of the result switch. -/
theorem original_sum_stuck (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (b : CC.Block) (o : CC.Integers.Ptrofs)
    (lhs : le.get ___a64_alu_lhs = some (.Vptr b o)) (rhs : le.get ___a64_alu_rhs = some (.Vlong 14)) :
    CC.doEvalExpr ge e le m (.Ebinop .Oadd (.Etempvar ___a64_alu_lhs CC.tulong) (.Etempvar ___a64_alu_rhs CC.tulong) CC.tulong) = none := by
  simp only [CC.doEvalExpr,lhs,rhs]
  exact pointer_lhs_has_no_sum _ _ _ _

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpAddStuck
