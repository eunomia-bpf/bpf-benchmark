import KProgFormal.ClightRefinement.Arm64CiliumCallerXDPSelectedRead
import KProgFormal.ClightRefinement.Arm64MemcpyReadReturnSource

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerXDPReaderReturn
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64MemcpyReadCall (reader)
open Arm64CiliumCallerContext (offset inputOffset effect)

/-- This is the ORIGINAL result assignment followed by the ORIGINAL reader
outer loop and return. It retains pointer provenance despite the ulong type. -/
theorem source : Arm64CiliumCallerXDPReadRoute.result =
    .Sset Arm64Program._result (.Etempvar Arm64Program.___a64_memory_value CC.tulong) ∧
    Arm64MemcpyReadSource.result = .Sreturn (some (.Etempvar Arm64Program._result CC.tulong)) := ⟨rfl,rfl⟩

noncomputable def continuation (k : CC.Cont) : CC.Cont :=
  .Kseq Arm64CiliumCallerXDPReadRoute.result (Arm64MemcpyReadSource.outerCont k)

/-- Execute the real five transitions through result-copy and loop exits;
the SAME callback pointer survives, rather than a guessed numeric cast. -/
theorem suffix (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont)
    (result : CC.Block) (ofs : CC.Integers.Ptrofs)
    (read : le.get Arm64Program.___a64_memory_value = some (.Vptr result ofs)) :
    InternalRun ge 5
      (.State reader .Sskip (continuation k) e le m)
      (.State reader Arm64MemcpyReadSource.result k e
        (le.set Arm64Program._result (.Vptr result ofs)) m) := by
  unfold continuation
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  rw [source.1]
  refine .step (mid := .State reader .Sskip (Arm64MemcpyReadSource.outerCont k) e
    (le.set Arm64Program._result (.Vptr result ofs)) m) trivial (CC.doStep_sound _ _ _ _ ?_) ?_
  · simp only [CC.doStep,CC.doEvalExpr,read]
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  refine .step trivial (CC.doStep_sound _ _ _ _ rfl) ?_
  exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

structure Released (before supplied after : CC.Mem) (e : CC.Env) : Prop where
  freed : CC.Mem.freeList supplied (CC.blocksOfEnv ge.genv_cenv e) = some after
  caller : FrameBelow before.nextblock supplied after
  contents : after.contents = supplied.contents
  nextblock : after.nextblock = supplied.nextblock
  released : ∀ row ∈ CC.blocksOfEnv ge.genv_cenv e,∀ ofs,
    row.2.1 ≤ ofs → ofs < row.2.2 → ∀ kind permission,
      CC.Mem.perm after row.1 ofs kind permission = false

/-- Only the actual allocated local Freeable ranges are required on the
callback's supplied heap. Other permissions/contents may change arbitrarily;
no global access-map equality or before/after heap purity is imposed. -/
theorem free {args : List CC.Val} {before allocated supplied : CC.Mem}
    {e : CC.Env} {entryTemps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge reader args before e entryTemps allocated)
    (owned : ∀ id value,e.get id = some value →
      CC.Mem.rangePerm supplied value.1 0 (CC.sizeof ge.genv_cenv value.2) .Cur .Freeable = true) :
    ∃ after,Released before supplied after e := by
  cases entered with
  | intro vars params separate allocation bound =>
    obtain ⟨after,freed,caller,contents,nextblock,released⟩ := deallocate_live_locals allocation owned
    exact ⟨after,freed,caller,contents,nextblock,released⟩

/-- Derive the real return transition and free-list from the recorded SAME
entry witness. No second allocation or successful free/return oracle is input. -/
theorem exit {args : List CC.Val} {before allocated supplied : CC.Mem}
    {e : CC.Env} {entryTemps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge reader args before e entryTemps allocated)
    (owned : ∀ id value,e.get id = some value →
      CC.Mem.rangePerm supplied value.1 0 (CC.sizeof ge.genv_cenv value.2) .Cur .Freeable = true)
    (le : CC.TempEnv) (k : CC.Cont) (result : CC.Block) (ofs : CC.Integers.Ptrofs)
    (read : le.get Arm64Program.___a64_memory_value = some (.Vptr result ofs)) :
    ∃ after,Released before supplied after e ∧
      InternalRun ge 6
        (.State reader .Sskip (continuation k) e le supplied)
        (.Returnstate (.Vptr result ofs) (CC.callCont k) after) := by
  obtain ⟨after,released⟩ := free entered owned
  have returned : InternalRun ge 1
      (.State reader Arm64MemcpyReadSource.result k e
        (le.set Arm64Program._result (.Vptr result ofs)) supplied)
      (.Returnstate (.Vptr result ofs) (CC.callCont k) after) := by
    rw [source.2]
    refine .step trivial (CC.doStep_sound _ _ _ _ ?_) (.refl _)
    simp only [CC.doStep,CC.doEvalExpr,CC.PTree.gss,released.freed]
    rfl
  exact ⟨after,released,(suffix e le supplied k result ofs read).trans returned⟩

/-- Original selected body, actual callback trace/supplied heap, actual result
copy and full local deallocation compose to the reader's true Returnstate. -/
theorem execute {args : List CC.Val} {before allocated : CC.Mem}
    {e : CC.Env} {entryTemps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge reader args before e entryTemps allocated)
    (which : Bool) (le : CC.TempEnv) (m supplied : CC.Mem) (k : CC.Cont)
    (entry table cell helper ctx result : CC.Block) (origin resultOfs : CC.Integers.Ptrofs) (trace : CC.Trace)
    (hentry : le.get Arm64Program._entry = some (.Vptr entry 0))
    (hbase : le.get Arm64Program._base = some (.Vlong 19))
    (hoff : le.get Arm64Program.___a64_memory_off = some (.Vlong (CC.Integers.Int64.repr (offset which))))
    (hwidth : le.get Arm64Program._width = some (.Vint 8))
    (rootRead : CC.Mem.load .Mint64 m entry 0 = some (.Vptr table 0))
    (slotRead : CC.Mem.load .Mint64 m table 152 = some (.Vptr cell 0))
    (wordRead : CC.Mem.load .Mint64 m cell 0 = some (.Vptr ctx origin))
    (helperHeader : CC.Mem.load .Mint64 m entry 680 = some (.Vptr helper 0))
    (helperRead : CC.Mem.load .Mint64 m helper 0 = some (.Vptr ctx origin))
    (outcome : CC.externalCall effect ge.genv_genv.toSenv
      [.Vptr ctx origin,.Vint (0#32),.Vint (CC.Integers.Int.repr (inputOffset which))]
      m trace (.Vptr result resultOfs) supplied)
    (owned : ∀ id value,e.get id = some value →
      CC.Mem.rangePerm supplied value.1 0 (CC.sizeof ge.genv_cenv value.2) .Cur .Freeable = true) :
    ∃ after,Released before supplied after e ∧
      CC.Star (CC.Step2 ge)
        (.State reader Arm64CiliumCallerXDPReadRoute.selected (continuation k) e le m) trace
        (.Returnstate (.Vptr result resultOfs) (CC.callCont k) after) := by
  obtain ⟨body,read⟩ := Arm64CiliumCallerXDPSelectedRead.execute entered which le m supplied
    (continuation k) entry table cell helper ctx result origin resultOfs trace
    hentry hbase hoff hwidth rootRead slotRead wordRead helperHeader helperRead outcome
  obtain ⟨after,released,returned⟩ := exit entered owned _ k result resultOfs read
  refine ⟨after,released,?_⟩
  simpa only [CC.E0,CC.Eapp,List.append_nil] using star_trans body returned.sound

end KProgFormal.ClightRefinement.Arm64CiliumCallerXDPReaderReturn
