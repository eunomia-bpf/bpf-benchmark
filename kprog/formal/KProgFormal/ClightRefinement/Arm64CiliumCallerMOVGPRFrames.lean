import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVGPR
import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVDefaults
import KProgFormal.ClightRefinement.Arm64CiliumCallerGPRFrames

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVGPRFrames
open Arm64CiliumCallerLink (procedure allocation)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerGPRSource (declaration stage continuation inputIndex)
open Arm64CiliumCallerGPRMemory (Stores)
open Arm64CiliumCallerGPRFrames (Initialized value)

/-- Observations refer to the ACTUAL supplied heap. The provider need not
preserve the pre-call heap; the current real stores extend this prefix. -/
theorem input_returns_initialized {m before supplied : CC.Mem} (i : Fin 30)
    (resource : Arm64CiliumCallerMOVGPR.Resources m (inputIndex i)) (inputs : Fin 30 → BitVec 64) (trace : CC.Trace)
    (provider : CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv
      [.Vint (6#32)] before trace (.Vlong (value inputs (inputIndex i))) supplied)
    (wordWritable : CC.Mem.validAccess supplied .Mint64 resource.wordBlock 0 .Writable = true)
    (tagWritable : CC.Mem.validAccess supplied .Mint8unsigned resource.tagBlock 0 .Writable = true)
    (old : Initialized m supplied inputs i.val) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Stores m supplied (inputIndex i) (value inputs (inputIndex i)),
      CC.Star (CC.Step2 ge) (.State procedure (stage (inputIndex i)) k (allocation m).1 le before) trace
        (.State procedure (declaration (inputIndex i)).rest k (allocation m).1
          ((declaration (inputIndex i)).temps le (value inputs (inputIndex i))) writes.after) ∧
      Initialized m writes.after inputs (i.val+1) := by
  obtain ⟨writes,run⟩ := Arm64CiliumCallerMOVGPR.input_returns i resource (value inputs (inputIndex i)) trace
    provider wordWritable tagWritable le k
  exact ⟨writes,run,Arm64CiliumCallerGPRFrames.stored_prefix (inputs := inputs) writes old⟩

/-- The same actual source literal-zero stores advance count30 to31.
This states no native LR value or provider preservation. -/
theorem literal_zero_initialized {m before : CC.Mem} (resource : Arm64CiliumCallerMOVGPR.Resources m 30)
    (inputs : Fin 30 → BitVec 64)
    (wordWritable : CC.Mem.validAccess before .Mint64 resource.wordBlock 0 .Writable = true)
    (tagWritable : CC.Mem.validAccess before .Mint8unsigned resource.tagBlock 0 .Writable = true)
    (old : Initialized m before inputs 30) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ writes : Stores m before 30 (0#64),
      InternalRun ge 10 (.State procedure (stage 30) k (allocation m).1 le before)
        (.State procedure Arm64CiliumCallerGPRSource.after k (allocation m).1
          (le.set (declaration 30).resultTemp (.Vlong (0#64))) writes.after) ∧
      Initialized m writes.after inputs 31 := by
  obtain ⟨writes,run⟩ := Arm64CiliumCallerMOVGPR.literal_zero resource wordWritable tagWritable le k
  exact ⟨writes,run,Arm64CiliumCallerGPRFrames.stored_prefix (inputs := inputs) writes old⟩

private theorem empty (m heap : CC.Mem) (inputs : Fin 30 → BitVec 64) : Initialized m heap inputs 0 := by
  constructor <;> intro i below <;> omega

/-- Reach the SAME defaults output, then quantify the actual first GPR
callback on that exact heap. Count0 is vacuous on any supplied heap; only
its real local permissions derive the first word/tag observations. -/
theorem first_from_defaults {m supplied : CC.Mem} {abi : Arm64CiliumCallerContext.ABI m}
    {ctx : CC.Block} {ctxOfs : CC.Integers.Ptrofs} {result : CC.Block} {ofs : CC.Integers.Ptrofs}
    {trace : CC.Trace} {k : CC.Cont} (locals : Arm64CiliumCallerDefaults.Locals m)
    (first : Arm64CiliumCallerMOVContextPrefix.First m abi ctx ctxOfs result ofs trace supplied k)
    {resultSecond : CC.Block} {ofsSecond : CC.Integers.Ptrofs} {traceSecond : CC.Trace} {suppliedSecond : CC.Mem}
    (outcome : Arm64CiliumCallerMOVContextPrefix.Final first resultSecond ofsSecond traceSecond suppliedSecond)
    (cbRights : ∀ i : Fin 5,CC.Mem.validAccess outcome.after .Mint32 abi.block (Arm64CiliumCallerCB.offset i) .Writable = true)
    (rights : ∀ i : Fin 9,CC.Mem.validAccess outcome.after (Arm64CiliumCallerDefaults.chunk i) (locals.block i) 0 .Writable = true)
    (inputs : Fin 30 → BitVec 64) (resource : Arm64CiliumCallerMOVGPR.Resources m (inputIndex 0)) :
    ∃ before,
      CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m) (CC.Eapp trace traceSecond)
        (.State procedure Arm64CiliumCallerDefaults.after k (allocation m).1
          (Arm64CiliumCallerMOVContextPrefix.secondTemps ctx ctxOfs result ofs resultSecond ofsSecond) before) ∧
      (∀ i,CC.Mem.load (Arm64CiliumCallerDefaults.chunk i) before (locals.block i) 0 =
        some (Arm64CiliumCallerDefaults.value i)) ∧
      (∀ i,CC.Mem.load .Mint32 before abi.block (Arm64CiliumCallerCB.offset i) = some (.Vint (0#32))) ∧
      CC.Mem.load .Mint64 before abi.block 0 = CC.Mem.load .Mint64 suppliedSecond abi.block 0 ∧
      CC.Mem.load .Mint64 before abi.block 8 = some (.Vptr resultSecond ofsSecond) ∧
      ∀ (traceGPR : CC.Trace) (suppliedGPR : CC.Mem),
      CC.externalCall Arm64OriginCache.inputEF ge.genv_genv.toSenv [.Vint (6#32)] before traceGPR
        (.Vlong (value inputs (inputIndex 0))) suppliedGPR →
      CC.Mem.validAccess suppliedGPR .Mint64 resource.wordBlock 0 .Writable = true →
      CC.Mem.validAccess suppliedGPR .Mint8unsigned resource.tagBlock 0 .Writable = true →
      ∃ writes : Stores m suppliedGPR (inputIndex 0) (value inputs (inputIndex 0)),
        CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m)
          (CC.Eapp (CC.Eapp trace traceSecond) traceGPR)
          (.State procedure (declaration (inputIndex 0)).rest k (allocation m).1
            ((declaration (inputIndex 0)).temps
              (Arm64CiliumCallerMOVContextPrefix.secondTemps ctx ctxOfs result ofs resultSecond ofsSecond)
              (value inputs (inputIndex 0))) writes.after) ∧
        Initialized m writes.after inputs 1 := by
  obtain ⟨before,run,defaults,cb,dataRead,endRead,frame,access,frontier⟩ :=
    Arm64CiliumCallerMOVDefaults.from_callbacks locals first outcome cbRights rights
  refine ⟨before,run,defaults,cb,dataRead,endRead,?_⟩
  intro traceGPR suppliedGPR provider wordWritable tagWritable
  obtain ⟨writes,suffix,initialized⟩ := input_returns_initialized 0 resource inputs traceGPR provider
    wordWritable tagWritable (empty m suppliedGPR inputs)
    (Arm64CiliumCallerMOVContextPrefix.secondTemps ctx ctxOfs result ofs resultSecond ofsSecond) k
  have indexZero : inputIndex (0 : Fin 30) = (0 : Fin 31) := by decide +kernel
  have firstStage : stage (inputIndex (0 : Fin 30)) = Arm64CiliumCallerDefaults.after :=
    (congrArg stage indexZero).trans Arm64CiliumCallerGPRSource.first_source
  rw [firstStage] at suffix
  exact ⟨writes,star_trans run suffix,initialized⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVGPRFrames
