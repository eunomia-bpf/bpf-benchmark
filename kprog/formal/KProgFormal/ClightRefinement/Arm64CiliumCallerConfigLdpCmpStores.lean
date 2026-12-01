import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpFlags
import KProgFormal.ClightRefinement.Arm64CompareStores

set_option Elab.async false
set_option linter.unusedSimpArgs false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpStores
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpCmpFlags (stores)

private structure Parts where
  zS : CC.Stmt
  nS : CC.Stmt
  cS : CC.Stmt
  vS : CC.Stmt
  zE : CC.Expr
  nE : CC.Expr
  cE : CC.Expr
  vE : CC.Expr
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label28 flag stores changed"
      pure node.getAppArgs
    let s1 ← peel (← Lean.Elab.Term.elabTerm (← `(stores)) none) ``CC.Stmt.Ssequence 2
    let s2 ← peel s1[1]! ``CC.Stmt.Ssequence 2
    let s3 ← peel s2[1]! ``CC.Stmt.Ssequence 2
    let a1 ← peel s1[0]! ``CC.Stmt.Sassign 2
    let a2 ← peel s2[0]! ``CC.Stmt.Sassign 2
    let a3 ← peel s3[0]! ``CC.Stmt.Sassign 2
    let a4 ← peel s3[1]! ``CC.Stmt.Sassign 2
    Lean.Elab.Tactic.closeMainGoal `actual_cmp_stores_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[s1[0]!,s2[0]!,s3[0]!,s3[1]!,a1[1]!,a2[1]!,a3[1]!,a4[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_cmp_store_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def zS : CC.Stmt := by run_tac cache (← `(parts.zS))
noncomputable def nS : CC.Stmt := by run_tac cache (← `(parts.nS))
noncomputable def cS : CC.Stmt := by run_tac cache (← `(parts.cS))
noncomputable def vS : CC.Stmt := by run_tac cache (← `(parts.vS))
noncomputable def zE : CC.Expr := by run_tac cache (← `(parts.zE))
noncomputable def nE : CC.Expr := by run_tac cache (← `(parts.nE))
noncomputable def cE : CC.Expr := by run_tac cache (← `(parts.cE))
noncomputable def vE : CC.Expr := by run_tac cache (← `(parts.vE))

theorem source : stores = .Ssequence zS (.Ssequence nS (.Ssequence cS vS)) ∧
    zS = .Sassign (.Evar ___a64_z CC.tuchar) zE ∧ nS = .Sassign (.Evar ___a64_n CC.tuchar) nE ∧
    cS = .Sassign (.Evar ___a64_c CC.tuchar) cE ∧ vS = .Sassign (.Evar ___a64_v CC.tuchar) vE :=
  ⟨rfl,rfl,rfl,rfl,rfl⟩

open Arm64CiliumCallerConfigLdpAddCalls (seq_run)
open Arm64Compare.Stores (condition value)

/-- The captured arithmetic operands consumed by the four flag stores. -/
def operands (le : CC.TempEnv) (lhs rhs result sign : BitVec 64) : Prop :=
  le.get ___kprog_a64_sub_lhs = some (.Vlong lhs) ∧
  le.get ___kprog_a64_sub_rhs = some (.Vlong rhs) ∧
  le.get ___kprog_a64_sub_res = some (.Vlong result) ∧
  le.get ___kprog_a64_sub_sign = some (.Vlong sign)

private theorem flag_cast (b : Bool) (m : CC.Mem) :
    CC.Cop.semCast (CC.Val.ofBool b) CC.tint CC.tuchar m = some (CC.Val.ofBool b) := by
  cases b <;> rfl

theorem assign_byte (e : CC.Env) (le : CC.TempEnv) (m after : CC.Mem) (k : CC.Cont) (id : CC.Ident)
    (b : CC.Block) (expr : CC.Expr) (v : CC.Val)
    (binding : e.get id = some (b,CC.tuchar))
    (evaluated : CC.doEvalExpr ge e le m expr = some v)
    (typed : CC.typeof expr = CC.tint)
    (cast : CC.Cop.semCast v CC.tint CC.tuchar m = some v)
    (stored : CC.Mem.store .Mint8unsigned m b 0 v = some after) :
    InternalRun ge 1 (.State procedure (.Sassign (.Evar id CC.tuchar) expr) k e le m)
      (.State procedure .Sskip k e le after) := by
  have tl : CC.typeof (CC.Expr.Evar id CC.tuchar) = CC.tuchar := rfl
  have assigned : CC.doAssignLoc ge.genv_cenv CC.tuchar m b CC.Integers.Ptrofs.zero .Full v = some after := by
    simp only [CC.doAssignLoc,CC.accessMode,CC.tuchar,CC.Mem.storev]
    exact stored
  exact .step trivial (CC.doStep_sound _ _ _ _ (by
    simp only [CC.doStep,CC.doEvalLvalue,CC.lvalOfVar,binding,evaluated,typed,cast,tl,assigned,ite_true]
    )) (.refl _)

theorem zE_eval (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (lhs rhs result sign : BitVec 64)
    (inputs : operands le lhs rhs result sign) :
    CC.doEvalExpr ge e le m zE = some (value lhs rhs result sign 0) := by
  obtain ⟨hl,hr,hs,hn⟩ := inputs
  simp only [zE,CC.doEvalExpr,hl,hr,hs,hn,CC.typeof]
  rfl
theorem nE_eval (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (lhs rhs result sign : BitVec 64)
    (inputs : operands le lhs rhs result sign) :
    CC.doEvalExpr ge e le m nE = some (value lhs rhs result sign 1) := by
  obtain ⟨hl,hr,hs,hn⟩ := inputs
  simp only [nE,CC.doEvalExpr,hl,hr,hs,hn,CC.typeof]
  rfl
theorem cE_eval (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (lhs rhs result sign : BitVec 64)
    (inputs : operands le lhs rhs result sign) :
    CC.doEvalExpr ge e le m cE = some (value lhs rhs result sign 2) := by
  obtain ⟨hl,hr,hs,hn⟩ := inputs
  simp only [cE,CC.doEvalExpr,hl,hr,hs,hn,CC.typeof]
  rfl
theorem vE_eval (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (lhs rhs result sign : BitVec 64)
    (inputs : operands le lhs rhs result sign) :
    CC.doEvalExpr ge e le m vE = some (value lhs rhs result sign 3) := by
  obtain ⟨hl,hr,hs,hn⟩ := inputs
  simp only [vE,CC.doEvalExpr,hl,hr,hs,hn,CC.typeof]
  rfl

/-- The four byte stores of the flags Z, N, C, V in the order of the original statement. -/
structure FlagStores (m : CC.Mem) (bz bn bc bv : CC.Block) (zv nv cv vv : CC.Val) where
  m1 : CC.Mem
  m2 : CC.Mem
  m3 : CC.Mem
  after : CC.Mem
  z : CC.Mem.store .Mint8unsigned m bz 0 zv = some m1
  n : CC.Mem.store .Mint8unsigned m1 bn 0 nv = some m2
  c : CC.Mem.store .Mint8unsigned m2 bc 0 cv = some m3
  v : CC.Mem.store .Mint8unsigned m3 bv 0 vv = some after

theorem flag_stores {m : CC.Mem} {bz bn bc bv : CC.Block} {zv nv cv vv : CC.Val}
    (rz : CC.Mem.validAccess m .Mint8unsigned bz 0 .Writable = true)
    (rn : CC.Mem.validAccess m .Mint8unsigned bn 0 .Writable = true)
    (rc : CC.Mem.validAccess m .Mint8unsigned bc 0 .Writable = true)
    (rv : CC.Mem.validAccess m .Mint8unsigned bv 0 .Writable = true) :
    Nonempty (FlagStores m bz bn bc bv zv nv cv vv) := by
  obtain ⟨m1,z⟩ : ∃ m1,CC.Mem.store .Mint8unsigned m bz 0 zv = some m1 := by
    simp only [CC.Mem.store,rz,ite_true]
    exact ⟨_,rfl⟩
  have rn1 : CC.Mem.validAccess m1 .Mint8unsigned bn 0 .Writable = true :=
    (CC.Mem.validAccess_store_eq z .Mint8unsigned bn 0 .Writable).trans rn
  obtain ⟨m2,n⟩ : ∃ m2,CC.Mem.store .Mint8unsigned m1 bn 0 nv = some m2 := by
    simp only [CC.Mem.store,rn1,ite_true]
    exact ⟨_,rfl⟩
  have rc2 : CC.Mem.validAccess m2 .Mint8unsigned bc 0 .Writable = true :=
    (CC.Mem.validAccess_store_eq n .Mint8unsigned bc 0 .Writable).trans
      ((CC.Mem.validAccess_store_eq z .Mint8unsigned bc 0 .Writable).trans rc)
  obtain ⟨m3,c⟩ : ∃ m3,CC.Mem.store .Mint8unsigned m2 bc 0 cv = some m3 := by
    simp only [CC.Mem.store,rc2,ite_true]
    exact ⟨_,rfl⟩
  have rv3 : CC.Mem.validAccess m3 .Mint8unsigned bv 0 .Writable = true :=
    (CC.Mem.validAccess_store_eq c .Mint8unsigned bv 0 .Writable).trans
      ((CC.Mem.validAccess_store_eq n .Mint8unsigned bv 0 .Writable).trans
        ((CC.Mem.validAccess_store_eq z .Mint8unsigned bv 0 .Writable).trans rv))
  obtain ⟨m4,v⟩ : ∃ m4,CC.Mem.store .Mint8unsigned m3 bv 0 vv = some m4 := by
    simp only [CC.Mem.store,rv3,ite_true]
    exact ⟨_,rfl⟩
  exact ⟨⟨m1,m2,m3,m4,z,n,c,v⟩⟩

/-- The four original flag stores of the compare: each evaluates its source expression from the
captured operands and stores the flag byte into its local variable block. -/
theorem stores_run (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (bz bn bc bv : CC.Block)
    (lhs rhs result sign : BitVec 64)
    (zBinding : e.get ___a64_z = some (bz,CC.tuchar)) (nBinding : e.get ___a64_n = some (bn,CC.tuchar))
    (cBinding : e.get ___a64_c = some (bc,CC.tuchar)) (vBinding : e.get ___a64_v = some (bv,CC.tuchar))
    (inputs : operands le lhs rhs result sign)
    (S : FlagStores m bz bn bc bv (value lhs rhs result sign 0) (value lhs rhs result sign 1)
      (value lhs rhs result sign 2) (value lhs rhs result sign 3)) :
    ∃ n, InternalRun ge n (.State procedure stores k e le m) (.State procedure .Sskip k e le S.after) := by
  let R3 : CC.Stmt := .Ssequence cS vS
  let R2 : CC.Stmt := .Ssequence nS R3
  have flagCast : ∀ i : Fin 4, CC.Cop.semCast (value lhs rhs result sign i) CC.tint CC.tuchar m =
      some (value lhs rhs result sign i) := fun i => flag_cast _ m
  have zr : ∃ n, InternalRun ge n (.State procedure zS (.Kseq R2 k) e le m)
      (.State procedure .Sskip (.Kseq R2 k) e le S.m1) := by
    rw [source.2.1]
    exact ⟨_,assign_byte e le m S.m1 _ ___a64_z bz zE _ zBinding (zE_eval e le m lhs rhs result sign inputs) rfl
      (flagCast 0) S.z⟩
  have nr : ∃ n, InternalRun ge n (.State procedure nS (.Kseq R3 k) e le S.m1)
      (.State procedure .Sskip (.Kseq R3 k) e le S.m2) := by
    rw [source.2.2.1]
    exact ⟨_,assign_byte e le S.m1 S.m2 _ ___a64_n bn nE _ nBinding (nE_eval e le S.m1 lhs rhs result sign inputs) rfl
      (flag_cast _ S.m1) S.n⟩
  have cr : ∃ n, InternalRun ge n (.State procedure cS (.Kseq vS k) e le S.m2)
      (.State procedure .Sskip (.Kseq vS k) e le S.m3) := by
    rw [source.2.2.2.1]
    exact ⟨_,assign_byte e le S.m2 S.m3 _ ___a64_c bc cE _ cBinding (cE_eval e le S.m2 lhs rhs result sign inputs) rfl
      (flag_cast _ S.m2) S.c⟩
  have vr : ∃ n, InternalRun ge n (.State procedure vS k e le S.m3) (.State procedure .Sskip k e le S.after) := by
    rw [source.2.2.2.2]
    exact ⟨_,assign_byte e le S.m3 S.after _ ___a64_v bv vE _ vBinding (vE_eval e le S.m3 lhs rhs result sign inputs) rfl
      (flag_cast _ S.m3) S.v⟩
  obtain ⟨n1,zr⟩ := zr
  obtain ⟨n2,nr⟩ := nr
  obtain ⟨n3,cr⟩ := cr
  obtain ⟨n4,vr⟩ := vr
  rw [source.1]
  exact ⟨_,(seq_run zr).trans ((seq_run nr).trans ((seq_run cr).trans vr))⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpCmpStores
