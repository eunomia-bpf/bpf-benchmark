import KProgFormal.ClightRefinement.Arm64CiliumCallerXDPField

set_option Elab.async false
set_option maxRecDepth 4096

noncomputable section

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerXDPSelectedRead
open Arm64CiliumCallerLinkedProgram (ge)
open Arm64MemcpyReadCall (reader)
open Arm64CiliumCallerContext (offset inputOffset effect)

/-- Derive global-callee visibility from the SAME real reader allocation.
No independent reader invocation or supplied final-call success is selected. -/
theorem allocated_unshadowed {before after : CC.Mem} {e : CC.Env}
    (allocated : CC.AllocVariables ge.genv_cenv CC.emptyEnv before reader.fn_vars e after) :
    e.get Arm64Program._kprog_c_context_pointer = none := by
  have absent : Arm64Program._kprog_c_context_pointer ∉ CC.varNames reader.fn_vars := by decide +kernel
  simpa only [CC.emptyEnv,CC.PTree.gempty] using CC.allocVariables_env_other allocated absent

/-- The recorded original function-entry witness supplies that allocation;
this proof executes no second entry and chooses no replacement environment. -/
theorem entered_unshadowed {args : List CC.Val} {before after : CC.Mem}
    {e : CC.Env} {le : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge reader args before e le after) :
    e.get Arm64Program._kprog_c_context_pointer = none := by
  cases entered with
  | intro vars params separate allocated bound => exact allocated_unshadowed allocated

private theorem pointer_form (le : CC.TempEnv) (table cell ctx : CC.Block) (origin : CC.Integers.Ptrofs) :
    Arm64CiliumCallerXDPPointer.pointerTemps le table cell ctx origin =
      (((((((le.set Arm64Program.___a64_l_reg__3 (CC.Val.Vlong 19)).set
        Arm64Program._t'131 (CC.Val.Vptr table 0)).set Arm64Program._t'132 (CC.Val.Vptr cell 0)).set
        Arm64Program._t'133 (CC.Val.Vptr ctx origin)).set Arm64Program._t'16 (CC.Val.Vptr ctx origin)).set
        Arm64Program._t'16 (CC.Val.Vptr ctx origin)).set Arm64Program.___a64_xdp_pointer (CC.Val.Vptr ctx origin)) := rfl

private theorem context_form (le : CC.TempEnv) (helper ctx : CC.Block)
    (pointer origin : CC.Integers.Ptrofs) (extra : BitVec 64) :
    Arm64CiliumCallerXDPContext.temps le helper ctx pointer origin extra =
      (((((le.set Arm64Program._t'129 (CC.Val.Vptr helper 0)).set
        Arm64Program._t'130 (CC.Val.Vptr ctx origin)).set Arm64Program.___a64_xdp_off
        (CC.Val.Vlong (Arm64CiliumCallerXDPContext.displacement pointer origin extra))).set
        Arm64Program._t'128 (CC.Val.Vptr helper 0)).set Arm64Program.___a64_xdp_ctx (CC.Val.Vptr ctx origin)) := rfl

private def prepared (le : CC.TempEnv) (table cell helper ctx : CC.Block)
    (origin : CC.Integers.Ptrofs) (extra : BitVec 64) : CC.TempEnv :=
  Arm64CiliumCallerXDPContext.temps
    (Arm64CiliumCallerXDPPointer.pointerTemps le table cell ctx origin) helper ctx origin origin extra

/-- These are observations of the SAME checked prefix's actual output,
including the original width input. No final reader relation is assumed. -/
private theorem observations (le : CC.TempEnv) (table cell helper ctx : CC.Block)
    (origin : CC.Integers.Ptrofs) (extra : BitVec 64) :
    (prepared le table cell helper ctx origin extra).get Arm64Program.___a64_xdp_ctx =
      some (.Vptr ctx origin) ∧
    (prepared le table cell helper ctx origin extra).get Arm64Program.___a64_xdp_off =
      some (.Vlong extra) ∧
    (prepared le table cell helper ctx origin extra).get Arm64Program._width =
      le.get Arm64Program._width := by
  simp +decide only [prepared,context_form,pointer_form,CC.PTree.gss,CC.PTree.gso,
    Arm64CiliumCallerXDPField.displacement_self]

/-- Join the SAME 42-step original selected prefix, actual dynamic adapter
outcome and original return/outer-loop exit. The original entry witness proves
callee visibility; arbitrary actual adapter trace/supplied heap are retained. -/
theorem execute {args : List CC.Val} {allocationBefore allocationAfter : CC.Mem}
    {e : CC.Env} {entryTemps : CC.TempEnv}
    (entered : CC.FunctionEntry2 ge reader args allocationBefore e entryTemps allocationAfter)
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
      m trace (.Vptr result resultOfs) supplied) :
    CC.Star (CC.Step2 ge)
      (.State reader Arm64CiliumCallerXDPReadRoute.selected k e le m) trace
      (.State reader .Sskip k e
        (Arm64CiliumCallerXDPField.resultTemps which
          (prepared le table cell helper ctx origin (CC.Integers.Int64.repr (offset which))) result resultOfs) supplied) ∧
    (Arm64CiliumCallerXDPField.resultTemps which
      (prepared le table cell helper ctx origin (CC.Integers.Int64.repr (offset which))) result resultOfs).get
        Arm64Program.___a64_memory_value = some (.Vptr result resultOfs) := by
  let current := prepared le table cell helper ctx origin (CC.Integers.Int64.repr (offset which))
  have facts := observations le table cell helper ctx origin (CC.Integers.Int64.repr (offset which))
  have preparedRun := Arm64CiliumCallerXDPPointer.through_context e le m k entry table cell helper ctx
    origin origin (CC.Integers.Int64.repr (offset which)) hentry hbase hoff rootRead slotRead wordRead helperHeader helperRead
  have field := Arm64CiliumCallerXDPField.execute which e current m supplied
    (Arm64CiliumCallerXDPPointer.outer k) ctx result origin resultOfs trace
    (entered_unshadowed entered) facts.1 facts.2.1 (facts.2.2.trans hwidth) outcome
  have finish : InternalRun ge 2
      (.State reader .Sskip (Arm64CiliumCallerXDPPointer.outer k) e
        (Arm64CiliumCallerXDPField.resultTemps which current result resultOfs) supplied)
      (.State reader .Sskip k e
        (Arm64CiliumCallerXDPField.resultTemps which current result resultOfs) supplied) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))
  refine ⟨?_,?_⟩
  · simpa only [CC.E0,CC.Eapp,List.nil_append,List.append_nil,current,prepared] using
      star_trans preparedRun.sound (star_trans field finish.sound)
  · exact CC.PTree.gss _ _ _

end KProgFormal.ClightRefinement.Arm64CiliumCallerXDPSelectedRead
