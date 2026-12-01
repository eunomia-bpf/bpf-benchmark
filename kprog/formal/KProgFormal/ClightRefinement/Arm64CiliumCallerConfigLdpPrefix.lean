import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpPost
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpFault

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpPrefix
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpComponent
open Arm64CiliumCallerConfigLdpPre (pre access post)

/-- The continuation of the label20 pair load body: the setup loop and the width loop. -/
noncomputable def bodyCont (k : CC.Cont) : CC.Cont :=
  .Kloop1 (.Ssequence Arm64CiliumCallerConfigLdpSetup.inner Arm64CiliumCallerConfigLdpSetup.rest) .Sbreak
    (.Kloop1 Arm64CiliumCallerConfigLdpWidth.body .Sbreak k)

private theorem enterSeq (a b : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure (.Ssequence a b) k e le memory)
      (.State procedure a (.Kseq b k) e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem skipSeq (a : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure .Sskip (.Kseq a k) e le memory)
      (.State procedure a k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

/-- The pre-access update keeps the pair-mode temporaries and the width. -/
theorem pre_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ count reached, InternalRun ge count (.State procedure pre k e le memory)
      (.State procedure .Sskip k e reached memory) ∧
      reached.get ___a64_pm_load__1 = le.get ___a64_pm_load__1 ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 ∧
      reached.get ___a64_l_width__6 = le.get ___a64_l_width__6 := by ldp_component

/-- From the statements after the overlap checks to the access dispatch. -/
theorem pre_access (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) :
    ∃ count reached, InternalRun ge count
      (.State procedure Arm64CiliumCallerConfigLdpOverlap.rest k e le memory)
      (.State procedure access (.Kseq post k) e reached memory) ∧
      reached.get ___a64_pm_load__1 = le.get ___a64_pm_load__1 ∧
      reached.get ___a64_pm_slots__1 = le.get ___a64_pm_slots__1 ∧
      reached.get ___a64_pm_hi__1 = le.get ___a64_pm_hi__1 ∧
      reached.get ___a64_l_width__6 = le.get ___a64_l_width__6 := by
  obtain ⟨n,reached,run,f1,f2,f3,f4⟩ := pre_run e le memory (.Kseq (.Ssequence access post) k)
  refine ⟨1 + (n + (1 + 1)), reached, ?_, f1, f2, f3, f4⟩
  rw [Arm64CiliumCallerConfigLdpPre.source]
  exact (enterSeq pre _ k e le memory).trans (run.trans ((skipSeq _ k e reached memory).trans
    (enterSeq access post k e reached memory)))

/-- From the goto-resolved label20: the width call, the pair-mode setup, the overlap
checks, the read-fault statement for register 19 and the pre-access update reach the
access dispatch with pair-mode temporaries (load 1, two slots, high offset 8, width 8). -/
theorem entry_run {args : List CC.Val} {initial heap : CC.Mem} {e : CC.Env} {temps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge procedure args initial e temps heap)
    (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont) (table cell xdp : CC.Block)
    (tableBinding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (.Vptr cell 0))
    (tag : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint 1))
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdp,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned memory xdp 0 = some (.Vint 1)) :
    ∃ n reached, InternalRun ge n
      (.State procedure Arm64CiliumCallerConfigByteSecondLabel20.landed k e le memory)
      (.State procedure access (.Kseq post (bodyCont k)) e reached memory) ∧
      reached.get ___a64_pm_load__1 = some (.Vint 1) ∧
      reached.get ___a64_pm_slots__1 = some (.Vint 2) ∧
      reached.get ___a64_pm_hi__1 = some (.Vint 8) ∧
      reached.get ___a64_l_width__6 = some (.Vint 8) := by
  have r1 := Arm64CiliumCallerConfigLdpWidth.enter e le memory k
  have r2 := Arm64CiliumCallerConfigLdpWidth.execute entered le memory k
  have width := Arm64CiliumCallerConfigLdpWidth.value le
  have r3 := Arm64CiliumCallerConfigLdpSetup.run e (Arm64CiliumCallerConfigLdpWidth.resultEnv le) memory k width
  let s := Arm64CiliumCallerConfigLdpSetup.resultEnv (Arm64CiliumCallerConfigLdpWidth.resultEnv le)
  have load : s.get ___a64_pm_load__1 = some (.Vint 1) := by
    simp (disch := decide +kernel) only [s,Arm64CiliumCallerConfigLdpSetup.resultEnv,CC.PTree.gss,CC.PTree.gso]
    rfl
  obtain ⟨n4,r4⟩ := Arm64CiliumCallerConfigLdpOverlap.run e s memory k load
  let o := Arm64CiliumCallerConfigLdpOverlap.resultEnv s
  have loadO : o.get ___a64_pm_load__1 = some (.Vint 1) := by
    simp (disch := decide +kernel) only [o,Arm64CiliumCallerConfigLdpOverlap.resultEnv,CC.PTree.gss,CC.PTree.gso]
    exact load
  obtain ⟨n5,r5⟩ := Arm64CiliumCallerConfigLdpFault.run e o memory table cell xdp (bodyCont k)
    tableBinding slot tag xdpBinding xdpRead loadO
  let f := Arm64CiliumCallerConfigLdpFault.resultEnv cell o
  obtain ⟨n6,reached,r6,fl,fs,fh,fw⟩ := pre_access e f memory (bodyCont k)
  refine ⟨_,reached,(((r1.trans r2).trans r3).trans r4).trans (r5.trans r6),?_,?_,?_,?_⟩
  · rw [fl]
    simp (disch := decide +kernel) only [f,Arm64CiliumCallerConfigLdpFault.resultEnv,CC.PTree.gss,CC.PTree.gso]
    exact loadO
  · rw [fs]
    simp (disch := decide +kernel) only [f,o,s,Arm64CiliumCallerConfigLdpFault.resultEnv,Arm64CiliumCallerConfigLdpOverlap.resultEnv,
      Arm64CiliumCallerConfigLdpSetup.resultEnv,CC.PTree.gss,CC.PTree.gso]
    rfl
  · rw [fh]
    simp (disch := decide +kernel) only [f,o,s,Arm64CiliumCallerConfigLdpFault.resultEnv,Arm64CiliumCallerConfigLdpOverlap.resultEnv,
      Arm64CiliumCallerConfigLdpSetup.resultEnv,CC.PTree.gss,CC.PTree.gso]
    rfl
  · rw [fw]
    simp (disch := decide +kernel) only [f,o,s,Arm64CiliumCallerConfigLdpFault.resultEnv,Arm64CiliumCallerConfigLdpOverlap.resultEnv,
      Arm64CiliumCallerConfigLdpSetup.resultEnv,CC.PTree.gss,CC.PTree.gso]
    exact width

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpPrefix
