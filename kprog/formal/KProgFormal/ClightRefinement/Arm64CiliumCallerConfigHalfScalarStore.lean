import Lean
import KProgFormal.Clight.Arm64Program
import KProgFormal.ClightRefinement.InternalExecution

set_option Elab.async false
set_option linter.unusedSimpArgs false

noncomputable section

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfScalarStore

open Arm64Program
def tableCellType (tags : Bool) : CC.Ty :=
  if tags then CC.tuchar else .Tunion _arm64_sim_gpr CC.noattr

def procedure : CC.Function := Arm64Program.f_kprog_arm64_program_write

private structure Pieces where
  eager : CC.Stmt
  regSet : CC.Stmt
  masked : CC.Stmt
  spTest : CC.Expr
  spAlternative : CC.Stmt
  ordinary : CC.Stmt
  releaseTest : CC.Expr
  releaseAlternative : CC.Stmt

private def pieces : Pieces := by
  run_tac do
    let mut root ← Lean.Elab.Term.elabTerm (← `(procedure.fn_body)) none
    root ← Lean.Meta.withTransparency .all (Lean.Meta.whnf root)
    unless root.isAppOfArity ``CC.Stmt.Sloop 2 do throwError "scalar writer loop changed"
    let mut rest := root.getAppArgs[0]!
    let mut prefixStmts : Array Lean.Expr := #[]
    for _ in [:3] do
      rest ← Lean.Meta.withTransparency .all (Lean.Meta.whnf rest)
      unless rest.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "scalar writer prefix changed"
      prefixStmts := prefixStmts.push rest.getAppArgs[0]!
      rest := rest.getAppArgs[1]!
    rest ← Lean.Meta.withTransparency .all (Lean.Meta.whnf rest)
    unless rest.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "scalar writer tail changed"
    let destination ← Lean.Meta.withTransparency .all (Lean.Meta.whnf rest.getAppArgs[0]!)
    let release ← Lean.Meta.withTransparency .all (Lean.Meta.whnf rest.getAppArgs[1]!)
    unless destination.isAppOfArity ``CC.Stmt.Sifthenelse 3 && release.isAppOfArity ``CC.Stmt.Sifthenelse 3 do
      throwError "scalar writer destination/release tests changed"
    let result ← Lean.Meta.mkAppM ``Pieces.mk #[prefixStmts[0]!, prefixStmts[1]!, prefixStmts[2]!,
      destination.getAppArgs[0]!, destination.getAppArgs[1]!, destination.getAppArgs[2]!,
      release.getAppArgs[0]!, release.getAppArgs[1]!]
    Lean.Elab.Tactic.closeMainGoal `actual_scalar_writer_parts result

/-- Cache only actual source components; the equation below checks their assembly. -/
private def cachePart (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  let actual ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
  Lean.Elab.Tactic.closeMainGoal `actual_writer_part actual

private def eager : CC.Stmt := by
  run_tac cachePart (← `(pieces.eager))
private def regSet : CC.Stmt := by
  run_tac cachePart (← `(pieces.regSet))
private def masked : CC.Stmt := by
  run_tac cachePart (← `(pieces.masked))
private def spTest : CC.Expr := by
  run_tac cachePart (← `(pieces.spTest))
private def spAlternative : CC.Stmt := by
  run_tac cachePart (← `(pieces.spAlternative))
private def ordinary : CC.Stmt := by
  run_tac cachePart (← `(pieces.ordinary))
private def releaseTest : CC.Expr := by
  run_tac cachePart (← `(pieces.releaseTest))
private def releaseAlternative : CC.Stmt := by
  run_tac cachePart (← `(pieces.releaseAlternative))
private def body : CC.Stmt := .Ssequence eager (.Ssequence regSet (.Ssequence masked
  (.Ssequence (.Sifthenelse spTest spAlternative ordinary)
    (.Sifthenelse releaseTest releaseAlternative .Sskip))))
private theorem body_eq : procedure.fn_body = .Sloop body .Sbreak := rfl

noncomputable def cellComposite : CC.Composite := by
  run_tac do
    let term ← Lean.Elab.Term.elabTerm (← `(Arm64Program.prog.prog_comp_env.get _arm64_sim_gpr)) none
    let rhs ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
    unless rhs.isAppOfArity ``Option.some 2 do throwError "actual support-unit cell layout absent"
    Lean.Elab.Tactic.closeMainGoal `actual_half_scalar_cell rhs.getAppArgs[1]!

noncomputable def entryComposite : CC.Composite := by
  run_tac do
    let term ← Lean.Elab.Term.elabTerm (← `(Arm64Program.prog.prog_comp_env.get _kprog_arm64_entry)) none
    let rhs ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
    unless rhs.isAppOfArity ``Option.some 2 do throwError "actual support-unit entry layout absent"
    Lean.Elab.Tactic.closeMainGoal `actual_half_scalar_entry rhs.getAppArgs[1]!

structure Layout (world : CC.CGenv) : Prop where
  entry : world.genv_cenv.get _kprog_arm64_entry = some entryComposite
  cell : world.genv_cenv.get _arm64_sim_gpr = some cellComposite

theorem source_layout : Layout Arm64Program.prog.globalenv := ⟨rfl,rfl⟩

variable (world : CC.CGenv)

private def offsetProof : Lean.Elab.Tactic.TacticM Unit := do
  let goal ← Lean.Elab.Tactic.getMainGoal
  let target ← Lean.Meta.whnfR (← Lean.instantiateMVars (← goal.getType))
  goal.assign (← Lean.Meta.mkEqRefl target.getAppArgs[2]!)
  Lean.Elab.Tactic.replaceMainGoal []

private theorem sp_offset : CC.fieldOffset world.genv_cenv _sp entryComposite.co_members = .OK (40,.Full) := by run_tac offsetProof
private theorem cells_offset : CC.fieldOffset world.genv_cenv _cells entryComposite.co_members = .OK (0,.Full) := by run_tac offsetProof
private theorem tags_offset : CC.fieldOffset world.genv_cenv _tag_cells entryComposite.co_members = .OK (8,.Full) := by run_tac offsetProof
private theorem payload_offset : CC.unionFieldOffset world.genv_cenv _x
    cellComposite.co_members = .OK (0,.Full) := by run_tac offsetProof

private theorem pointer_size (t : CC.Ty) : CC.sizeof world.genv_cenv (CC.tptr t) = 8 := rfl

private theorem names : CC.listNorepet (CC.varNames procedure.fn_vars) ∧
    CC.listNorepet (CC.varNames procedure.fn_params) ∧
    CC.listDisjoint (CC.varNames procedure.fn_params) (CC.varNames procedure.fn_temps) := by decide +kernel
private theorem vars : procedure.fn_vars = [] := rfl
private theorem params : procedure.fn_params =
    [(Arm64Program._entry, CC.tptr (.Tstruct Arm64Program._kprog_arm64_entry CC.noattr)),
     (Arm64Program._reg, CC.tulong), (Arm64Program._value, CC.tulong), (Arm64Program._width, CC.tuchar)] := rfl
private theorem result_type : procedure.fn_return = CC.tvoid := rfl

private theorem slot_unsigned : ∀ i : Fin 31,
    CC.Integers.Ptrofs.unsigned (CC.Integers.Ptrofs.repr (8 * (i.val : Int))) =
      8 * (i.val : Int) := by decide +kernel

private theorem guard_data : ∀ i : Fin 31,
    CC.Cop.semCmp .Ceq (.Vlong (BitVec.ofNat 64 i.val)) CC.tulong (.Vint (CC.Integers.Int.repr 32)) CC.tuint CC.Mem.empty = some (.Vint 0) ∧
    CC.Cop.semCmp .Clt (.Vlong (BitVec.ofNat 64 i.val)) CC.tulong (.Vint (CC.Integers.Int.repr 31)) CC.tuint CC.Mem.empty = some (.Vint 1) ∧
    CC.Cop.semCmp .Cne (.Vlong (BitVec.ofNat 64 i.val)) CC.tulong (.Vint (CC.Integers.Int.repr 31)) CC.tuint CC.Mem.empty = some (.Vint 1) ∧
    CC.Cop.semCmp .Cne (.Vlong (BitVec.ofNat 64 i.val)) CC.tulong (.Vint (CC.Integers.Int.repr 255)) CC.tuint CC.Mem.empty = some (.Vint 1) := by decide +kernel

private theorem guards (cenv : CC.CompositeEnv) (memory : CC.Mem) (i : Fin 31) :
    CC.Cop.semBinaryOperation cenv .Oeq (.Vlong (BitVec.ofNat 64 i.val)) CC.tulong (.Vint (CC.Integers.Int.repr 32)) CC.tuint memory = some (.Vint 0) ∧
    CC.Cop.semBinaryOperation cenv .Olt (.Vlong (BitVec.ofNat 64 i.val)) CC.tulong (.Vint (CC.Integers.Int.repr 31)) CC.tuint memory = some (.Vint 1) ∧
    CC.Cop.semBinaryOperation cenv .One (.Vlong (BitVec.ofNat 64 i.val)) CC.tulong (.Vint (CC.Integers.Int.repr 31)) CC.tuint memory = some (.Vint 1) ∧
    CC.Cop.semBinaryOperation cenv .One (.Vlong (BitVec.ofNat 64 i.val)) CC.tulong (.Vint (CC.Integers.Int.repr 255)) CC.tuint memory = some (.Vint 1) := by
  simp only [CC.Cop.semBinaryOperation]
  exact guard_data i

private theorem cast_index_bits : ∀ i : Fin 31,
    (BitVec.ofNat 64 i.val).setWidth 32 &&& (BitVec.allOnes 32 >>> (32-8)) =
      BitVec.ofNat 32 i.val := by decide +kernel

private theorem tag_zero :
    BitVec.ofInt 32 0 &&& (BitVec.allOnes 32 >>> (32-8)) = 0 := by decide +kernel

private theorem eq_byte_uint (cenv : CC.CompositeEnv) (memory : CC.Mem) (a b : BitVec 32) :
    CC.Cop.semBinaryOperation cenv .Oeq (.Vint a) CC.tuchar (.Vint b) CC.tuint memory =
      some (CC.Val.ofBool (CC.Integers.Int.cmpu .Ceq a b)) := rfl

private theorem and_words (cenv : CC.CompositeEnv) (memory : CC.Mem) (a b : BitVec 64) :
    CC.Cop.semBinaryOperation cenv .Oand (.Vlong a) CC.tulong (.Vlong b) CC.tulong memory =
      some (.Vlong (a &&& b)) := rfl

private theorem slot_offsets : ∀ i : Fin 31,
    CC.Integers.Ptrofs.add 0 (CC.Integers.Ptrofs.mul (CC.Integers.Ptrofs.repr 8)
      (CC.Cop.ptrofsOfInt .Signed (BitVec.ofNat 32 i.val))) =
      CC.Integers.Ptrofs.repr (8 * (i.val : Int)) := by decide +kernel

private theorem add_slot (cenv : CC.CompositeEnv) (memory : CC.Mem) (tags : Bool) (block : CC.Block) (i : Fin 31) :
    CC.Cop.semBinaryOperation cenv .Oadd (.Vptr block 0)
      (CC.tptr (CC.tptr (tableCellType tags))) (.Vint (BitVec.ofNat 32 i.val)) CC.tuchar memory =
      some (.Vptr block (CC.Integers.Ptrofs.repr (8 * (i.val : Int)))) := by
  cases tags
  all_goals
    change some (CC.Val.Vptr block (CC.Integers.Ptrofs.add 0
      (CC.Integers.Ptrofs.mul (CC.Integers.Ptrofs.repr 8)
        (CC.Cop.ptrofsOfInt .Signed (BitVec.ofNat 32 i.val))))) = _
    rw [slot_offsets i]

private theorem ptr_add_zero (offset : CC.Integers.Ptrofs) :
    CC.Integers.Ptrofs.add 0 offset = offset := BitVec.zero_add offset
private theorem ptr_literals :
    CC.Integers.Ptrofs.unsigned (CC.Integers.Ptrofs.repr 40) = 40 ∧
    CC.Integers.Ptrofs.unsigned (CC.Integers.Ptrofs.repr 8) = 8 ∧
    CC.Integers.Ptrofs.unsigned (CC.Integers.Ptrofs.repr 0) = 0 ∧
    CC.Integers.Ptrofs.repr 0 = 0 ∧
    CC.Integers.Ptrofs.unsigned 0 = 0 := by decide +kernel

noncomputable def arguments (entry : CC.Block) (i : Fin 31) (value : BitVec 64) : List CC.Val :=
  [.Vptr entry 0,.Vlong (BitVec.ofNat 64 i.val),.Vlong value,.Vint 2]

set_option hygiene false in
/-- The actual scalar width-two helper eagerly reads SP, masks the halfword, and
performs the selected full-word store followed by tag0. The reads are in the
current heaps, including tag resources after the actual word store. -/
theorem execute (world : CC.CGenv) (layout : Layout world)
    (k : CC.Cont) (hk : CC.isCallCont k = true)
    (before middle after : CC.Mem) (entry sp wordTable wordCell tagTable tagCell : CC.Block)
    (oldSP : CC.Val) (i : Fin 31) (value : BitVec 64)
    (spPointer : CC.Mem.load CC.Mptr before entry 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 before sp 0 = some oldSP)
    (wordRoot : CC.Mem.load CC.Mptr before entry 0 = some (.Vptr wordTable 0))
    (wordSlot : CC.Mem.load CC.Mptr before wordTable (8 * (i.val : Int)) = some (.Vptr wordCell 0))
    (tagRoot : CC.Mem.load CC.Mptr middle entry 8 = some (.Vptr tagTable 0))
    (tagSlot : CC.Mem.load CC.Mptr middle tagTable (8 * (i.val : Int)) = some (.Vptr tagCell 0))
    (wordStore : CC.Mem.store .Mint64 before wordCell 0 (.Vlong (value &&& BitVec.ofInt 64 65535)) = some middle)
    (tagStore : CC.Mem.store .Mint8unsigned middle tagCell 0 (.Vint 0) = some after) :
    InternalRun world 63
      (.Callstate (.Internal procedure) (arguments entry i value) k before)
      (.Returnstate .Vundef k after) := by
  have empty : (CC.PTree.empty : CC.Env).elements = [] := rfl
  have checksBefore := guards world.genv_cenv before i
  have checksAfter := guards world.genv_cenv after i
  simp only [CC.tulong,CC.tuint,CC.Integers.Int.repr,CC.Integers.MI.repr] at checksBefore checksAfter
  have addWord := add_slot world.genv_cenv before false wordTable i
  have addTag := add_slot world.genv_cenv middle true tagTable i
  simp only [CC.tptr,CC.tuchar,tableCellType,eq_self,Bool.false_eq_true,ite_true,ite_false] at addWord addTag
  run_tac do
      let reduce ← `(tactic|
          simp +decide only [body_eq, body, eager, regSet, masked, spTest, ordinary, releaseTest, arguments,
      CC.doStep, hk, CC.doFunctionEntry2, names, vars, params, result_type,
      CC.doAllocVariables, CC.bindParameterTemps, CC.emptyEnv, CC.PTree.gss, CC.PTree.gso,
      CC.doEvalExpr, CC.doEvalLvalue, CC.doDerefLoc, CC.doAssignLoc, CC.lvalOfField, CC.Mem.loadv, CC.Mem.storev,
      CC.accessMode, CC.typeof, layout.entry, sp_offset world, cells_offset world, tags_offset world, layout.cell, payload_offset world,
      pointer_size world,
      wordRoot,wordSlot,spPointer,spRead,tagRoot,tagSlot,
      checksBefore.1, checksBefore.2.1, checksBefore.2.2.1, checksBefore.2.2.2,
      checksAfter.1,
      eq_byte_uint, and_words, addWord, addTag,
      CC.Cop.semCast, CC.Cop.classifyCast, CC.Cop.castIntInt,
      CC.Cop.castIntLong, CC.Cop.boolVal, CC.Cop.classifyBool, CC.typeconv, CC.removeAttributes, CC.tattr,
      CC.tuchar, CC.tuint, CC.tint, CC.tulong, CC.tlong, CC.tptr, ptr_add_zero, ptr_literals.1, ptr_literals.2.1, ptr_literals.2.2.1, ptr_literals.2.2.2.1, ptr_literals.2.2.2.2,
      CC.Val.ofBool, CC.Val.Vtrue, CC.Val.Vfalse,
      CC.Integers.Int.eq, CC.Integers.Int64.eq, CC.Integers.MI.eq,
      CC.Integers.Int.cmpu, CC.Integers.Int64.cmpu, CC.Integers.MI.cmpu,
      CC.Integers.Int.repr, CC.Integers.Int64.repr, CC.Integers.MI.repr,
      CC.Integers.Int.zero_ext, CC.Integers.MI.zero_ext, CC.Integers.Int.signed, CC.Integers.MI.signed,
      CC.Integers.Int64.unsigned, CC.Integers.Int.unsigned, CC.Integers.MI.unsigned,
      CC.Integers.Int.zero, CC.Integers.MI.zero, CC.Integers.Int64.and, CC.Integers.MI.and,
      CC.E0, CC.Eapp, CC.blocksOfEnv, CC.Mem.freeList, CC.callCont, empty,
      wordStore, tagStore, slot_unsigned i, List.nil_append, List.append_nil, ite_false, ite_true, eq_self, Bool.false_eq_true, Bool.true_eq_false, Bool.not_true, Bool.not_false, BitVec.zero_add, BitVec.and_allOnes, BitVec.ofInt_natCast, BitVec.ofNat_toNat, cast_index_bits i, tag_zero] <;> try rfl)
      for _ in [:62] do
        Lean.Elab.Tactic.evalTactic (← `(tactic|
          apply InternalRun.step))
        Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
        Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
        Lean.Elab.Tactic.evalTactic reduce

      Lean.Elab.Tactic.evalTactic (← `(tactic|
        exact InternalRun.step trivial (.skip_call _ _ _ _ _ _ hk rfl) (InternalRun.refl _)))

noncomputable def arguments64 (entry : CC.Block) (i : Fin 31) (value : BitVec 64) : List CC.Val :=
  [.Vptr entry 0,.Vlong (BitVec.ofNat 64 i.val),.Vlong value,.Vint 8]

set_option hygiene false in
/-- The same complete exported scalar writer at width eight stores the full
word and tag0, retaining the actual eager SP read and current-heap accesses. -/
theorem execute_word (world : CC.CGenv) (layout : Layout world)
    (k : CC.Cont) (hk : CC.isCallCont k = true)
    (before middle after : CC.Mem) (entry sp wordTable wordCell tagTable tagCell : CC.Block)
    (oldSP : CC.Val) (i : Fin 31) (value : BitVec 64)
    (spPointer : CC.Mem.load CC.Mptr before entry 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 before sp 0 = some oldSP)
    (wordRoot : CC.Mem.load CC.Mptr before entry 0 = some (.Vptr wordTable 0))
    (wordSlot : CC.Mem.load CC.Mptr before wordTable (8 * (i.val : Int)) = some (.Vptr wordCell 0))
    (tagRoot : CC.Mem.load CC.Mptr middle entry 8 = some (.Vptr tagTable 0))
    (tagSlot : CC.Mem.load CC.Mptr middle tagTable (8 * (i.val : Int)) = some (.Vptr tagCell 0))
    (wordStore : CC.Mem.store .Mint64 before wordCell 0 (.Vlong value) = some middle)
    (tagStore : CC.Mem.store .Mint8unsigned middle tagCell 0 (.Vint 0) = some after) :
    ∃ count, InternalRun world count
      (.Callstate (.Internal procedure) (arguments64 entry i value) k before)
      (.Returnstate .Vundef k after) := by
  have allWord : BitVec.ofInt 64 (-1) = BitVec.allOnes 64 := rfl
  have empty : (CC.PTree.empty : CC.Env).elements = [] := rfl
  have checksBefore := guards world.genv_cenv before i
  have checksAfter := guards world.genv_cenv after i
  simp only [CC.tulong,CC.tuint,CC.Integers.Int.repr,CC.Integers.MI.repr] at checksBefore checksAfter
  have addWord := add_slot world.genv_cenv before false wordTable i
  have addTag := add_slot world.genv_cenv middle true tagTable i
  simp only [CC.tptr,CC.tuchar,tableCellType,eq_self,Bool.false_eq_true,ite_true,ite_false] at addWord addTag
  run_tac do
      let reduce ← `(tactic|
          simp +decide only [body_eq, body, eager, regSet, masked, spTest, ordinary, releaseTest, arguments64,
      CC.doStep, hk, CC.doFunctionEntry2, names, vars, params, result_type,
      CC.doAllocVariables, CC.bindParameterTemps, CC.emptyEnv, CC.PTree.gss, CC.PTree.gso,
      CC.doEvalExpr, CC.doEvalLvalue, CC.doDerefLoc, CC.doAssignLoc, CC.lvalOfField, CC.Mem.loadv, CC.Mem.storev,
      CC.accessMode, CC.typeof, layout.entry, sp_offset world, cells_offset world, tags_offset world, layout.cell, payload_offset world,
      pointer_size world,
      wordRoot,wordSlot,spPointer,spRead,tagRoot,tagSlot,
      checksBefore.1, checksBefore.2.1, checksBefore.2.2.1, checksBefore.2.2.2,
      checksAfter.1,
      eq_byte_uint, and_words, addWord, addTag,
      CC.Cop.semCast, CC.Cop.classifyCast, CC.Cop.castIntInt,
      CC.Cop.castIntLong, CC.Cop.boolVal, CC.Cop.classifyBool, CC.typeconv, CC.removeAttributes, CC.tattr,
      CC.tuchar, CC.tuint, CC.tint, CC.tulong, CC.tlong, CC.tptr, ptr_add_zero, ptr_literals.1, ptr_literals.2.1, ptr_literals.2.2.1, ptr_literals.2.2.2.1, ptr_literals.2.2.2.2,
      CC.Val.ofBool, CC.Val.Vtrue, CC.Val.Vfalse,
      CC.Integers.Int.eq, CC.Integers.Int64.eq, CC.Integers.MI.eq,
      CC.Integers.Int.cmpu, CC.Integers.Int64.cmpu, CC.Integers.MI.cmpu,
      CC.Integers.Int.repr, CC.Integers.Int64.repr, CC.Integers.MI.repr,
      CC.Integers.Int.zero_ext, CC.Integers.MI.zero_ext, CC.Integers.Int.signed, CC.Integers.MI.signed,
      CC.Integers.Int64.unsigned, CC.Integers.Int.unsigned, CC.Integers.MI.unsigned,
      CC.Integers.Int.zero, CC.Integers.MI.zero, CC.Integers.Int64.and, CC.Integers.MI.and,
      CC.E0, CC.Eapp, CC.blocksOfEnv, CC.Mem.freeList, CC.callCont, empty,
      wordStore, tagStore, slot_unsigned i, List.nil_append, List.append_nil, ite_false, ite_true, eq_self, Bool.false_eq_true, Bool.true_eq_false, Bool.not_true, Bool.not_false, BitVec.zero_add, allWord, BitVec.and_allOnes, BitVec.ofInt_natCast, BitVec.ofNat_toNat, cast_index_bits i, tag_zero] <;> try rfl)
      Lean.Elab.Tactic.evalTactic (← `(tactic| repeat apply Exists.intro))
      let mut done := false
      for _ in [:100] do
        if !done then
          try
            Lean.Elab.Tactic.evalTactic (← `(tactic| exact InternalRun.refl _))
            done := true
          catch _ =>
            try
              Lean.Elab.Tactic.evalTactic (← `(tactic|
                exact InternalRun.step trivial (.skip_call _ _ _ _ _ _ hk rfl) (InternalRun.refl _)))
              done := true
            catch _ =>
              Lean.Elab.Tactic.evalTactic (← `(tactic| apply InternalRun.step))
              Lean.Elab.Tactic.evalTactic (← `(tactic| trivial))
              Lean.Elab.Tactic.evalTactic (← `(tactic| apply CC.doStep_sound))
              Lean.Elab.Tactic.evalTactic reduce
      unless done do throwError "actual width-eight writer did not reach its return"

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfScalarStore

end
