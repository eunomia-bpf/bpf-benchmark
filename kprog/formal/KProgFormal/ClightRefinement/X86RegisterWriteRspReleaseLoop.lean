import KProgFormal.ClightRefinement.X86RegisterWriteRspReleaseShape

namespace KProgFormal.ClightRefinement.X86RegisterWriteRspReleaseLoop

noncomputable abbrev iteration := X86RegisterWriteRspReleaseShape.iteration
noncomputable abbrev loopContinuation := X86RegisterWriteRspReleaseShape.loopContinuation
noncomputable abbrev wrapperContinuation := X86RegisterWriteRspReleaseShape.wrapperContinuation
noncomputable def temps (le : CC.TempEnv) : CC.TempEnv :=
  (le.set X86_program_profile_bpf.___x86_release_i__5 (.Vint (0#32))).set
    X86_program_profile_bpf.___x86_release_off__5 (.Vlong (0#64 - 48#64))
noncomputable def wrapperTemps (le : CC.TempEnv) (stack : CC.Block) (old next : BitVec 64) (base : CC.Integers.Ptrofs := 0) : CC.TempEnv :=
  (((le.set X86_program_profile_bpf.___x86_release_mem__5 (.Vptr stack base)).set
    X86_program_profile_bpf.___x86_release_old__5 (.Vlong old)).set
    X86_program_profile_bpf.___x86_release_new__5 (.Vlong next))

export X86RegisterWriteRspReleaseShape (source)

/-- Header read, wrapper assignments and inner initialization compose in twenty-two steps. -/
theorem enter (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (function : CC.Function) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont)
    (memory : CC.Mem) (bindingBlock stack : CC.Block) (old next : BitVec 64) (base : CC.Integers.Ptrofs := 0)
    (binding : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr bindingBlock 0))
    (header : CC.Mem.load CC.Mptr memory bindingBlock 8 = some (.Vptr stack base))
    (fromRead : le.get X86_program_profile_bpf.___x86_release_from__5 = some (.Vlong old))
    (toRead : le.get X86_program_profile_bpf.___x86_release_to__5 = some (.Vlong next))
    (increasing : CC.Integers.Int64.cmp .Cgt next old = true) :
    InternalRun ge 22
      (.State function X86RegisterWriteRspRelease.increasing k e le memory)
      (.State function iteration (loopContinuation (wrapperContinuation k)) e
        (temps (wrapperTemps le stack old next base)) memory) :=
  X86RegisterWriteRspReleaseShape.from_header ge layout function e le k memory
    bindingBlock stack old next base binding header fromRead toRead increasing

/-- The original table frontier and constructed stack-header observation reach
    the same inner release decision with the wrapper's actual temporaries. -/
theorem from_table (ge : CC.CGenv) (layout : X86RegisterReadValue.Layout ge)
    (function : CC.Function) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont)
    (memory : CC.Mem) (bindingBlock cellsBlock stack : CC.Block) (cellsOffset : CC.Integers.Ptrofs)
    (old next : BitVec 64) (base : CC.Integers.Ptrofs := 0)
    (binding : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr bindingBlock 0))
    (destination : le.get X86_program_profile_bpf._dst = some (.Vint (4#32)))
    (oldSp : le.get X86_program_profile_bpf.___x86_write_old_sp__5 = some (.Vlong old))
    (cells : CC.Mem.load CC.Mptr memory bindingBlock 0 = some (.Vptr cellsBlock cellsOffset))
    (header : CC.Mem.load CC.Mptr memory bindingBlock 8 = some (.Vptr stack base))
    (newSp : CC.Mem.load CC.Mptr memory cellsBlock
      (CC.Integers.Ptrofs.unsigned (cellsOffset + 64)) = some (.Vlong next))
    (increasing : CC.Integers.Int64.cmp .Cgt next old = true) :
    InternalRun ge 40
      (.State function .Sskip (X86ShiftWriteback.tableCont k) e le memory)
      (.State function iteration
        (loopContinuation (wrapperContinuation (X86RegisterWriteRspRelease.releaseContinuation k))) e
        (temps (wrapperTemps (X86RegisterWriteRspRelease.temps le cellsBlock cellsOffset old next)
          stack old next base)) memory) :=
  X86RegisterWriteRspReleaseShape.from_table_with_header ge layout function e le k memory
    bindingBlock cellsBlock stack cellsOffset old next base binding destination oldSp cells header newSp increasing

end KProgFormal.ClightRefinement.X86RegisterWriteRspReleaseLoop
