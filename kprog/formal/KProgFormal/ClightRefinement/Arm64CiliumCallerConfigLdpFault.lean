import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpOverlap

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpFault
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)

private theorem temp_value (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (id : CC.Ident) (ty : CC.Ty) :
    CC.doEvalExpr ge e le m (.Etempvar id ty) = le.get id := rfl

private theorem pointer_value (e : CC.Env) (memory : CC.Mem) (table cell : CC.Block)
    (binding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (CC.Val.Vptr cell 0))
    (le : CC.TempEnv) (reg : le.get ___a64_l_reg__133 = some (CC.Val.Vlong 19)) :
    CC.doEvalExpr ge e le memory (.Ederef
  (.Ebinop .Oadd (.Evar ___a64_tag_cells (CC.tarray (CC.tptr CC.tuchar) 31))
    (.Ecast (.Etempvar ___a64_l_reg__133 CC.tulong) CC.tuchar) (CC.tptr (CC.tptr CC.tuchar))) (CC.tptr CC.tuchar)) = some (CC.Val.Vptr cell 0) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true,reg]
  change CC.Mem.load .Mint64 memory table 152 = _
  exact slot
private theorem tag_value (e : CC.Env) (memory : CC.Mem) (cell : CC.Block)
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (CC.Val.Vint 1))
    (le : CC.TempEnv) (read : le.get _t'13929 = some (CC.Val.Vptr cell 0)) :
    CC.doEvalExpr ge e le memory (.Ederef (.Etempvar _t'13929 (CC.tptr CC.tuchar)) CC.tuchar) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,read]
  exact stored
private theorem xdp_value (e : CC.Env) (memory : CC.Mem) (block : CC.Block)
    (binding : e.get ___a64_sim_is_xdp = some (block,CC.tuchar))
    (read : CC.Mem.load .Mint8unsigned memory block 0 = some (CC.Val.Vint 1)) (le : CC.TempEnv) :
    CC.doEvalExpr ge e le memory (.Evar ___a64_sim_is_xdp CC.tuchar) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,CC.lvalOfVar,binding,ite_true]
  exact read
private theorem reg_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    CC.doEvalExpr ge e le memory (.Ecast (.Econst_int (CC.Integers.Int.repr 19) CC.tuint) CC.tulong) = some (CC.Val.Vlong 19) := rfl
private theorem eq_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__133 = some (CC.Val.Vlong 19)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Oeq (.Etempvar ___a64_l_reg__133 CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 32) CC.tuint) CC.tint) = some (CC.Val.Vint 0) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem lt_value (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (read : le.get ___a64_l_reg__133 = some (CC.Val.Vlong 19)) :
    CC.doEvalExpr ge e le memory (.Ebinop .Olt (.Etempvar ___a64_l_reg__133 CC.tulong)
      (.Econst_int (CC.Integers.Int.repr 31) CC.tuint) CC.tint) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem cast_byte (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (CC.Val.Vint 1)) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id CC.tuchar) CC.tuint) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem cast_uint (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (CC.Val.Vint 1)) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id CC.tuint) CC.tuint) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem cast_tag (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (CC.Val.Vint 1)) :
    CC.doEvalExpr ge e le memory (.Ecast (.Etempvar id CC.tuint) CC.tuchar) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem tagExpr (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (tag : le.get ___a64_fault_tag__3 = some (CC.Val.Vint 1)) :
    CC.doEvalExpr ge e le m (.Etempvar ___a64_fault_tag__3 CC.tuchar) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,tag]
private theorem const_int (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (n : CC.Integers.Int) (ty : CC.Ty) :
    CC.doEvalExpr ge e le m (.Econst_int n ty) = some (CC.Val.Vint n) := rfl
private theorem neq4 (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (tag : le.get ___a64_fault_tag__3 = some (CC.Val.Vint 1)) :
    CC.doEvalExpr ge e le m (.Ecast (.Ebinop .One (.Etempvar ___a64_fault_tag__3 CC.tuchar) (.Econst_int (CC.Integers.Int.repr 4) CC.tuint) CC.tint) CC.tbool) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,tag]; rfl
private theorem neq7 (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (tag : le.get ___a64_fault_tag__3 = some (CC.Val.Vint 1)) :
    CC.doEvalExpr ge e le m (.Ecast (.Ebinop .One (.Etempvar ___a64_fault_tag__3 CC.tuchar) (.Econst_int (CC.Integers.Int.repr 7) CC.tuint) CC.tint) CC.tbool) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,tag]; rfl
private theorem eq1 (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (tag : le.get ___a64_fault_tag__3 = some (CC.Val.Vint 1)) :
    CC.doEvalExpr ge e le m (.Ecast (.Ebinop .Oeq (.Etempvar ___a64_fault_tag__3 CC.tuchar) (.Econst_int (CC.Integers.Int.repr 1) CC.tuint) CC.tint) CC.tbool) = some (CC.Val.Vint 1) := by
  simp only [CC.doEvalExpr,tag]; rfl
private theorem not_one (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (id : CC.Ident)
    (read : le.get id = some (CC.Val.Vint 1)) :
    CC.doEvalExpr ge e le m (.Ecast (.Eunop .Onotbool (.Etempvar id CC.tint) CC.tint) CC.tbool) = some (CC.Val.Vint 0) := by
  simp only [CC.doEvalExpr,read]; rfl
private theorem bools (memory : CC.Mem) :
    CC.Cop.boolVal (CC.Val.Vint 0) CC.tint memory = some false ∧
    CC.Cop.boolVal (CC.Val.Vint 1) CC.tint memory = some true ∧
    CC.Cop.boolVal (CC.Val.Vint 0) CC.tuchar memory = some false ∧
    CC.Cop.boolVal (CC.Val.Vint 1) CC.tuchar memory = some true := ⟨rfl,rfl,rfl,rfl⟩

/-- Register 19 (tag 1, ABI) under an XDP program reads its tag through the tag
table and sets the read-fault result to 0. -/
noncomputable def resultEnv (cell : CC.Block) (le : CC.TempEnv) : CC.TempEnv :=
  let a := le.set ___a64_fault_result__3 (.Vint (CC.Integers.Int.repr 0))
  let b := (a.set ___a64_l_reg__133 (.Vlong 19)).set _t'13929 (.Vptr cell 0)
  let c := ((b.set _t'13930 (.Vint 1)).set _t'934 (.Vint 1)).set _t'934 (.Vint 1)
  let d := (((c.set ___a64_fault_tag__3 (.Vint 1)).set _t'953 (.Vint 1)).set _t'954 (.Vint 1)).set _t'13924 (.Vint 1)
  let f := ((d.set _t'956 (.Vint (CC.Integers.Int.repr 1))).set _t'957 (.Vint 1)).set _t'955 (.Vint 0)
  f.set ___a64_pm_fault__1 (.Vint (CC.Integers.Int.repr 0))

theorem run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (table cell xdp : CC.Block) (k : CC.Cont)
    (tableBinding : e.get ___a64_tag_cells = some (table,CC.tarray (CC.tptr CC.tuchar) 31))
    (slot : CC.Mem.load .Mint64 memory table 152 = some (.Vptr cell 0))
    (tag : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint 1))
    (xdpBinding : e.get ___a64_sim_is_xdp = some (xdp,CC.tuchar))
    (xdpRead : CC.Mem.load .Mint8unsigned memory xdp 0 = some (.Vint 1))
    (load : le.get ___a64_pm_load__1 = some (.Vint (1#32))) :
    ∃ n, InternalRun ge n
      (.State procedure Arm64CiliumCallerConfigLdpOverlap.fault (.Kseq Arm64CiliumCallerConfigLdpOverlap.rest k) e le memory)
      (.State procedure Arm64CiliumCallerConfigLdpOverlap.rest k e (resultEnv cell le) memory) := by
  have eq6 (current : CC.TempEnv)
      (read : current.get ___a64_fault_tag__3 = some (CC.Val.Vint 1)) :
      CC.doEvalExpr ge e current memory
        (.Ebinop .Oeq (.Etempvar ___a64_fault_tag__3 CC.tuchar)
          (.Econst_int (CC.Integers.Int.repr 6) CC.tuint) CC.tint) = some (.Vint 0) := by
    simp only [CC.doEvalExpr,read]
    rfl
  apply Exists.intro
  run_tac do
    let mut done := false
    for _ in [:150] do
      if !done then
        try
          Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))
          done := true
        catch _ =>
          Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
          Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
          Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
          Lean.Elab.Tactic.evalTactic (← `(tactic|
            simp (config := {decide := true}) only [Arm64CiliumCallerConfigLdpOverlap.fault,s_trusted_arm64_arm64_sim_xdp_874,s_trusted_arm64_arm64_sim_xdp_877,
              s_trusted_arm64_arm64_sim_xdp_878,s_trusted_arm64_arm64_sim_xdp_879,
              CC.doStep,CC.typeof,$(Lean.mkIdent `eq6):term,const_int,neq4,neq7,eq1,not_one,reg_value,eq_value,lt_value,temp_value,cast_byte,cast_uint,cast_tag,tagExpr,
              $(Lean.mkIdent `load):term,
              (bools $(Lean.mkIdent `memory)).1,(bools $(Lean.mkIdent `memory)).2.1,(bools $(Lean.mkIdent `memory)).2.2.1,(bools $(Lean.mkIdent `memory)).2.2.2,
              pointer_value $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `table) $(Lean.mkIdent `cell) $(Lean.mkIdent `tableBinding) $(Lean.mkIdent `slot),
              tag_value $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `cell) $(Lean.mkIdent `tag),
              xdp_value $(Lean.mkIdent `e) $(Lean.mkIdent `memory) $(Lean.mkIdent `xdp) $(Lean.mkIdent `xdpBinding) $(Lean.mkIdent `xdpRead),
              CC.PTree.gss,CC.PTree.gso,ite_true,ite_false,Bool.false_eq_true] <;> rfl))
    unless done do throwError "read-fault statement did not reach rest"

theorem fault_value (cell : CC.Block) (le : CC.TempEnv) :
    (resultEnv cell le).get ___a64_pm_fault__1 = some (.Vint (CC.Integers.Int.repr 0)) := CC.PTree.gss _ _ _

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpFault
