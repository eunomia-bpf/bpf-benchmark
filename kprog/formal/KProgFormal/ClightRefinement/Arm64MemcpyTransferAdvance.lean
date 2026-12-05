import KProgFormal.ClightRefinement.InternalExecution
import KProgFormal.Clight.Arm64Program

set_option Elab.async false
set_option maxHeartbeats 4000000
set_option linter.unusedSimpArgs false
noncomputable section
namespace KProgFormal.ClightRefinement.Arm64MemcpyTransferAdvance

def position (i : Fin 16) : BitVec 64 := (80#64) + BitVec.ofNat 64 i.val
def advanceBody : CC.Stmt := Arm64Program.s_kprog_arm64_program_memcpy_119
private def loopContinuation (body : CC.Stmt) (k : CC.Cont) : CC.Cont := .Kloop1 body .Sskip k
def continuation (body : CC.Stmt) (k : CC.Cont) : CC.Cont := .Kseq advanceBody (loopContinuation body k)

/-- The exported transfer body moves to the next aligned position. -/
def stepSize (i : Fin 16) : BitVec 64 := (8#64) - (position i &&& (7#64))
def advanceTemps (le : CC.TempEnv) (i : Fin 16) : CC.TempEnv :=
  le.set Arm64Program.___a64_mt_step (.Vlong (stepSize i))
def nextTemps (le : CC.TempEnv) (i : Fin 16) : CC.TempEnv :=
  (advanceTemps le i).set Arm64Program.___a64_mt_i (.Vlong (BitVec.ofNat 64 i.val + stepSize i))

private def amount : CC.Expr := .Ebinop .Osub (.Econst_int (CC.Integers.Int.repr 8) CC.tuint)
  (.Ebinop .Oand (.Etempvar Arm64Program.___a64_mt_at CC.tulong)
    (.Econst_int (CC.Integers.Int.repr 7) CC.tuint) CC.tulong) CC.tulong
private def test : CC.Expr := .Ebinop .Ole
  (.Ebinop .Osub (.Etempvar Arm64Program.___a64_mt_len CC.tulong)
    (.Etempvar Arm64Program.___a64_mt_i CC.tulong) CC.tulong)
  (.Etempvar Arm64Program.___a64_mt_step CC.tulong) CC.tint
private def update : CC.Expr := .Ebinop .Oadd (.Etempvar Arm64Program.___a64_mt_i CC.tulong)
  (.Etempvar Arm64Program.___a64_mt_step CC.tulong) CC.tulong
private def setAmount : CC.Stmt := .Sset Arm64Program.___a64_mt_step amount
private def setIndex : CC.Stmt := .Sset Arm64Program.___a64_mt_i update
private def guard : CC.Stmt := .Sifthenelse test .Sbreak .Sskip
private def tail : CC.Stmt := .Ssequence guard setIndex
private theorem source : advanceBody = .Ssequence setAmount tail := rfl

private theorem amount_eval (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (i : Fin 16)
    (hat : le.get Arm64Program.___a64_mt_at = some (.Vlong (position i))) :
    CC.doEvalExpr world e le m amount = some (.Vlong (stepSize i)) := by
  simp only [amount,CC.doEvalExpr,hat,stepSize,CC.Cop.semBinaryOperation,
    CC.Cop.semSub,CC.Cop.classifySub,CC.Cop.semAnd,CC.Cop.semBinarith,
    CC.Cop.classifyBinarith,CC.Cop.binarithType,CC.Cop.semCast,CC.Cop.classifyCast,
    CC.Cop.castIntLong,CC.typeof,CC.typeconv,CC.removeAttributes,CC.tattr,
    CC.tuint,CC.tulong,CC.Archi.ptr64,CC.Integers.Int.repr,CC.Integers.Int64.repr,
    CC.Integers.MI.repr,CC.Integers.Int.unsigned,CC.Integers.MI.unsigned,
    CC.Integers.Int64.sub,CC.Integers.Int64.and,CC.Integers.MI.sub,CC.Integers.MI.and]
  rfl

private theorem test_eval (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (i : Fin 16)
    (hi : le.get Arm64Program.___a64_mt_i = some (.Vlong (BitVec.ofNat 64 i.val)))
    (hlen : le.get Arm64Program.___a64_mt_len = some (.Vlong 16)) :
    CC.doEvalExpr world e (advanceTemps le i) m test =
      some (CC.Val.ofBool (((16#64) - BitVec.ofNat 64 i.val).ule (stepSize i))) := by
  simp +decide only [test,CC.doEvalExpr,advanceTemps,CC.PTree.gss,CC.PTree.gso,hi,hlen,
    CC.Cop.semBinaryOperation,CC.Cop.semSub,CC.Cop.classifySub,CC.Cop.semCmp,
    CC.Cop.classifyCmp,CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,
    CC.Cop.semCast,CC.Cop.classifyCast,CC.typeof,CC.typeconv,CC.removeAttributes,CC.tattr,
    CC.tulong,CC.Archi.ptr64,ite_true,ite_false,CC.Integers.Int64.sub,CC.Integers.MI.sub,
    CC.Integers.Int64.cmpu,CC.Integers.MI.cmpu,CC.Integers.MI.ltu,BitVec.ule_eq_not_ult]
  rfl

private theorem update_eval (world : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (i : Fin 16)
    (hi : le.get Arm64Program.___a64_mt_i = some (.Vlong (BitVec.ofNat 64 i.val))) :
    CC.doEvalExpr world e (advanceTemps le i) m update =
      some (.Vlong (BitVec.ofNat 64 i.val + stepSize i)) := by
  simp +decide only [update,CC.doEvalExpr,advanceTemps,CC.PTree.gss,CC.PTree.gso,hi,
    CC.Cop.semBinaryOperation,CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semBinarith,
    CC.Cop.classifyBinarith,CC.Cop.binarithType,CC.Cop.semCast,CC.Cop.classifyCast,
    CC.typeof,CC.typeconv,CC.removeAttributes,CC.tattr,CC.tulong,
    CC.Integers.Int64.add,CC.Integers.MI.add]
  rfl

theorem advance (world : CC.CGenv) (handler : CC.Function) (body : CC.Stmt) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (i : Fin 16)
    (hi : le.get Arm64Program.___a64_mt_i = some (.Vlong (BitVec.ofNat 64 i.val)))
    (hat : le.get Arm64Program.___a64_mt_at = some (.Vlong (position i)))
    (hlen : le.get Arm64Program.___a64_mt_len = some (.Vlong 16))
    (progress : ((16#64) - BitVec.ofNat 64 i.val).ule (stepSize i) = false) :
    InternalRun world 10 (.State handler .Sskip (continuation body k) e le m)
      (.State handler (.Sloop body .Sskip) k e (nextTemps le i) m) := by
  have eval := test_eval world e le m i hi hlen
  rw [progress] at eval
  unfold continuation
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step (mid := .State handler .Sskip (.Kseq tail (loopContinuation body k)) e (advanceTemps le i) m)
    trivial (CC.doStep_sound _ _ _ _ ?_) ?_
  · simp only [setAmount,CC.doStep,amount_eval world e le m i hat]
    rfl
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  unfold tail
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step (mid := .State handler .Sskip (.Kseq setIndex (loopContinuation body k)) e (advanceTemps le i) m)
    trivial (CC.doStep_sound _ _ _ _ ?_) ?_
  · simp only [guard,CC.doStep,eval]
    rfl
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step (mid := .State handler .Sskip (loopContinuation body k) e (nextTemps le i) m)
    trivial (CC.doStep_sound _ _ _ _ ?_) ?_
  · simp only [setIndex,CC.doStep,update_eval world e le m i hi]
    rfl
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))

theorem advance_exit (world : CC.CGenv) (handler : CC.Function) (body : CC.Stmt) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (i : Fin 16)
    (hi : le.get Arm64Program.___a64_mt_i = some (.Vlong (BitVec.ofNat 64 i.val)))
    (hat : le.get Arm64Program.___a64_mt_at = some (.Vlong (position i)))
    (hlen : le.get Arm64Program.___a64_mt_len = some (.Vlong 16))
    (progress : ((16#64) - BitVec.ofNat 64 i.val).ule (stepSize i) = true) :
    InternalRun world 8 (.State handler .Sskip (continuation body k) e le m)
      (.State handler .Sskip k e (advanceTemps le i) m) := by
  have eval := test_eval world e le m i hi hlen
  rw [progress] at eval
  unfold continuation
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [source]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step (mid := .State handler .Sskip (.Kseq tail (loopContinuation body k)) e (advanceTemps le i) m)
    trivial (CC.doStep_sound _ _ _ _ ?_) ?_
  · simp only [setAmount,CC.doStep,amount_eval world e le m i hat]
    rfl
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  unfold tail
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step (mid := .State handler .Sbreak (.Kseq setIndex (loopContinuation body k)) e (advanceTemps le i) m)
    trivial (CC.doStep_sound _ _ _ _ ?_) ?_
  · simp only [guard,CC.doStep,eval]
    rfl
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))

end KProgFormal.ClightRefinement.Arm64MemcpyTransferAdvance
