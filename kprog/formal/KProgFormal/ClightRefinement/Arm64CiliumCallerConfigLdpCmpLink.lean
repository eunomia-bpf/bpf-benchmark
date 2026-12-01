import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpFlagRun

set_option Elab.async false
set_option linter.unusedSimpArgs false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpLink
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpAddCalls (seq_run)
open Arm64CiliumCallerConfigLdpCmpStores (FlagStores)
open Arm64CiliumCallerConfigLdpCmpFlags (left right result sign)
open Arm64Compare.Stores (value)

theorem setLhs_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (v : CC.Val)
    (read : le.get _t'1299 = some v) :
    InternalRun ge 1 (.State procedure Arm64CiliumCallerConfigLdpCmpCalls.setLhs k e le m)
      (.State procedure .Sskip k e (le.set ___a64_l_lhs v) m) := by
  rw [Arm64CiliumCallerConfigLdpCmpCalls.setLhs_source]
  exact .step trivial (CC.doStep_sound _ _ _ _ (by simp only [CC.doStep,CC.doEvalExpr,read])) (.refl _)

/-- The whole label28 `cmp x12, x8` of the Cilium caller for numeric registers 12 (value `y12`, tag 2) and
8 (value `y8`, tag 3): from the goto-resolved label through the width call, the original register 12 read,
the right operand loop with the original `program_modified` read of register 8, and the flag loop with
its four flag stores, back to the continuation of the label, with the flag cells as the final memory. -/
theorem instruction_run {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (entry wordTable tagTable wc8 tc8 bz bn bc bv : CC.Block) (y12 y8 : BitVec 64)
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (freeRead : e.get _kprog_arm64_program_read = none)
    (freeModified : e.get _kprog_arm64_program_modified = none)
    (observed12 : Arm64EntryMemory.gpr memory.nextblock memory (.Vptr entry 0) 12 = some (.Vlong y12,.Vint 2))
    (wordRoot : CC.Mem.load .Mint64 memory entry 0 = some (.Vptr wordTable 0))
    (tagRoot : CC.Mem.load .Mint64 memory entry 8 = some (.Vptr tagTable 0))
    (wordSlot8 : CC.Mem.load .Mint64 memory wordTable 64 = some (.Vptr wc8 0))
    (tagSlot8 : CC.Mem.load .Mint64 memory tagTable 64 = some (.Vptr tc8 0))
    (word8 : CC.Mem.load .Mint64 memory wc8 0 = some (.Vlong y8))
    (kind8 : CC.Mem.load .Mint8unsigned memory tc8 0 = some (.Vint 3))
    (zBinding : e.get ___a64_z = some (bz,CC.tuchar)) (nBinding : e.get ___a64_n = some (bn,CC.tuchar))
    (cBinding : e.get ___a64_c = some (bc,CC.tuchar)) (vBinding : e.get ___a64_v = some (bv,CC.tuchar))
    (rz : CC.Mem.validAccess memory .Mint8unsigned bz 0 .Writable = true)
    (rn : CC.Mem.validAccess memory .Mint8unsigned bn 0 .Writable = true)
    (rc : CC.Mem.validAccess memory .Mint8unsigned bc 0 .Writable = true)
    (rv : CC.Mem.validAccess memory .Mint8unsigned bv 0 .Writable = true) :
    ∃ S : FlagStores memory bz bn bc bv
        (value (left y12) (right y8) (result y12 y8) sign 0) (value (left y12) (right y8) (result y12 y8) sign 1)
        (value (left y12) (right y8) (result y12 y8) sign 2) (value (left y12) (right y8) (result y12 y8) sign 3),
      ∃ reached, CC.Star (CC.Step2 ge)
        (.State procedure Arm64CiliumCallerConfigLdpLabel28.landed k e le memory) CC.E0
        (.State procedure .Sskip k e reached S.after) := by
  obtain ⟨S⟩ := Arm64CiliumCallerConfigLdpCmpStores.flag_stores (zv := value (left y12) (right y8) (result y12 y8) sign 0)
    (nv := value (left y12) (right y8) (result y12 y8) sign 1) (cv := value (left y12) (right y8) (result y12 y8) sign 2)
    (vv := value (left y12) (right y8) (result y12 y8) sign 3) rz rn rc rv
  refine ⟨S,?_⟩
  let lenv := Arm64CiliumCallerConfigLdpWidth28.resultEnv le
  let K1 : CC.Cont := .Kloop1 Arm64CiliumCallerConfigLdpWidth28.body .Sbreak k
  let R : CC.Stmt := .Ssequence Arm64CiliumCallerConfigLdpCmpCalls.rhsLoop Arm64CiliumCallerConfigLdpCmpCalls.flagLoop
  let le1 := lenv.set _t'1299 (.Vlong y12)
  let le2 := le1.set ___a64_l_lhs (.Vlong y12)
  let le3 := ((le2.set _t'1300 (.Vlong y8)).set ___kprog_a64_fo_rhs (.Vlong y8)).set ___a64_l_rhs (.Vlong y8)
  have enter := Arm64CiliumCallerConfigLdpWidth28.enter e le memory k
  have exec := Arm64CiliumCallerConfigLdpWidth28.execute entered le memory k
  have readRun := Arm64CiliumCallerConfigLdpCmpCalls.read_run (frontier := memory.nextblock) e lenv memory
    (.Kseq Arm64CiliumCallerConfigLdpCmpCalls.setLhs (.Kseq R K1)) entry entryBinding freeRead (fun _ => none)
    (.Vlong y12) y12 2 observed12 rfl (by decide) (by decide)
  have width2 : le2.get ___a64_l_width__8 = some (.Vint 8) := by
    simp (disch := decide +kernel) only [le2,le1,lenv,Arm64CiliumCallerConfigLdpWidth28.resultEnv,CC.PTree.gss,CC.PTree.gso] <;> rfl
  have rhsRun : ∃ n, InternalRun ge n (.State procedure Arm64CiliumCallerConfigLdpCmpCalls.rhsLoop (.Kseq Arm64CiliumCallerConfigLdpCmpCalls.flagLoop K1) e le2 memory)
      (.State procedure .Sskip (.Kseq Arm64CiliumCallerConfigLdpCmpCalls.flagLoop K1) e le3 memory) := by
    exact Arm64CiliumCallerConfigLdpCmpRhs.rhs_run e le2 memory _ entry wordTable wc8 tagTable tc8 0 0 0 0 y8
      entryBinding width2 freeModified
      (by exact wordRoot) (by exact wordSlot8) (by exact tagRoot) (by exact tagSlot8) (by exact word8) (by exact kind8)
  obtain ⟨n3,rhsRun⟩ := rhsRun
  have width3 : le3.get ___a64_l_width__8 = some (.Vint 8) := by
    simp (disch := decide +kernel) only [le3,le2,le1,lenv,Arm64CiliumCallerConfigLdpWidth28.resultEnv,CC.PTree.gss,CC.PTree.gso] <;> rfl
  have lhs3 : le3.get ___a64_l_lhs = some (.Vlong y12) := by
    simp (disch := decide +kernel) only [le3,le2,CC.PTree.gss,CC.PTree.gso]
  have rhs3 : le3.get ___a64_l_rhs = some (.Vlong y8) := by
    simp (disch := decide +kernel) only [le3,CC.PTree.gss,CC.PTree.gso]
  obtain ⟨n4,flagRun⟩ := Arm64CiliumCallerConfigLdpCmpFlagRun.flag_loop_run e le3 memory K1 bz bn bc bv y12 y8
    width3 lhs3 rhs3 zBinding nBinding cBinding vBinding S
  have exit := Arm64CiliumCallerConfigLdpAddOperands.loopExit Arm64CiliumCallerConfigLdpWidth28.body k e
    (Arm64CiliumCallerConfigLdpCmpFlags.temps le3 y12 y8) S.after
  rw [Arm64CiliumCallerConfigLdpCmpCalls.source] at exec
  have first := (seq_run readRun).trans
    (setLhs_run e le1 memory (.Kseq R K1) (.Vlong y12) (CC.PTree.gss _ _ _))
  have pair := seq_run first
  have second := seq_run rhsRun
  have all := star_trans enter.sound (star_trans exec.sound (star_trans pair.sound (star_trans second.sound
    (star_trans flagRun.sound exit.sound))))
  exact ⟨_,by simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using all⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpLink
