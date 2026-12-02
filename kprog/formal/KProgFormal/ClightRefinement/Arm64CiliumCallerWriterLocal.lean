import KProgFormal.ClightRefinement.Arm64CiliumCallerWriterSource

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerWriter
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure ge allocation)

/-- Real full-caller metadata and allocator supply SP's original local block. -/
theorem sp_local (m : CC.Mem) :
    ∃ block, (allocation m).1.get ___a64_sp = some (block,CC.tlong) ∧
      CC.Mem.rangePerm (allocation m).2 block 0 8 .Cur .Freeable = true := by
  have nr := Arm64CiliumCallerLink.vars_norepet
  have member : (___a64_sp,CC.tlong) ∈ procedure.fn_vars := by
    run_tac do
      let info ← Lean.getConstInfo ``Arm64CiliumCallerUnit.f_trusted_arm64_arm64_sim_xdp
      let source := info.value!
      unless source.isAppOfArity ``CC.Function.mk 6 do throwError "actual caller function changed"
      let mut rows := source.getAppArgs[3]!
      let mut earlier : Array Lean.Expr := #[]
      let mut selected : Option Lean.Expr := none
      let target ← Lean.Meta.mkAppM ``Prod.mk #[Lean.mkConst ``Arm64CiliumCallerUnit.___a64_sp,Lean.mkConst ``CC.tlong]
      while selected.isNone do
        let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf rows)
        unless node.isAppOfArity ``List.cons 3 do throwError "actual SP declaration absent"
        let args := node.getAppArgs
        let pair ← Lean.Meta.withTransparency .all (Lean.Meta.whnf args[1]!)
        unless pair.isAppOfArity ``Prod.mk 4 do throwError "actual local declaration changed"
        if pair.getAppArgs[2]!.isConstOf ``Arm64CiliumCallerUnit.___a64_sp then
          let pairType ← Lean.Meta.inferType target
          selected := some (Lean.mkAppN (Lean.mkConst ``List.mem_cons_self [Lean.Level.zero])
            #[pairType,target,args[2]!])
        else
          earlier := earlier.push args[1]!
          rows := args[2]!
      let some initial := selected | throwError "actual SP declaration absent"
      let mut proof := initial
      for head in earlier.reverse do
        proof ← Lean.Meta.mkAppM ``List.mem_cons_of_mem #[head,proof]
      let goal ← Lean.Elab.Tactic.getMainGoal
      goal.assign proof
      Lean.Elab.Tactic.replaceMainGoal []
  obtain ⟨block,binding⟩ := allocated_local_binding (Arm64CiliumCallerLink.allocated m) nr member
  have resource := (allocated_local_storage (Arm64CiliumCallerLink.allocated m)).1 _ _ binding
  exact ⟨block,binding,resource.2.2⟩

/-- The same LR store preserves SP's successful read,derived from its allocated
permission. No SP value or successful-reader premise is supplied. -/
theorem sp_after_lr {m after : CC.Mem} (lr : Arm64CiliumCallerLink.LRLocal m)
    (stored : CC.Mem.store .Mint64 (allocation m).2 lr.block 0
      (.Vlong Arm64CiliumCallerLink.token) = some after) :
    ∃ block value, (allocation m).1.get ___a64_sp = some (block,CC.tlong) ∧
      CC.Mem.load .Mint64 after block 0 = some value := by
  obtain ⟨block,binding,live⟩ := sp_local m
  have range := CC.Mem.rangePerm_implies live
    (by decide : CC.permOrder .Freeable .Readable = true)
  have readable : CC.Mem.validAccess (allocation m).2 .Mint64 block 0 .Readable = true := by
    change (CC.Mem.rangePerm (allocation m).2 block 0 8 .Cur .Readable && true) = true
    rw [range]
    rfl
  obtain ⟨value,read⟩ : ∃ value,CC.Mem.load .Mint64 (allocation m).2 block 0 = some value := by
    simp only [CC.Mem.load,readable,ite_true]
    exact ⟨_,rfl⟩
  refine ⟨block,value,binding,?_⟩
  rw [Arm64CiliumCallerLink.preserves_other_locals lr stored ___a64_sp CC.tlong block
    binding (by decide +kernel) .Mint64 0]
  exact read

end KProgFormal.ClightRefinement.Arm64CiliumCallerWriter
