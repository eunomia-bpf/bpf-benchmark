import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSecondHead
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigByteDataPointer

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSecondXdpPointer
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpComponent
open Arm64CiliumCallerConfigLdpSecondHead (xdp)

private structure Parts where
  ptrLoop : CC.Stmt
  afterPtr : CC.Stmt
  offSets : CC.Stmt
  afterOff : CC.Stmt
  ctxSet : CC.Stmt
  afterCtx : CC.Stmt
  guards : CC.Stmt
  finalIf : CC.Stmt
  memSet : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label20 XDP access changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(xdp)) none
    let a ← peel original ``CC.Stmt.Ssequence 2
    let b ← peel a[1]! ``CC.Stmt.Ssequence 2
    let c ← peel b[1]! ``CC.Stmt.Ssequence 2
    let d ← peel c[1]! ``CC.Stmt.Ssequence 2
    let g ← peel d[0]! ``CC.Stmt.Ssequence 2
    Lean.Elab.Tactic.closeMainGoal `actual_ldp_xdp_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[a[0]!,a[1]!,b[0]!,b[1]!,c[0]!,c[1]!,g[0]!,g[1]!,d[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_ldp_xdp_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def ptrLoop : CC.Stmt := by run_tac cache (← `(parts.ptrLoop))
noncomputable def afterPtr : CC.Stmt := by run_tac cache (← `(parts.afterPtr))
noncomputable def offSets : CC.Stmt := by run_tac cache (← `(parts.offSets))
noncomputable def afterOff : CC.Stmt := by run_tac cache (← `(parts.afterOff))
noncomputable def ctxSet : CC.Stmt := by run_tac cache (← `(parts.ctxSet))
noncomputable def afterCtx : CC.Stmt := by run_tac cache (← `(parts.afterCtx))
noncomputable def guards : CC.Stmt := by run_tac cache (← `(parts.guards))
noncomputable def finalIf : CC.Stmt := by run_tac cache (← `(parts.finalIf))
noncomputable def memSet : CC.Stmt := by run_tac cache (← `(parts.memSet))

theorem source : xdp = .Ssequence ptrLoop afterPtr ∧ afterPtr = .Ssequence offSets afterOff ∧
    afterOff = .Ssequence ctxSet afterCtx ∧ afterCtx = .Ssequence (.Ssequence guards finalIf) memSet := ⟨rfl,rfl,rfl,rfl⟩

private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 19) CC.tuint) CC.tulong) = some (CC.Val.Vlong 19) := rfl
private theorem eq32 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__153 = some (CC.Val.Vlong 19)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar ___a64_l_reg__153 CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint) = some (CC.Val.Vint 0) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem lt31 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__153 = some (CC.Val.Vlong 19)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Olt (.Etempvar ___a64_l_reg__153 CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 31) CC.tuint) CC.tint) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem cell_value (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_cells = some (table,CC.tarray (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (CC.Val.Vptr cell 0))
    (le : CC.TempEnv) (reg : le.get ___a64_l_reg__153 = some (CC.Val.Vlong 19)) :
    CC.doEvalExpr ge e le memory (.Ederef
  (.Ebinop .Oadd (.Evar ___a64_cells (CC.tarray (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (.Ecast (.Etempvar ___a64_l_reg__153 CC.tulong) CC.tuchar)
    (CC.tptr (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr))))
  (CC.tptr (CC.Ty.Tunion _arm64_sim_gpr CC.noattr))) = some (CC.Val.Vptr cell 0) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,reg]
  change CC.Mem.load .Mint64 memory table 152 = _
  exact slot
private noncomputable def cellComposite : CC.Composite := by
  run_tac do
    let term ← Lean.Elab.Term.elabTerm (← `(Arm64CiliumCallerMOVReaders.layout.cell)) none
    let type ← Lean.Meta.inferType term
    let rhs := type.getAppArgs[2]!
    unless rhs.isAppOfArity ``Option.some 2 do throwError "actual current reader cell layout absent"
    Lean.Elab.Tactic.closeMainGoal `actual_ldp_pointer_cell rhs.getAppArgs[1]!
private theorem cell_lookup : ge.genv_cenv.get _arm64_sim_gpr = some cellComposite :=
  Arm64CiliumCallerMOVReaders.layout.cell
private theorem pointer_layout : CC.unionFieldOffset ge.genv_cenv _ptr cellComposite.co_members = .OK (0,.Full) := by decide +kernel
private theorem ptr_value (e : CC.Env) (memory : CC.Mem) (cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs)
    (stored : CC.Mem.load .Mint64 memory cell 0 = some (.Vptr ctx ofs))
    (le : CC.TempEnv) (read : le.get _t'13841 = some (.Vptr cell 0)) :
    CC.doEvalExpr ge e le memory (.Efield (.Ederef (.Etempvar _t'13841 (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)))
      (.Tunion _arm64_sim_gpr CC.noattr)) _ptr (CC.tptr CC.tvoid)) = some (.Vptr ctx ofs) := by
  simp only [CC.doEvalExpr,read,CC.doDerefLoc,CC.accessMode,CC.typeof,CC.lvalOfField,cell_lookup,pointer_layout]
  change CC.Mem.load .Mint64 memory cell 0 = _
  exact stored
private theorem cast_pointer (id : CC.Ident) (b : CC.Block) (o : CC.Integers.Ptrofs) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get id = some (.Vptr b o)) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id (CC.tptr CC.tvoid)) (CC.tptr CC.tvoid)) =
      some (.Vptr b o) := by simp only [CC.doEvalExpr,read]; rfl

/-- The temporaries the first read's pointer fetch (register 19) sets. -/
noncomputable def pointerEnv (le : CC.TempEnv) (cell ctx : CC.Block) (ofs : CC.Integers.Ptrofs) : CC.TempEnv :=
  (((((le.set ___a64_l_reg__153 (.Vlong 19)).set _t'13841 (.Vptr cell 0)).set _t'13842 (.Vptr ctx ofs)).set _t'1036 (.Vptr ctx ofs)).set
    _t'1036 (.Vptr ctx ofs)).set ___a64_xdp_pointer__5 (.Vptr ctx ofs)

/-- X19 holds the context pointer: its cell value (register 19 of the cell
table) becomes the XDP pointer of the first read. -/
theorem pointer_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (table cell ctx : CC.Block)
    (ofs : CC.Integers.Ptrofs) (k : CC.Cont)
    (tableBinding : e.get ___a64_cells = some (table,CC.tarray (CC.tptr (.Tunion _arm64_sim_gpr CC.noattr)) 31))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (.Vptr cell 0))
    (stored : CC.Mem.load .Mint64 memory cell 0 = some (.Vptr ctx ofs)) :
    ∃ n, InternalRun ge n (.State procedure ptrLoop (.Kseq afterPtr k) e le memory)
      (.State procedure .Sskip (.Kseq afterPtr k) e (pointerEnv le cell ctx ofs) memory) := by
  ldp_walk [] [CC.PTree.gss,reg_value,eq32 e,lt31 e,cell_value e memory table cell tableBinding slot,
      ptr_value e memory cell ctx ofs stored,cast_pointer] []

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpSecondXdpPointer
