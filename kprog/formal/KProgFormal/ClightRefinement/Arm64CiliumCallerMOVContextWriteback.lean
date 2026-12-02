import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContextCall

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContextWriteback
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation initialTemps)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerContext
  (ABI abiType pointerType field offset assign next temp stage first_stage inputOffset effect callee)
open Arm64CiliumCallerMOVContextCall (layout continuation callContinuation call_ready)

/-- Construct the original ABI resource from the CURRENT actual allocation
and checked layout, independently of any earlier world's execution. -/
theorem abi_storage (m : CC.Mem) : Nonempty (ABI m) :=
  Arm64CiliumCallerContext.abi_storage m

private theorem writeback_at (e : CC.Env) (block : CC.Block)
    (binding : e.get ___a64_sim_abi = some (block,abiType))
    (endPointer : Bool) (result : CC.Block) (resultOfs : CC.Integers.Ptrofs)
    (supplied after : CC.Mem)
    (stored : CC.Mem.store .Mint64 supplied block (offset endPointer)
      (.Vptr result resultOfs) = some after) (le : CC.TempEnv) (k : CC.Cont) :
    InternalRun ge 4
      (.Returnstate (.Vptr result resultOfs)
        (.Kcall (some (temp endPointer)) procedure e le (continuation endPointer k)) supplied)
      (.State procedure (next endPointer) k e
        (le.set (temp endPointer) (.Vptr result resultOfs)) after) := by
  let updated := le.set (temp endPointer) (.Vptr result resultOfs)
  have target : CC.doEvalLvalue ge e updated supplied
      (.Efield (.Evar ___a64_sim_abi abiType) (field endPointer) pointerType) =
      some (block,CC.Integers.Ptrofs.repr (offset endPointer),.Full) := by
    simp only [CC.doEvalLvalue,CC.doEvalExpr,CC.lvalOfVar,binding,
      CC.doDerefLoc,abiType,CC.accessMode,CC.typeof,CC.lvalOfField,
      layout.1,layout.2.2.1 endPointer]
    cases endPointer <;> rfl
  have value : CC.doEvalExpr ge e updated supplied
      (.Etempvar (temp endPointer) pointerType) = some (.Vptr result resultOfs) :=
    CC.PTree.gss _ _ _
  have cast : CC.Cop.semCast (.Vptr result resultOfs) pointerType pointerType supplied =
      some (.Vptr result resultOfs) := rfl
  have assigned : CC.doAssignLoc ge.genv_cenv pointerType supplied block
      (CC.Integers.Ptrofs.repr (offset endPointer)) .Full (.Vptr result resultOfs) = some after := by
    cases endPointer <;> exact stored
  have step : CC.Step2 ge
      (.State procedure (assign endPointer) (.Kseq (next endPointer) k) e updated supplied) CC.E0
      (.State procedure .Sskip (.Kseq (next endPointer) k) e updated after) := by
    apply CC.doStep_sound
    simp only [assign,CC.doStep,target,value,CC.typeof,cast,assigned]
  have run : InternalRun ge 4
      (.Returnstate (.Vptr result resultOfs) (.Kcall (some (temp endPointer)) procedure e le (continuation endPointer k)) supplied)
      (.State procedure (next endPointer) k e updated after) := by
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl)
        (.step trivial step (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))))
  exact run

/-- The real callback RETURN and original ABI assignment execute4internal
steps. The actual supplied heap's local Mint64 write permission derives the store/readback. -/
theorem writeback {m supplied : CC.Mem} (abi : ABI m) (endPointer : Bool)
    (result : CC.Block) (resultOfs : CC.Integers.Ptrofs)
    (writable : CC.Mem.validAccess supplied .Mint64 abi.block (offset endPointer) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ after,
      InternalRun ge 4
        (.Returnstate (.Vptr result resultOfs) (callContinuation (m := m) endPointer le k) supplied)
        (.State procedure (next endPointer) k (allocation m).1
          (le.set (temp endPointer) (.Vptr result resultOfs)) after) ∧
      CC.Mem.store .Mint64 supplied abi.block (offset endPointer)
        (.Vptr result resultOfs) = some after ∧
      CC.Mem.load .Mint64 after abi.block (offset endPointer) =
        some (.Vptr result resultOfs) ∧
      (∀ b,b ≠ abi.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c supplied b o) ∧
      FrameBelow m.nextblock supplied after ∧ after.access = supplied.access ∧
      after.nextblock = supplied.nextblock := by
  have valid := writable
  obtain ⟨after,stored⟩ : ∃ after,
      CC.Mem.store .Mint64 supplied abi.block (offset endPointer)
        (.Vptr result resultOfs) = some after := by
    simp only [CC.Mem.store,valid,ite_true]
    exact ⟨_,rfl⟩
  have run := writeback_at (allocation m).1 abi.block abi.binding endPointer result resultOfs
    supplied after stored le k
  exact ⟨after,run,stored,CC.Mem.load_store_same stored,
    (fun b different c o => CC.Mem.load_store_other stored c b o (.inl different)),
    FrameBelow.store abi.fresh stored,CC.Mem.store_access stored,CC.Mem.store_nextblock stored⟩

/-- One actual exported context call with its real external semantic outcome.
Trace and supplied heap remain explicit;writeback is the same invocation. -/
theorem execute_pair {m before supplied : CC.Mem} (abi : ABI m) (endPointer : Bool)
    (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (result : CC.Block) (resultOfs : CC.Integers.Ptrofs) (trace : CC.Trace)
    (provider : CC.externalCall effect ge.genv_genv.toSenv
      [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (CC.Integers.Int.repr (inputOffset endPointer))]
      before trace (.Vptr result resultOfs) supplied)
    (writable : CC.Mem.validAccess supplied .Mint64 abi.block (offset endPointer) .Writable = true)
    (le : CC.TempEnv) (k : CC.Cont) (input : le.get _ctx = some (.Vptr ctx ctxOfs)) :
    ∃ after,
      CC.Star (CC.Step2 ge)
        (.State procedure (stage endPointer) k (allocation m).1 le before)
        trace (.State procedure (next endPointer) k (allocation m).1
          (le.set (temp endPointer) (.Vptr result resultOfs)) after) ∧
      CC.Mem.store .Mint64 supplied abi.block (offset endPointer) (.Vptr result resultOfs) = some after ∧
      CC.Mem.load .Mint64 after abi.block (offset endPointer) = some (.Vptr result resultOfs) ∧
      (∀ b,b ≠ abi.block → ∀ c o,CC.Mem.load c after b o = CC.Mem.load c supplied b o) ∧
      FrameBelow m.nextblock supplied after ∧ after.access = supplied.access ∧
      after.nextblock = supplied.nextblock := by
  obtain ⟨after,suffix,stored,read,other,frame,access,next⟩ :=
    writeback abi endPointer result resultOfs writable le k
  have externalStep : CC.Star (CC.Step2 ge)
      (.Callstate callee [.Vptr ctx ctxOfs,.Vint (0#32),
        .Vint (CC.Integers.Int.repr (inputOffset endPointer))]
        (callContinuation (m := m) endPointer le k) before)
      trace (.Returnstate (.Vptr result resultOfs)
        (callContinuation (m := m) endPointer le k) supplied) :=
    .step _ _ _ _ _ _ (.external_function _ _ _ _ _ _ _ _ _ _ provider) (.refl _)
      (by simp [CC.E0,CC.Eapp])
  refine ⟨after,?_,stored,read,other,frame,access,next⟩
  simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil] using
    star_trans (call_ready endPointer ctx ctxOfs le k input).sound (star_trans externalStep suffix.sound)



/-- Actual first callback outcome followed from the real current entry.
Only the supplied heap's local write permission is required; the provider
may change other memory and emit any trace admitted by its real relation. -/
theorem from_entry {m supplied : CC.Mem} (abi : ABI m) (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (result : CC.Block) (resultOfs : CC.Integers.Ptrofs) (trace : CC.Trace)
    (provider : CC.externalCall effect ge.genv_genv.toSenv
      [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (0#32)] (allocation m).2 trace (.Vptr result resultOfs) supplied)
    (writable : CC.Mem.validAccess supplied .Mint64 abi.block 0 .Writable = true) (k : CC.Cont) :
    ∃ after,
      CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m) trace
        (.State procedure (next false) k (allocation m).1
          ((initialTemps (.Vptr ctx ctxOfs)).set (temp false) (.Vptr result resultOfs)) after) ∧
      CC.Mem.store .Mint64 supplied abi.block 0 (.Vptr result resultOfs) = some after ∧
      CC.Mem.load .Mint64 after abi.block 0 = some (.Vptr result resultOfs) ∧
      FrameBelow m.nextblock supplied after ∧ after.access = supplied.access ∧ after.nextblock = supplied.nextblock := by
  have reprZero : CC.Integers.Int.repr 0 = (0#32) := by decide +kernel
  have actualProvider : CC.externalCall effect ge.genv_genv.toSenv
      [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (CC.Integers.Int.repr (inputOffset false))]
      (allocation m).2 trace (.Vptr result resultOfs) supplied := by
    simpa only [inputOffset,Bool.false_eq_true,ite_false,reprZero] using provider
  obtain ⟨after,run,stored,read,other,frame,access,frontier⟩ := execute_pair abi false ctx ctxOfs result resultOfs trace
    actualProvider writable (initialTemps (.Vptr ctx ctxOfs)) k (CC.PTree.gss _ _ _)
  have body : CC.Star (CC.Step2 ge)
      (.State procedure procedure.fn_body k (allocation m).1 (initialTemps (.Vptr ctx ctxOfs)) (allocation m).2) trace
      (.State procedure (next false) k (allocation m).1
        ((initialTemps (.Vptr ctx ctxOfs)).set (temp false) (.Vptr result resultOfs)) after) := by
    simpa only [first_stage] using run
  exact ⟨after,.step _ _ _ _ _ _ (Arm64CiliumCallerMOVAllocation.entry_step m (.Vptr ctx ctxOfs) k)
    body (by simp [CC.E0,CC.Eapp]),stored,read,frame,access,frontier⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContextWriteback
