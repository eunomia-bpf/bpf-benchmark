import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFull

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFaultCall
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private noncomputable def writerType : CC.Ty := .Tfunction
  [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tulong,CC.tuchar] CC.tvoid CC.cc_default
private noncomputable def entryExpr : CC.Expr := .Eaddrof
  (.Evar ___a64_entry (.Tstruct _kprog_arm64_entry CC.noattr)) (CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr))

/-- The actual second fault branch writes a full zero to register10 at width8.
It does not call the width1 byte path or assert that a native fault occurred. -/
theorem source : Arm64CiliumCallerConfigByteSecondExit.writeFault =
    .Scall none (.Evar _kprog_arm64_program_write writerType)
      [entryExpr,.Econst_int (10#32) CC.tuint,.Econst_long (0#64) CC.tulong,.Econst_int (8#32) CC.tuint] := rfl

noncomputable def continuation (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont) : CC.Cont :=
  .Kcall none procedure e le (Arm64CiliumCallerConfigByteSecondExit.faultContinuation k)

private theorem absent : _kprog_arm64_program_write ∉ CC.varNames procedure.fn_vars :=
  Arm64CiliumCallerConfigByteWriterReady.absent
private theorem unshadowed {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) : e.get _kprog_arm64_program_write = none := by
  cases entered with
  | intro _ _ _ allocated _ =>
    simpa only [CC.emptyEnv,CC.PTree.gempty] using CC.allocVariables_env_other allocated absent

/-- Execute the actual fault-path call in the CURRENT three-unit environment,
using the already accepted callee lookup and real local entry binding. Caller
heap and temporaries stay at the actual reached values; no helper Run or
callee-return/frame/purity oracle is supplied. -/
theorem execute {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap) (entry : CC.Block)
    (binding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 1
      (.State procedure Arm64CiliumCallerConfigByteSecondExit.writeFault
        (Arm64CiliumCallerConfigByteSecondExit.faultContinuation k) e le memory)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write)
        [.Vptr entry 0,.Vlong (10#64),.Vlong (0#64),.Vint (8#32)] (continuation e le k) memory) := by
  obtain ⟨b,symbol,found⟩ := Arm64CiliumCallerConfigByteWriterReady.callee_lookup
  have fn : CC.doEvalExpr ge e le memory (.Evar _kprog_arm64_program_write writerType) = some (.Vptr b 0) := by
    simp only [CC.doEvalExpr,CC.lvalOfVar,unshadowed entered,symbol]
    rfl
  have arguments : CC.doEvalExprlist ge e le memory
      [entryExpr,.Econst_int (10#32) CC.tuint,.Econst_long (0#64) CC.tulong,.Econst_int (8#32) CC.tuint]
      [CC.tptr (.Tstruct _kprog_arm64_entry CC.noattr),CC.tulong,CC.tulong,CC.tuchar] =
      some [.Vptr entry 0,.Vlong (10#64),.Vlong (0#64),.Vint (8#32)] := by
    simp only [entryExpr,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,binding]
    rfl
  apply InternalRun.step
  · trivial
  · rw [source]
    apply CC.Step.call
    · rfl
    · exact CC.doEvalExpr_sound _ _ _ _ _ _ fn
    · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ arguments
    · simpa [CC.Genv.findFunct,CC.Integers.Ptrofs.eq,CC.Integers.Ptrofs.zero,CC.Integers.MI.eq,CC.Integers.MI.zero] using found
    · rfl
  · exact .refl _

/-- The original no-result return restores the SAME actual caller environment.
Executing the helper and remaining fault-loop exits is a separate obligation. -/
theorem leave (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 1 (.Returnstate .Vundef (continuation e le k) memory)
      (.State procedure .Sskip (Arm64CiliumCallerConfigByteSecondExit.faultContinuation k) e le memory) := by
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteSecondFaultCall
