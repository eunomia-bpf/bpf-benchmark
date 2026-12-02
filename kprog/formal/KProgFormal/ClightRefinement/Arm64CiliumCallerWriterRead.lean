import KProgFormal.ClightRefinement.Arm64CiliumCallerWriterLocal

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerWriter
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure ge allocation)

/-- Four actual writer steps eagerly read SP and set the original temporary;
the memory,environment and original writer loop continuation stay exact. -/
theorem read_sp_in (world : CC.CGenv) {m current : CC.Mem} (block : CC.Block) (value : CC.Val)
    (binding : (allocation m).1.get ___a64_sp = some (block,CC.tlong))
    (read : CC.Mem.load .Mint64 current block 0 = some value)
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun world 4
      (.State procedure writer k (allocation m).1 le current)
      (.State procedure rest (continuation k) (allocation m).1
        (le.set ___a64_write_old_sp value) current) := by
  have evaluated : CC.EvalExpr world (allocation m).1 le current
      (.Evar ___a64_sp CC.tlong) value :=
    .Elvalue _ block 0 .Full value (.Evar_local ___a64_sp block CC.tlong binding)
      (.value .Mint64 value rfl read)
  have step : CC.Step2 world
      (.State procedure oldSP (.Kseq rest (continuation k)) (allocation m).1 le current) CC.E0
      (.State procedure .Sskip (.Kseq rest (continuation k)) (allocation m).1
        (le.set ___a64_write_old_sp value) current) :=
    CC.Step.set procedure ___a64_write_old_sp (.Evar ___a64_sp CC.tlong)
      (.Kseq rest (continuation k)) (allocation m).1 le current value evaluated
  rw [writer_source]
  exact .step trivial
    (CC.Step.loop procedure (.Ssequence oldSP rest) .Sbreak k (allocation m).1 le current)
    (.step trivial
      (CC.Step.seq procedure oldSP rest (continuation k) (allocation m).1 le current)
      (.step trivial step (.step trivial
        (CC.Step.skip_seq procedure rest (continuation k) (allocation m).1
          (le.set ___a64_write_old_sp value) current) (.refl _))))

/-- Preserve the caller-only API through the environment-parametric proof. -/
theorem read_sp {m current : CC.Mem} (block : CC.Block) (value : CC.Val)
    (binding : (allocation m).1.get ___a64_sp = some (block,CC.tlong))
    (read : CC.Mem.load .Mint64 current block 0 = some value)
    (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 4
      (.State procedure writer k (allocation m).1 le current)
      (.State procedure rest (continuation k) (allocation m).1
        (le.set ___a64_write_old_sp value) current) :=
  read_sp_in ge block value binding read le k

end KProgFormal.ClightRefinement.Arm64CiliumCallerWriter
