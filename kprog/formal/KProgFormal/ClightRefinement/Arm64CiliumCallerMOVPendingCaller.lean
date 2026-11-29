import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVPendingCopy

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVPendingCaller
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerMOVWrite (Resources Effect)
open Arm64CiliumCallerMOVContext (TableBinding)
open Arm64CiliumCallerMOVGPRFrame (Cells)
open Arm64CiliumCallerMOVRegisters (Extra)
open Arm64CiliumCallerMOVADRPPending (Pending)
open Arm64CiliumCallerNativeContextMOV (after)

noncomputable def rest : CC.Stmt := by
  run_tac do
    let original ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVADRPSource.rest)) none
    let actual ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
    unless actual.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "original MOV successor changed"
    Lean.Elab.Tactic.closeMainGoal `original_mov_successor actual.getAppArgs[1]!

/-- The actual ADRP successor contains the already proved original MOV. -/
theorem source : Arm64CiliumCallerMOVADRPSource.rest =
    .Ssequence (.Slabel _arm64_l_c Arm64CiliumCallerMOVPrefix.loop) rest := rfl

theorem start_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 2 (.State procedure Arm64CiliumCallerMOVADRPSource.rest k e le memory)
      (.State procedure Arm64CiliumCallerMOVPrefix.loop (.Kseq rest k) e le memory) := by
  rw [source]
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
    (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))

theorem leave (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    InternalRun ge 1 (.State procedure .Sskip (.Kseq rest k) e le memory)
      (.State procedure rest k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

/-- Reuse the original166-step MOV, adding only the three real caller steps.
The SAME stores derive the pending relation and the actual fetched native MOV. -/
theorem execute {args : List CC.Val} {initial heap memory : CC.Mem} {e : CC.Env} {entryTemps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e entryTemps heap) (access : memory.access = heap.access)
    {entry sp table word tags tagCell ctx r0Cell r0Tag vectors : CC.Block}
    {oldSP : CC.Val} {ofs : CC.Integers.Ptrofs} {flagCells : Fin 4 → CC.Block}
    (resources : Resources e memory entry sp table word tags tagCell oldSP)
    (tableBinding : TableBinding e table) (extra : Extra e memory entry sp vectors flagCells)
    (blocks : Bool → Fin 31 → CC.Block) (cells : Cells e memory table tags blocks)
    (reads : Arm64CiliumCallerMOVReaders.Reads memory entry table r0Cell tags r0Tag ctx ofs)
    {labels addresses origins} (s : Reference.AArch64.State) (configAddress gotPage : BitVec 64)
    (h : Pending labels addresses origins memory (.Vptr entry 0) s configAddress gotPage)
    (origin : BitVec 64) (pc : Reference.AArch64.pc s = origin+12#64)
    (code : Arm64CiliumCallerNativeCode.UnaffectedCode origin s.machine)
    (noError : read_err s.machine = .None) (le : CC.TempEnv) (k : CC.Cont) :
    ∃ final, Effect initial memory final e word tagCell ctx ofs ∧
      InternalRun ge 169
        (.State procedure Arm64CiliumCallerMOVADRPSource.rest k e le memory)
        (.State procedure rest k e (Arm64CiliumCallerMOVReaders.temps le ctx ofs) final) ∧
      Reference.AArch64.step s = ⟨after s,[],none⟩ ∧
      Pending labels addresses origins final (.Vptr entry 0) (after s) configAddress gotPage := by
  have input := Arm64CiliumCallerMOVPendingCopy.incoming h table r0Cell tags r0Tag ctx ofs reads
  obtain ⟨final,effect,run⟩ := Arm64CiliumCallerMOVWrite.execute entered access
    entry sp table word tags tagCell ctx r0Cell r0Tag oldSP ofs resources reads addresses
    (Reference.AArch64.gpr s 0) input le (.Kseq rest k)
  exact ⟨final,effect,(start_run e le memory k).trans
      (run.trans (leave e (Arm64CiliumCallerMOVReaders.temps le ctx ofs) final k)),
    Arm64CiliumCallerNativeContextMOV.at_site origin s pc code noError,
    Arm64CiliumCallerMOVPendingCopy.copy resources tableBinding extra effect blocks cells reads s configAddress gotPage h⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVPendingCaller
