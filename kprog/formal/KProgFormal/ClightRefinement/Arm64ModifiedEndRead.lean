import KProgFormal.ClightRefinement.Arm64ModifiedNoneCall

set_option Elab.async false
set_option linter.unusedSimpArgs false

noncomputable section

namespace KProgFormal.ClightRefinement.Arm64Modified.EndRead
open Arm64RegisterReads (GprLayout)

def finishEnd (le : CC.TempEnv) (value : BitVec 64) : CC.TempEnv :=
  (((le.set Arm64Program.___a64_mat_value (.Vlong value)).set
    Arm64Program.___a64_mat_tag (.Vint 3)).set Arm64Program.___a64_mat_pair (.Vint 7)).set
    Arm64Program.___a64_modified_input (.Vlong value)

set_option hygiene false in
theorem materialize_end (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv)
    (m : CC.Mem) (k : CC.Cont) (value : BitVec 64)
    (valueRead : le.get Arm64Program.___a64_read_value = some (.Vlong value))
    (tagRead : le.get Arm64Program.___a64_read_tag = some (.Vint 3))
    (reg : BitVec 64) (regRead : le.get Arm64Program._reg = some (.Vlong reg))
    (regNot : reg ≠ BitVec.allOnes 64) :
    InternalRun world 19 (.State Read.handler Read.materialize (Read.readCont k) e le m)
      (.State Read.handler .Sskip k e (finishEnd le value) m) := by
  have reg_cmp : CC.Integers.Int64.cmpu .Ceq reg
      (CC.Integers.Int64.repr (CC.Integers.Int.signed (-BitVec.ofInt 32 1))) = false := by
    change decide (reg = BitVec.allOnes 64) = false
    simp only [regNot, decide_false]
  run_tac do
    for _ in [:19] do
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
      Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
      Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
      Lean.Elab.Tactic.evalTactic (← `(tactic| simp +decide only [CC.doStep, Read.materialize,
        Read.readCont, Read.readBody, finishEnd, Arm64Program.s_kprog_arm64_program_modified_5,
        CC.PTree.gss, CC.PTree.gso, valueRead, tagRead, regRead, regNot, reg_cmp, CC.doEvalExpr, CC.typeof,
        CC.typeconv, CC.removeAttributes, CC.tattr, CC.Cop.semBinaryOperation,
        CC.Cop.semCmp, CC.Cop.classifyCmp, CC.Cop.semBinarith, CC.Cop.classifyBinarith,
        CC.Cop.binarithType, CC.Cop.semUnaryOperation, CC.Cop.semNeg, CC.Cop.classifyNeg, CC.Val.neg, CC.Integers.Int.neg, CC.Integers.MI.neg, CC.Cop.semCast, CC.Cop.classifyCast, CC.Cop.castIntInt,
        CC.Cop.castIntLong, CC.Cop.boolVal, CC.Cop.classifyBool, CC.Val.ofBool,
        CC.Val.Vtrue, CC.Val.Vfalse, CC.Integers.Int.cmpu, CC.Integers.MI.cmpu,
        CC.Integers.Int.eq, CC.Integers.MI.eq, CC.Integers.Int.zero, CC.Integers.Int.one,
        CC.Integers.MI.zero, CC.Integers.MI.one, CC.Integers.Int.repr, CC.Integers.MI.repr,
        CC.Integers.Int.zero_ext, CC.Integers.MI.zero_ext, CC.tuchar, CC.tint,
        CC.tuint, CC.tulong, CC.Archi.ptr64, CC.E0, CC.Eapp,
        List.nil_append, List.append_nil, ite_true, ite_false, eq_self,
        Bool.false_eq_true, Bool.true_eq_false] <;> try rfl))
    Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))

/-- The real inlined read of a register with tag 3 (the packet end pointer) through the original materialization, which leaves a tag other than 4 and 10 unchanged. -/
theorem end_bound (world : CC.CGenv) (layout : GprLayout world) (i : Fin 31) (b cb vb tb kb : CC.Block)
    (ofs co vo to ko : CC.Integers.Ptrofs) (m : CC.Mem) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv)
    (value : BitVec 64)
    (entryRead : le.get Arm64Program._entry = some (.Vptr b ofs))
    (regRead : le.get Arm64Program._reg = some (.Vlong (BitVec.ofNat 64 i.val)))
    (cells : CC.Mem.loadv CC.Mptr m (.Vptr b ofs) = some (.Vptr cb co))
    (cellSlot : CC.Mem.loadv CC.Mptr m (.Vptr cb (CC.Integers.Ptrofs.add co
      (CC.Integers.Ptrofs.repr (8 * (i.val : CC.Z))))) = some (.Vptr vb vo))
    (tags : CC.Mem.loadv CC.Mptr m (.Vptr b (CC.Integers.Ptrofs.add ofs
      (CC.Integers.Ptrofs.repr 8))) = some (.Vptr tb to))
    (tagSlot : CC.Mem.loadv CC.Mptr m (.Vptr tb (CC.Integers.Ptrofs.add to
      (CC.Integers.Ptrofs.repr (8 * (i.val : CC.Z))))) = some (.Vptr kb ko))
    (cell : CC.Mem.loadv .Mint64 m (.Vptr vb vo) = some (.Vlong value))
    (kind : CC.Mem.loadv .Mint8unsigned m (.Vptr kb ko) = some (.Vint 3))
 :
    InternalRun world 72 (.State Read.handler Read.readLoop k e le m)
      (.State Read.handler .Sskip k e
        (finishEnd (Read.prefixTemps le (.Vptr b ofs) (.Vptr cb co) (.Vptr vb vo)
          (.Vptr tb to) (.Vptr kb ko) (.Vlong value) (BitVec.ofNat 64 i.val) 3) value) m) := by
  have prefixRun := Read.prefix_bound world layout i b cb vb tb kb ofs co vo to ko m k e le
    (.Vlong value) 3 entryRead regRead cells cellSlot tags tagSlot cell (by simpa using kind) rfl
  have observed :
      (Read.prefixTemps le (.Vptr b ofs) (.Vptr cb co) (.Vptr vb vo) (.Vptr tb to) (.Vptr kb ko)
        (.Vlong value) (BitVec.ofNat 64 i.val) 3).get Arm64Program.___a64_read_value = some (.Vlong value) ∧
      (Read.prefixTemps le (.Vptr b ofs) (.Vptr cb co) (.Vptr vb vo) (.Vptr tb to) (.Vptr kb ko)
        (.Vlong value) (BitVec.ofNat 64 i.val) 3).get Arm64Program.___a64_read_tag = some (.Vint 3) := by
    simp +decide [Read.prefixTemps, CC.PTree.gso]
  have finished := materialize_end world e _ m k value observed.1 observed.2
    (BitVec.ofNat 64 i.val) (by simp +decide [Read.prefixTemps, CC.PTree.gso, regRead])
    (by intro h; have eq := congrArg BitVec.toNat h; simp [BitVec.toNat_ofNat] at eq; omega)
  exact (internalRun_of_steps prefixRun.2 prefixRun.1).trans finished

end KProgFormal.ClightRefinement.Arm64Modified.EndRead
