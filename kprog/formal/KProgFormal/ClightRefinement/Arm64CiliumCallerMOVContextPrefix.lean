import KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContextWriteback

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContextPrefix
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation initialTemps)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerContext

noncomputable def firstTemps (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (result : CC.Block) (ofs : CC.Integers.Ptrofs) : CC.TempEnv :=
  (initialTemps (.Vptr ctx ctxOfs)).set (temp false) (.Vptr result ofs)
noncomputable def secondTemps (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (first : CC.Block) (firstOfs : CC.Integers.Ptrofs) (second : CC.Block) (secondOfs : CC.Integers.Ptrofs) :=
  (firstTemps ctx ctxOfs first firstOfs).set (temp true) (.Vptr second secondOfs)

/-- The next original statement is the second original callback stage. -/
theorem source_stages : stage true = next false := by
  exact ite_eq_left (rfl : true = true)

/-- The actual first callback return updates its result temporary, retaining
ctx for the original second callback regardless of the supplied heap. -/
theorem context_temp (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (result : CC.Block) (ofs : CC.Integers.Ptrofs) :
    (firstTemps ctx ctxOfs result ofs).get _ctx = some (.Vptr ctx ctxOfs) := by
  unfold firstTemps
  rw [CC.PTree.gso _ _ _ _ (by decide +kernel : temp false ≠ _ctx)]
  exact CC.PTree.gss _ _ _

structure First (m : CC.Mem) (abi : ABI m) (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (result : CC.Block) (ofs : CC.Integers.Ptrofs) (trace : CC.Trace) (supplied : CC.Mem) (k : CC.Cont) where
  after : CC.Mem
  run : CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m) trace
    (.State procedure (next false) k (allocation m).1 (firstTemps ctx ctxOfs result ofs) after)
  stored : CC.Mem.store .Mint64 supplied abi.block 0 (.Vptr result ofs) = some after
  read : CC.Mem.load .Mint64 after abi.block 0 = some (.Vptr result ofs)
  frame : FrameBelow m.nextblock supplied after
  access : after.access = supplied.access
  frontier : after.nextblock = supplied.nextblock

/-- Quantify an actual first outcome; its real invocation and store produce
the exact intermediate heap used by the next callback. -/
theorem first_outcome {m supplied : CC.Mem} (abi : ABI m) (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (result : CC.Block) (ofs : CC.Integers.Ptrofs) (trace : CC.Trace)
    (provider : CC.externalCall effect ge.genv_genv.toSenv [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (0#32)]
      (allocation m).2 trace (.Vptr result ofs) supplied)
    (writable : CC.Mem.validAccess supplied .Mint64 abi.block 0 .Writable = true) (k : CC.Cont) :
    Nonempty (First m abi ctx ctxOfs result ofs trace supplied k) := by
  obtain ⟨after,run,stored,read,frame,access,frontier⟩ :=
    Arm64CiliumCallerMOVContextWriteback.from_entry abi ctx ctxOfs result ofs trace provider writable k
  exact ⟨⟨after,run,stored,read,frame,access,frontier⟩⟩

structure Final {m : CC.Mem} {abi : ABI m} {ctx : CC.Block} {ctxOfs : CC.Integers.Ptrofs}
    {result : CC.Block} {ofs : CC.Integers.Ptrofs} {trace : CC.Trace} {supplied : CC.Mem} {k : CC.Cont}
    (first : First m abi ctx ctxOfs result ofs trace supplied k)
    (resultSecond : CC.Block) (ofsSecond : CC.Integers.Ptrofs) (traceSecond : CC.Trace) (suppliedSecond : CC.Mem) where
  after : CC.Mem
  run : CC.Star (CC.Step2 ge) (.Callstate (.Internal procedure) [.Vptr ctx ctxOfs] k m) (CC.Eapp trace traceSecond)
    (.State procedure (next true) k (allocation m).1 (secondTemps ctx ctxOfs result ofs resultSecond ofsSecond) after)
  stored : CC.Mem.store .Mint64 suppliedSecond abi.block 8 (.Vptr resultSecond ofsSecond) = some after
  readSecond : CC.Mem.load .Mint64 after abi.block 8 = some (.Vptr resultSecond ofsSecond)
  readFirst : CC.Mem.load .Mint64 after abi.block 0 = CC.Mem.load .Mint64 suppliedSecond abi.block 0
  frame : FrameBelow m.nextblock suppliedSecond after
  access : after.access = suppliedSecond.access
  frontier : after.nextblock = suppliedSecond.nextblock

/-- Both original callbacks execute in the SAME current world, with the
second provider starting on the exact first invocation's result. Nothing
requires that provider to preserve the first pointer or other pre-call bytes. -/
theorem execute {m supplied : CC.Mem} (abi : ABI m) (ctx : CC.Block) (ctxOfs : CC.Integers.Ptrofs)
    (result : CC.Block) (ofs : CC.Integers.Ptrofs) (trace : CC.Trace)
    (provider : CC.externalCall effect ge.genv_genv.toSenv [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (0#32)]
      (allocation m).2 trace (.Vptr result ofs) supplied)
    (writable : CC.Mem.validAccess supplied .Mint64 abi.block 0 .Writable = true) (k : CC.Cont) :
    ∃ first : First m abi ctx ctxOfs result ofs trace supplied k,
      ∀ (resultSecond : CC.Block) (ofsSecond : CC.Integers.Ptrofs) (traceSecond : CC.Trace) (suppliedSecond : CC.Mem),
      CC.externalCall effect ge.genv_genv.toSenv [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (4#32)]
        first.after traceSecond (.Vptr resultSecond ofsSecond) suppliedSecond →
      CC.Mem.validAccess suppliedSecond .Mint64 abi.block 8 .Writable = true →
      Nonempty (Final first resultSecond ofsSecond traceSecond suppliedSecond) := by
  obtain ⟨first⟩ := first_outcome abi ctx ctxOfs result ofs trace provider writable k
  refine ⟨first,?_⟩
  intro resultSecond ofsSecond traceSecond suppliedSecond providerSecond writableSecond
  have reprFour : CC.Integers.Int.repr (inputOffset true) = (4#32) := by decide +kernel
  have actualProvider : CC.externalCall effect ge.genv_genv.toSenv
      [.Vptr ctx ctxOfs,.Vint (0#32),.Vint (CC.Integers.Int.repr (inputOffset true))]
      first.after traceSecond (.Vptr resultSecond ofsSecond) suppliedSecond := by
    simpa only [reprFour] using providerSecond
  obtain ⟨after,run,stored,read,other,frame,access,frontier⟩ :=
    Arm64CiliumCallerMOVContextWriteback.execute_pair abi true ctx ctxOfs resultSecond ofsSecond traceSecond
      actualProvider writableSecond (firstTemps ctx ctxOfs result ofs) k (context_temp ctx ctxOfs result ofs)
  rw [source_stages] at run
  exact ⟨⟨after,star_trans first.run run,stored,read,
    CC.Mem.load_store_other stored .Mint64 abi.block 0 (.inr (.inl (by decide))),frame,access,frontier⟩⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerMOVContextPrefix
