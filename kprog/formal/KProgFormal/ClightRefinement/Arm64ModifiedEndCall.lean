import KProgFormal.ClightRefinement.Arm64ModifiedEndRead

set_option Elab.async false
set_option linter.unusedSimpArgs false

noncomputable section

namespace KProgFormal.ClightRefinement.Arm64Modified.EndCall
open Arm64RegisterReads (GprLayout)
open NoneCall (arguments initialTemps entry_observations enter_read return_bound)
open Prefix (modifiedCont readerCont)

def readTemps (b cb vb tb kb : CC.Block) (ofs co vo to ko : CC.Integers.Ptrofs)
    (i : Fin 31) (value : BitVec 64) : CC.TempEnv :=
  EndRead.finishEnd (Read.prefixTemps (initialTemps b ofs (BitVec.ofNat 64 i.val))
    (.Vptr b ofs) (.Vptr cb co) (.Vptr vb vo) (.Vptr tb to) (.Vptr kb ko)
    (.Vlong value) (BitVec.ofNat 64 i.val) 3) value

/-- Real function entry, inlined scalar reading and continuation resume reach
its unchanged modifier loop, preserving the exact incoming whole heap. -/
theorem end_prefix_bound (world : CC.CGenv) (layout : GprLayout world) (i : Fin 31) (b cb vb tb kb : CC.Block)
    (ofs co vo to ko : CC.Integers.Ptrofs) (m : CC.Mem) (k : CC.Cont)
    (value : BitVec 64)
    (cells : CC.Mem.loadv CC.Mptr m (.Vptr b ofs) = some (.Vptr cb co))
    (cellSlot : CC.Mem.loadv CC.Mptr m (.Vptr cb (CC.Integers.Ptrofs.add co
      (CC.Integers.Ptrofs.repr (8 * (i.val : CC.Z))))) = some (.Vptr vb vo))
    (tags : CC.Mem.loadv CC.Mptr m (.Vptr b (CC.Integers.Ptrofs.add ofs
      (CC.Integers.Ptrofs.repr 8))) = some (.Vptr tb to))
    (tagSlot : CC.Mem.loadv CC.Mptr m (.Vptr tb (CC.Integers.Ptrofs.add to
      (CC.Integers.Ptrofs.repr (8 * (i.val : CC.Z))))) = some (.Vptr kb ko))
    (cell : CC.Mem.loadv .Mint64 m (.Vptr vb vo) = some (.Vlong value))
    (kind : CC.Mem.loadv .Mint8unsigned m (.Vptr kb ko) = some (.Vint 3)) :
    InternalRun world 77
      (.Callstate (.Internal Read.handler) (arguments b ofs (BitVec.ofNat 64 i.val)) k m)
      (.State Read.handler Read.modify (modifiedCont k) CC.emptyEnv
        (EndRead.finishEnd (Read.prefixTemps (initialTemps b ofs (BitVec.ofNat 64 i.val))
          (.Vptr b ofs) (.Vptr cb co) (.Vptr vb vo) (.Vptr tb to) (.Vptr kb ko)
          (.Vlong value) (BitVec.ofNat 64 i.val) 3) value) m) := by
  have observations := entry_observations b ofs (BitVec.ofNat 64 i.val)
  have entered := enter_read world b ofs (BitVec.ofNat 64 i.val) m k
  have executed := EndRead.end_bound world layout i b cb vb tb kb ofs co vo to ko m (readerCont k)
    CC.emptyEnv (initialTemps b ofs (BitVec.ofNat 64 i.val)) value
    observations.1 observations.2.1 cells cellSlot tags tagSlot cell kind
  let after := EndRead.finishEnd (Read.prefixTemps (initialTemps b ofs (BitVec.ofNat 64 i.val))
    (.Vptr b ofs) (.Vptr cb co) (.Vptr vb vo) (.Vptr tb to) (.Vptr kb ko)
    (.Vlong value) (BitVec.ofNat 64 i.val) 3) value
  have resumed : InternalRun world 1
      (.State Read.handler .Sskip (readerCont k) CC.emptyEnv after m)
      (.State Read.handler Read.modify (modifiedCont k) CC.emptyEnv after m) := by
    apply InternalRun.step
    · trivial
    · apply CC.doStep_sound
      rfl
    · exact InternalRun.refl _
  exact (entered.trans executed).trans resumed



private theorem observations (b cb vb tb kb : CC.Block) (ofs co vo to ko : CC.Integers.Ptrofs)
    (i : Fin 31) (value : BitVec 64) :
    (readTemps b cb vb tb kb ofs co vo to ko i value).get Arm64Program.___a64_modified_input = some (.Vlong value) ∧
    (readTemps b cb vb tb kb ofs co vo to ko i value).get Arm64Program._mod = some (.Vint 0) ∧
    (readTemps b cb vb tb kb ofs co vo to ko i value).get Arm64Program._shift = some (.Vint 0) ∧
    (readTemps b cb vb tb kb ofs co vo to ko i value).get Arm64Program._width = some (.Vint 8) := by
  dsimp only [readTemps,EndRead.finishEnd,Read.prefixTemps,initialTemps]
  refine ⟨?_,?_,?_,?_⟩
  all_goals repeat first
    | rw [CC.PTree.gss]
    | rw [CC.PTree.gso _ _ _ _ (by decide +kernel)]
  all_goals rfl

/-- The complete original NONE(0)/width8 function returns the actual X word
through entry, raw/tag reading, modifier and real return, with exact same heap. -/
theorem execute_end (world : CC.CGenv) (layout : GprLayout world) (i : Fin 31) (b cb vb tb kb : CC.Block)
    (ofs co vo to ko : CC.Integers.Ptrofs) (m : CC.Mem) (k : CC.Cont) (value : BitVec 64)
    (cells : CC.Mem.loadv CC.Mptr m (.Vptr b ofs) = some (.Vptr cb co))
    (cellSlot : CC.Mem.loadv CC.Mptr m (.Vptr cb (CC.Integers.Ptrofs.add co
      (CC.Integers.Ptrofs.repr (8 * (i.val : CC.Z))))) = some (.Vptr vb vo))
    (tags : CC.Mem.loadv CC.Mptr m (.Vptr b (CC.Integers.Ptrofs.add ofs
      (CC.Integers.Ptrofs.repr 8))) = some (.Vptr tb to))
    (tagSlot : CC.Mem.loadv CC.Mptr m (.Vptr tb (CC.Integers.Ptrofs.add to
      (CC.Integers.Ptrofs.repr (8 * (i.val : CC.Z))))) = some (.Vptr kb ko))
    (cell : CC.Mem.loadv .Mint64 m (.Vptr vb vo) = some (.Vlong value))
    (kind : CC.Mem.loadv .Mint8unsigned m (.Vptr kb ko) = some (.Vint 3)) :
    ∃ count, InternalRun world count
      (.Callstate (.Internal Read.handler) (arguments b ofs (BitVec.ofNat 64 i.val)) k m)
      (.Returnstate (.Vlong value) (CC.callCont k) m) := by
  have entered := end_prefix_bound world layout i b cb vb tb kb ofs co vo to ko m k value
    cells cellSlot tags tagSlot cell kind
  have observed := observations b cb vb tb kb ofs co vo to ko i value
  have modified := None.execute world CC.emptyEnv
    (readTemps b cb vb tb kb ofs co vo to ko i value) m (modifiedCont k) value
    observed.1 observed.2.1 observed.2.2.1 observed.2.2.2
  have returned := return_bound world (None.temps (readTemps b cb vb tb kb ofs co vo to ko i value) value) m k value
    (by exact CC.PTree.gss _ _ _)
  exact ⟨_,(entered.trans modified).trans returned⟩

end KProgFormal.ClightRefinement.Arm64Modified.EndCall
