import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpJccParts
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpLink

set_option Elab.async false
set_option linter.unusedSimpArgs false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpJccRun
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpJccParts
open Arm64CiliumCallerConfigLdpAddCalls (call_into seq_run)

private def closeLookup : Lean.Elab.Tactic.TacticM Unit := do
  let goal ← Lean.Elab.Tactic.getMainGoal
  let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
  unless target.isAppOfArity ``Eq 3 do throwError "expected original linked lookup equality"
  goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
  Lean.Elab.Tactic.replaceMainGoal []

private theorem condition_resolved :
    (CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._kprog_arm64_program_condition).bind
      (CC.Genv.findFunctPtr ge.genv_genv) = some (.Internal Arm64Program.f_kprog_arm64_program_condition) := by
  run_tac closeLookup

theorem condition_lookup : ∃ b,
    CC.Genv.findSymbol ge.genv_genv Arm64CiliumCallerUnit._kprog_arm64_program_condition = some b ∧
    CC.Genv.findFunctPtr ge.genv_genv b = some (.Internal Arm64Program.f_kprog_arm64_program_condition) :=
  Option.bind_eq_some_iff.mp condition_resolved

/-- The four flag blocks in the order N, Z, C, V of the condition function. -/
def blocks (bn bz bc bv : CC.Block) : Fin 4 → CC.Block
  | 0 => bn
  | 1 => bz
  | 2 => bc
  | 3 => bv

theorem args_eval (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (bn bz bc bv : CC.Block)
    (nBinding : e.get ___a64_n = some (bn,CC.tuchar)) (zBinding : e.get ___a64_z = some (bz,CC.tuchar))
    (cBinding : e.get ___a64_c = some (bc,CC.tuchar)) (vBinding : e.get ___a64_v = some (bv,CC.tuchar)) :
    CC.doEvalExprlist ge e le m args [CC.tulong,CC.tptr CC.tuchar,CC.tptr CC.tuchar,CC.tptr CC.tuchar,CC.tptr CC.tuchar] =
      some (Arm64ConditionAll.arguments 8 (blocks bn bz bc bv)) := by
  simp only [args,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,nBinding,zBinding,cBinding,vBinding]
  rfl

noncomputable def forwardRest : CC.Stmt :=
  .Ssequence taken (.Slabel ___a64_sim_jcc_fallthrough_70_forward .Sskip)
noncomputable def forwardBody : CC.Stmt := .Ssequence (.Ssequence call decision) forwardRest
noncomputable def forwardLoop : CC.Stmt := .Sloop forwardBody .Sbreak

/-- The constant forward-branch test (target 0x44 not below 0x2c) selects the register-condition path. -/
theorem selector_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) :
    InternalRun ge 2 (.State procedure selector k e le m)
      (.State procedure .Sskip k e (le.set _t'1378 (.Vint 0)) m) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))

theorem choice_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (selected : le.get _t'1378 = some (.Vint 0)) :
    InternalRun ge 1 (.State procedure choice k e le m)
      (.State procedure forwardLoop k e le m) := by
  rw [choice_source]
  exact .step trivial (CC.doStep_sound _ _ _ _ (by simp only [CC.doStep,cond_source,CC.doEvalExpr,selected,CC.typeof]; rfl)) (.refl _)

/-- The original `program_condition(8, &n, &z, &c, &v)` call returns the truth value of the HI condition
on the flag bytes read from the four local flag cells. -/
theorem call_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (bn bz bc bv : CC.Block)
    (s : Reference.AArch64.State) (n z c v : BitVec 1)
    (free : e.get _kprog_arm64_program_condition = none)
    (nBinding : e.get ___a64_n = some (bn,CC.tuchar)) (zBinding : e.get ___a64_z = some (bz,CC.tuchar))
    (cBinding : e.get ___a64_c = some (bc,CC.tuchar)) (vBinding : e.get ___a64_v = some (bv,CC.tuchar))
    (readN : CC.Mem.load .Mint8unsigned m bn 0 = some (.Vint (n.setWidth 32)))
    (readZ : CC.Mem.load .Mint8unsigned m bz 0 = some (.Vint (z.setWidth 32)))
    (readC : CC.Mem.load .Mint8unsigned m bc 0 = some (.Vint (c.setWidth 32)))
    (readV : CC.Mem.load .Mint8unsigned m bv 0 = some (.Vint (v.setWidth 32)))
    (nativeN : read_flag .N s.machine = n) (nativeZ : read_flag .Z s.machine = z)
    (nativeC : read_flag .C s.machine = c) (nativeV : read_flag .V s.machine = v) :
    ∃ count, InternalRun ge count (.State procedure call k e le m)
      (.State procedure .Sskip k e
        (le.set _t'1377 (.Vint (if ConditionHolds (8#4) s.machine then 1#32 else 0#32))) m) := by
  obtain ⟨count,body⟩ := Arm64ConditionAll.internal ge m (.Kcall (some _t'1377) procedure e le k) 8
    (blocks bn bz bc bv) s n z c v readN readZ readC readV nativeN nativeZ nativeC nativeV
  rw [call_source]
  exact ⟨_,call_into e le m k args _ count _ free condition_lookup rfl (args_eval e le m bn bz bc bv nBinding zBinding cBinding vBinding)
    (by exact body)⟩

open Arm64CiliumCallerConfigLdpAddOperands (loopExit)

/-- The whole label 2c `b.hi 44`: the register-condition path evaluates the HI condition on the four flag cells;
when it holds the original `goto arm64_l_44` is reached, otherwise the forward fall-through label is reached for caller label resolution. -/
theorem jcc_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (bn bz bc bv : CC.Block)
    (s : Reference.AArch64.State) (n z c v : BitVec 1)
    (free : e.get _kprog_arm64_program_condition = none)
    (nBinding : e.get ___a64_n = some (bn,CC.tuchar)) (zBinding : e.get ___a64_z = some (bz,CC.tuchar))
    (cBinding : e.get ___a64_c = some (bc,CC.tuchar)) (vBinding : e.get ___a64_v = some (bv,CC.tuchar))
    (readN : CC.Mem.load .Mint8unsigned m bn 0 = some (.Vint (n.setWidth 32)))
    (readZ : CC.Mem.load .Mint8unsigned m bz 0 = some (.Vint (z.setWidth 32)))
    (readC : CC.Mem.load .Mint8unsigned m bc 0 = some (.Vint (c.setWidth 32)))
    (readV : CC.Mem.load .Mint8unsigned m bv 0 = some (.Vint (v.setWidth 32)))
    (nativeN : read_flag .N s.machine = n) (nativeZ : read_flag .Z s.machine = z)
    (nativeC : read_flag .C s.machine = c) (nativeV : read_flag .V s.machine = v) :
    (ConditionHolds (8#4) s.machine = true → ∃ count le', InternalRun ge count
      (.State procedure Arm64CiliumCallerConfigLdpLabel2c.landed k e le m)
      (.State procedure (.Sgoto _arm64_l_44)
        (.Kseq (.Slabel ___a64_sim_jcc_fallthrough_70_forward .Sskip)
          (.Kloop1 forwardBody .Sbreak (.Kloop1 body .Sbreak k))) e le' m)) ∧
    (ConditionHolds (8#4) s.machine = false → ∃ count le', InternalRun ge count
      (.State procedure Arm64CiliumCallerConfigLdpLabel2c.landed k e le m)
      (.State procedure (.Sgoto ___a64_sim_jcc_fallthrough_70_forward)
        (.Kseq forwardRest (.Kloop1 forwardBody .Sbreak (.Kloop1 body .Sbreak k))) e le' m)) := by
  let K1 : CC.Cont := .Kloop1 body .Sbreak k
  let K2 : CC.Cont := .Kloop1 forwardBody .Sbreak K1
  let K3 : CC.Cont := .Kseq forwardRest K2
  let le1 := le.set _t'1378 (.Vint 0)
  have enter : InternalRun ge 1 (.State procedure Arm64CiliumCallerConfigLdpLabel2c.landed k e le m)
      (.State procedure body K1 e le m) := by
    rw [source.1]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have selectRun : InternalRun ge (1 + 2 + 1) (.State procedure body K1 e le m) (.State procedure choice K1 e le1 m) := by
    rw [source.2]
    exact seq_run (selector_run e le m (.Kseq choice K1))
  have chosen := choice_run e le1 m K1 (CC.PTree.gss _ _ _)
  have forward : InternalRun ge 2 (.State procedure forwardLoop K1 e le1 m)
      (.State procedure (.Ssequence call decision) K3 e le1 m) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))
  obtain ⟨cnt,callRun⟩ := call_run e le1 m (.Kseq decision K3) bn bz bc bv s n z c v free nBinding zBinding cBinding vBinding
    readN readZ readC readV nativeN nativeZ nativeC nativeV
  have decide := seq_run callRun
  have prefixRun := enter.trans (selectRun.trans (chosen.trans (forward.trans decide)))
  constructor
  · intro holds
    have reached : InternalRun ge 3 (.State procedure decision K3 e
        (le1.set _t'1377 (.Vint (if ConditionHolds (8#4) s.machine then 1#32 else 0#32))) m)
        (.State procedure (.Sgoto _arm64_l_44)
          (.Kseq (.Slabel ___a64_sim_jcc_fallthrough_70_forward .Sskip) K2) e
          (le1.set _t'1377 (.Vint (if ConditionHolds (8#4) s.machine then 1#32 else 0#32))) m) := by
      rw [decision_source]
      simp only [holds,ite_true]
      apply InternalRun.step
      · trivial
      · apply CC.doStep_sound
        simp only [CC.doStep,CC.doEvalExpr,CC.PTree.gss,CC.typeof]
        rfl
      apply InternalRun.step
      · trivial
      · exact CC.doStep_sound _ _ _ _ rfl
      change InternalRun ge 1 (.State procedure forwardRest K2 e _ m) _
      unfold forwardRest
      rw [taken_source]
      exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
    exact ⟨_,_,prefixRun.trans reached⟩
  · intro fails
    have reached : InternalRun ge 1 (.State procedure decision K3 e
        (le1.set _t'1377 (.Vint (if ConditionHolds (8#4) s.machine then 1#32 else 0#32))) m)
        (.State procedure (.Sgoto ___a64_sim_jcc_fallthrough_70_forward) K3 e
          (le1.set _t'1377 (.Vint (if ConditionHolds (8#4) s.machine then 1#32 else 0#32))) m) := by
      rw [decision_source]
      simp only [fails]
      exact .step trivial (CC.doStep_sound _ _ _ _ (by simp only [CC.doStep,CC.doEvalExpr,CC.PTree.gss,CC.typeof]; rfl)) (.refl _)
    exact ⟨_,_,prefixRun.trans reached⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpJccRun
