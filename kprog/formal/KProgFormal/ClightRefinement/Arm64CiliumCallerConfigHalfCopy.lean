import Lean
import KProgFormal.Clight.Arm64CiliumCaller
import KProgFormal.ClightRefinement.Deallocation
import KProgFormal.ClightRefinement.InternalExecution
import CCLib.MemoryLemmas

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfCopy
open Arm64CiliumCallerUnit
noncomputable def procedure : CC.Function := f_trusted_arm64_arm64_sim_xdp

variable (world : CC.CGenv)

private structure Parts where
  one : CC.Stmt
  copy : CC.Stmt
  tail : CC.Stmt
  arguments : List CC.Expr
private noncomputable def parts : Parts := by
  run_tac do
    let peel (term : Lean.Expr) (ctor : Lean.Name) (arity : Nat) : Lean.Elab.Tactic.TacticM (Array Lean.Expr) := do
      let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf term)
      unless node.isAppOfArity ctor arity do throwError "actual label30 halfword copy changed"
      pure node.getAppArgs
    let original ← Lean.Elab.Term.elabTerm (← `(s_trusted_arm64_arm64_sim_xdp_1458)) none
    let root ← peel original ``CC.Stmt.Ssequence 2
    let rest ← peel root[1]! ``CC.Stmt.Ssequence 2
    let reader ← peel rest[0]! ``CC.Stmt.Sloop 2
    let r1 ← peel reader[0]! ``CC.Stmt.Ssequence 2
    let r2 ← peel r1[1]! ``CC.Stmt.Ssequence 2
    let r3 ← peel r2[1]! ``CC.Stmt.Ssequence 2
    let eight ← peel r3[0]! ``CC.Stmt.Sifthenelse 3
    let four ← peel eight[2]! ``CC.Stmt.Sifthenelse 3
    let choice ← peel four[2]! ``CC.Stmt.Sifthenelse 3
    let loop ← peel choice[1]! ``CC.Stmt.Sloop 2
    let body ← peel loop[0]! ``CC.Stmt.Ssequence 2
    let copy ← peel body[0]! ``CC.Stmt.Sbuiltin 4
    Lean.Elab.Tactic.closeMainGoal `actual_half_copy_parts
      (← Lean.Meta.mkAppM ``Parts.mk #[choice[1]!,body[0]!,body[1]!,copy[3]!])
private def cache (source : Lean.Syntax) : Lean.Elab.Tactic.TacticM Unit := do
  let term ← Lean.Elab.Term.elabTerm source none
  Lean.Elab.Tactic.closeMainGoal `actual_byte_copy_part (← Lean.Meta.withTransparency .all (Lean.Meta.whnf term))
noncomputable def two : CC.Stmt := by run_tac cache (← `(parts.one))
noncomputable def copy : CC.Stmt := by run_tac cache (← `(parts.copy))
noncomputable def tail : CC.Stmt := by run_tac cache (← `(parts.tail))
private noncomputable def arguments : List CC.Expr := by run_tac cache (← `(parts.arguments))

theorem source : two = .Sloop (.Ssequence copy tail) .Sbreak ∧
    copy = .Sbuiltin none (.EF_memcpy 2 1) [CC.tptr CC.tushort,CC.tptr CC.tuchar] arguments := ⟨rfl,rfl⟩

/-- Two raw packet bytes copied from offset 12 to the actual halfword local. -/
structure Stores (before : CC.Mem) (src dst : CC.Block) where
  lo : CC.MemVal
  hi : CC.MemVal
  read : CC.Mem.loadbytes before src 12 2 = some [lo,hi]
  after : CC.Mem
  write : CC.Mem.storebytes before dst 0 [lo,hi] = some after

variable {before : CC.Mem} {src dst : CC.Block}

theorem stores (lo hi : CC.MemVal)
    (read : CC.Mem.loadbytes before src 12 2 = some [lo,hi])
    (right : CC.Mem.validAccess before .Mint16unsigned dst 0 .Writable = true) :
    Nonempty (Stores before src dst) := by
  have writable : CC.Mem.rangePerm before dst 0 2 .Cur .Writable = true := by
    simp only [CC.Mem.validAccess,Bool.and_eq_true] at right
    have end_at : (0 : CC.Z) + CC.sizeChunk .Mint16unsigned = 2 := by decide +kernel
    simpa only [end_at] using right.1
  obtain ⟨after,write⟩ := CC.Mem.storebytes_isSome (bytes := [lo,hi]) writable
  exact ⟨⟨lo,hi,read,after,write⟩⟩

theorem access (effect : Stores before src dst) : effect.after.access = before.access :=
  CC.Mem.storebytes_access effect.write
theorem frontier (effect : Stores before src dst) : effect.after.nextblock = before.nextblock :=
  CC.Mem.storebytes_nextblock effect.write

/-- Loads outside the two-byte destination retain their original results. -/
theorem load_frame (effect : Stores before src dst) (chunk : CC.Chunk) (block : CC.Block) (offset : Int)
    (disjoint : block ≠ dst ∨ offset + CC.sizeChunk chunk ≤ 0 ∨ 2 ≤ offset) :
    CC.Mem.load chunk effect.after block offset = CC.Mem.load chunk before block offset := by
  have rights : CC.Mem.validAccess effect.after chunk block offset .Readable =
      CC.Mem.validAccess before chunk block offset .Readable :=
    CC.Mem.validAccess_congr (fun o => CC.Mem.perm_storebytes effect.write block o .Cur .Readable)
  unfold CC.Mem.load
  rw [rights]
  cases valid : CC.Mem.validAccess before chunk block offset .Readable
  · rfl
  · simp only [ite_true]
    congr 2
    rw [CC.Mem.storebytes_contents effect.write]
    rcases disjoint with other | interval
    · exact congrArg _ (CC.PMap.gso dst block _ before.contents (Ne.symm other))
    · by_cases same : block = dst
      · subst block
        rw [CC.PMap.gss]
        apply CC.Mem.getN_setN_outside
        rcases interval with left | right
        · left
          have size : ((CC.sizeChunk chunk).toNat : Int) = CC.sizeChunk chunk := by
            cases chunk <;> simp [CC.sizeChunk]
          simpa only [CC.sizeChunkNat,size] using left
        · right
          change (0 : CC.Z) + ([effect.lo,effect.hi].length : CC.Z) ≤ offset
          rw [show (0 : CC.Z) + ([effect.lo,effect.hi].length : CC.Z) = 2 from by simp only [List.length_cons,List.length_nil]; decide +kernel]
          exact right
      · exact congrArg _ (CC.PMap.gso dst block _ before.contents (Ne.symm same))

/-- Fresh caller-local destination preserves all old raw contents and both
permission maps. No whole-heap identity is asserted. -/
theorem caller (effect : Stores before src dst) (bound : CC.Block) (fresh : bound.toNat ≤ dst.toNat) :
    FrameBelow bound before effect.after := by
  intro block below
  have other : dst ≠ block := by intro equal; rw [equal] at fresh; omega
  rw [CC.Mem.storebytes_contents effect.write,access effect]
  exact ⟨CC.PMap.gso _ _ _ _ other,rfl⟩

/-- The actual halfword local decodes the same copied raw bytes. -/
theorem readback (effect : Stores before src dst) :
    CC.Mem.load .Mint16unsigned effect.after dst 0 = some (CC.decodeVal .Mint16unsigned [effect.lo,effect.hi]) := by
  have writable : CC.Mem.rangePerm before dst 0 2 .Cur .Writable = true := by
    have write := effect.write
    unfold CC.Mem.storebytes at write
    split at write
    · assumption
    · contradiction
  have readable := CC.Mem.rangePerm_implies writable (by decide +kernel : CC.permOrder .Writable .Readable = true)
  have valid : CC.Mem.validAccess effect.after .Mint16unsigned dst 0 .Readable = true := by
    have beforeValid : CC.Mem.validAccess before .Mint16unsigned dst 0 .Readable = true := by
      simp only [CC.Mem.validAccess]
      rw [show (0 : CC.Z) + CC.sizeChunk .Mint16unsigned = 2 from by decide +kernel,readable]
      rfl
    exact (CC.Mem.validAccess_congr
      (fun o => CC.Mem.perm_storebytes effect.write dst o .Cur .Readable)).trans beforeValid
  unfold CC.Mem.load
  rw [valid]
  simp only [ite_true,CC.Mem.storebytes_contents effect.write,CC.PMap.gss]
  change some (CC.decodeVal .Mint16unsigned (CC.Mem.getN [effect.lo,effect.hi].length 0
    (CC.Mem.setN [effect.lo,effect.hi] 0 (CC.PMap.get dst before.contents)))) = _
  rw [CC.Mem.getN_setN_same]

private theorem arguments_eval (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem)
    (src dst : CC.Block)
    (binding : e.get ___kprog_c_load_value__89 = some (dst,CC.tushort))
    (pointer : le.get ___kprog_a64_lb_addr__20 = some (.Vptr src 0))
    (offset : le.get ___a64_memory_off__6 = some (.Vlong 12)) :
    CC.doEvalExprlist world e le memory arguments [CC.tptr CC.tushort,CC.tptr CC.tuchar] =
      some [.Vptr dst 0,.Vptr src 12] := by
  simp only [arguments,CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,CC.lvalOfVar,binding,pointer,offset,
    CC.Cop.semBinaryOperation,CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semAddPtrLong,
    CC.Cop.semCast,CC.Cop.classifyCast,CC.typeof,CC.typeconv,CC.removeAttributes,CC.tattr,
    CC.tptr,CC.tvolatile,CC.tushort,CC.tuchar,CC.tulong,CC.tlong,CC.sizeof,CC.alignof,CC.Archi.ptr64,
    CC.Integers.Int64.unsigned,CC.Integers.MI.unsigned,CC.Integers.Ptrofs.add,CC.Integers.Ptrofs.mul,
    CC.Integers.Ptrofs.repr,CC.Integers.Ptrofs.of_int64,CC.Integers.MI.add,CC.Integers.MI.mul,
    BitVec.zero_add,BitVec.one_mul,ite_true,ite_false]
  rfl

/-- The exported two-byte memcpy uses the same source bytes and destination heap. -/
theorem builtin (effect : Stores before src dst) (e : CC.Env) (le : CC.TempEnv) (k : CC.Cont)
    (binding : e.get ___kprog_c_load_value__89 = some (dst,CC.tushort))
    (pointer : le.get ___kprog_a64_lb_addr__20 = some (.Vptr src 0))
    (offset : le.get ___a64_memory_off__6 = some (.Vlong 12)) :
    CC.Step2 world (.State procedure copy k e le before) CC.E0
      (.State procedure .Sskip k e le effect.after) := by
  rw [source.2]
  apply CC.Step.builtin (vargs := [.Vptr dst 0,.Vptr src 12]) (vres := .Vundef)
  · exact CC.doEvalExprlist_sound _ _ _ _ _ _ _ (arguments_eval world e le before src dst binding pointer offset)
  · exact CC.ExtcallMemcpySem.intro _ _ _ _ _ _ _ _ (.inl rfl) (by decide +kernel)
      (by decide +kernel) (by intro _; rfl) (by intro _; rfl) (.inr (.inr (.inr (by decide +kernel)))) effect.read effect.write

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfCopy
