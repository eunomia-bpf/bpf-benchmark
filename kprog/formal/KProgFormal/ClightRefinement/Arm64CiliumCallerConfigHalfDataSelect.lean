import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfReadHead

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfDataSelect
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfPre
open Arm64CiliumCallerConfigHalfCopy (procedure)

variable (world : CC.CGenv)

noncomputable def readTail : CC.Stmt :=
  .Ssequence (.Ssequence Arm64CiliumCallerConfigHalfReadHead.prep
    Arm64CiliumCallerConfigHalfReadHead.route) Arm64CiliumCallerConfigHalfReadHead.setValue

private structure Parts where
  dispatch : CC.Stmt
  xdpGuard : CC.Stmt
  xdpCold : CC.Stmt
  abiGuard : CC.Stmt
  abiCold : CC.Stmt
  body : CC.Stmt
  setMemory : CC.Stmt
  fallback : CC.Stmt
  tail : CC.Stmt
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual current memory read dispatch changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(readTail)) none
    let source ← peel original ``CC.Stmt.Ssequence 2
    let dispatch ← peel source[0]! ``CC.Stmt.Ssequence 2
    let xdp ← peel dispatch[1]! ``CC.Stmt.Sifthenelse 3
    let next ← peel xdp[2]! ``CC.Stmt.Ssequence 2
    let abi ← peel next[1]! ``CC.Stmt.Sifthenelse 3
    let data ← peel abi[2]! ``CC.Stmt.Ssequence 2
    let loop ← peel data[1]! ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let rest ← peel body[1]! ``CC.Stmt.Ssequence 2
    let first ← peel rest[0]! ``CC.Stmt.Ssequence 2
    let choice1 ← peel first[1]! ``CC.Stmt.Sifthenelse 3
    let second ← peel choice1[2]! ``CC.Stmt.Ssequence 2
    let choice2 ← peel second[1]! ``CC.Stmt.Sifthenelse 3
    let third ← peel choice2[2]! ``CC.Stmt.Ssequence 2
    let choice3 ← peel third[1]! ``CC.Stmt.Sifthenelse 3
    Lean.Elab.Tactic.closeMainGoal `actual_memory_read_dispatch_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[source[0]!,dispatch[0]!,xdp[1]!,next[0]!,abi[1]!,loop[0]!,rest[1]!,choice3[2]!,source[1]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_memory_read_dispatch_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
private noncomputable def dispatch : CC.Stmt := by run_tac cache (← `(parts.dispatch))
private noncomputable def xdpGuard : CC.Stmt := by run_tac cache (← `(parts.xdpGuard))
private noncomputable def xdpCold : CC.Stmt := by run_tac cache (← `(parts.xdpCold))
private noncomputable def abiGuard : CC.Stmt := by run_tac cache (← `(parts.abiGuard))
private noncomputable def abiCold : CC.Stmt := by run_tac cache (← `(parts.abiCold))
private noncomputable def body : CC.Stmt := by run_tac cache (← `(parts.body))
private noncomputable def setMemory : CC.Stmt := by run_tac cache (← `(parts.setMemory))
noncomputable def fallback : CC.Stmt := by run_tac cache (← `(parts.fallback))
noncomputable def tail : CC.Stmt := by run_tac cache (← `(parts.tail))

/-- Keep both real context branches and all original switch cases in the source. -/
theorem source : readTail = .Ssequence dispatch tail ∧
    dispatch = .Ssequence xdpGuard
      (.Sifthenelse (.Etempvar _t'1468 CC.tint) xdpCold
        (.Ssequence abiGuard (.Sifthenelse (.Etempvar _t'1467 CC.tint) abiCold
          (.Ssequence Arm64CiliumCallerConfigHalfReadHead.srcLoop (.Sloop body .Sbreak))))) := ⟨rfl,rfl⟩
noncomputable def continuation (k : CC.Cont) : CC.Cont :=
  .Kseq setMemory (.Kloop1 body .Sbreak (.Kseq tail k))
private noncomputable def afterXDP (le : CC.TempEnv) (xdp : BitVec 8) : CC.TempEnv :=
  (le.set _t'13689 (.Vint (xdp.setWidth 32))).set _t'1468 (.Vint (0#32))
noncomputable def resultEnv (le : CC.TempEnv) (xdp abi : BitVec 8) : CC.TempEnv :=
  let guarded := ((afterXDP le xdp).set _t'13681 (.Vint (abi.setWidth 32))).set _t'1467 (.Vint 0)
  let selected := Arm64CiliumCallerConfigHalfReadHead.srcEnv guarded
  let tagged := selected.set ___a64_mrd_tag__6 (.Vint 2)
  let numeric := (tagged.set _t'1466 (.Vint 0)).set _t'1466 (.Vint 0)
  (((numeric.set _t'1464 (.Vint 0)).set _t'1465 (.Vint 0)).set _t'1462 (.Vint 0)).set _t'1463 (.Vint 0)

private theorem byte_read (e : CC.Env) (memory : CC.Mem) (block : CC.Block) (id : CC.Ident) (value : BitVec 8)
    (binding : e.get id = some (block,CC.tuchar))
    (stored : CC.Mem.load .Mint8unsigned memory block 0 = some (.Vint (value.setWidth 32))) (le : CC.TempEnv) :
    CC.doEvalExpr world e le memory (.Evar id CC.tuchar) = some (.Vint (value.setWidth 32)) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true]
  exact stored
private theorem byte_bool (memory : CC.Mem) : ∀ value : BitVec 8,
    CC.Cop.boolVal (.Vint (value.setWidth 32)) CC.tuchar memory = some (value != (0#8)) := by
  change ∀ value : BitVec 8, some (!(value.setWidth 32 == (0#32))) = some (value != (0#8))
  decide +kernel
private theorem abi_values (memory : CC.Mem) : ∀ value : BitVec 8,
    CC.Cop.semBinaryOperation world.genv_cenv .Oeq (.Vint (value.setWidth 32)) CC.tuchar
      (.Vint (CC.Integers.Int.repr 1)) CC.tuint memory =
      some (.Vint (if value == (1#8) then 1 else (0#32))) := by
  change ∀ value : BitVec 8, some (CC.Val.ofBool (value.setWidth 32 == (1#32))) =
    some (CC.Val.Vint (if value == (1#8) then 1 else (0#32)))
  decide +kernel
private theorem abi_compare (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (value : BitVec 8)
    (read : le.get _t'13681 = some (.Vint (value.setWidth 32))) :
    CC.doEvalExpr world e le memory (.Ebinop .Oeq (.Etempvar _t'13681 CC.tuchar)
      (.Econst_int (CC.Integers.Int.repr 1) CC.tuint) CC.tint) =
      some (.Vint (if value == (1#8) then 1 else (0#32))) := by
  simp only [CC.doEvalExpr,read,CC.typeof]
  exact abi_values world memory value
private theorem tag_eq1 (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_memory_tag__6 = some (.Vint 2)) :
    CC.doEvalExpr world e le memory (.Ecast (.Ebinop .Oeq (.Etempvar ___a64_memory_tag__6 CC.tuchar)
      (.Econst_int (CC.Integers.Int.repr 1) CC.tuint) CC.tint) CC.tbool) = some (.Vint (0#32)) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem literal_zero : CC.Integers.Int.repr 0 = (0#32) := rfl
private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident) (ty : CC.Ty) :
    CC.doEvalExpr world e le memory (.Etempvar id ty) = le.get id := rfl
private theorem bool_int (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (0#32)) CC.tint memory = some false ∧
    CC.Cop.boolVal (.Vint 1) CC.tint memory = some true := ⟨rfl,rfl⟩
private theorem bool_literal (memory : CC.Mem) :
    CC.Cop.boolVal (.Vint (CC.Integers.Int.repr 0)) CC.tint memory = some false := rfl

/-- Interpret the ORIGINAL XDP and ABI dispatch for every defined runtime byte.
Tag2 excludes both context paths through the actual guards, independently of the
bytes' values; the actual tag tests choose the packet byte reader. The post-provider heap
supplies the actual reads and remains the reached heap throughout this prefix. -/
theorem execute (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (xdpBlock abiBlock : CC.Block) (xdp abi : BitVec 8)
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdpBlock,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned memory xdpBlock 0 = some (.Vint (xdp.setWidth 32)))
    (abiBinding : e.get ___a64_sim_abi_kind = some (abiBlock,CC.tuchar))
    (abiRead : CC.Mem.load .Mint8unsigned memory abiBlock 0 = some (.Vint (abi.setWidth 32)))
    (tag : le.get ___a64_memory_tag__6 = some (.Vint 2))
    (selected : le.get ___a64_memory_source__6 = some (.Vint 3)) :
    ∃ n, InternalRun world n (.State procedure readTail k e le memory)
      (.State procedure fallback (continuation k) e (resultEnv le xdp abi) memory) := by
  have abiEvaluation := abi_compare world e ((afterXDP le xdp).set _t'13681 (.Vint (abi.setWidth 32))) memory abi (CC.PTree.gss _ _ _)
  simp only [afterXDP] at abiEvaluation
  have tagXdpRead : (le.set _t'13689 (.Vint (xdp.setWidth 32))).get ___a64_memory_tag__6 = some (.Vint 2) :=
    (CC.PTree.gso _ _ _ _ (by decide +kernel : _t'13689 ≠ ___a64_memory_tag__6)).trans tag
  have tagAbiRead : ((afterXDP le xdp).set _t'13681 (.Vint (abi.setWidth 32))).get ___a64_memory_tag__6 = some (.Vint 2) := by
    simp (disch := decide +kernel) only [afterXDP,CC.PTree.gso]
    exact tag
  have tagXdpEvaluation := tag_eq1 world e (le.set _t'13689 (.Vint (xdp.setWidth 32))) memory tagXdpRead
  have tagAbiEvaluation := tag_eq1 world e ((afterXDP le xdp).set _t'13681 (.Vint (abi.setWidth 32))) memory tagAbiRead
  simp only [afterXDP] at tagAbiEvaluation
  cases xdpCase : (xdp != (0#8)) <;> cases abiCase : (abi == (1#8))
  all_goals
    half_walk
      [readTail,dispatch,xdpGuard,abiGuard,Arm64CiliumCallerConfigHalfReadHead.srcLoop]
      [temp_value,literal_zero,CC.typeof,CC.PTree.gss,CC.PTree.gso,
       (bool_int memory).1,(bool_int memory).2,bool_literal,
       byte_read world e memory xdpBlock ___a64_sim_is_xdp xdp xdpBinding xdpRead,
       byte_read world e memory abiBlock ___a64_sim_abi_kind abi abiBinding abiRead,
       byte_bool memory xdp,abiEvaluation,tagXdpEvaluation,tagAbiEvaluation]
      [tag,selected,xdpCase,abiCase]

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfDataSelect
