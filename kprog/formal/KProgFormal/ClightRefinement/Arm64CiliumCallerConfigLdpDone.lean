import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpBody

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpDone
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure)
open Arm64CiliumCallerLinkedMOVProgram (ge)
open Arm64CiliumCallerConfigLdpWrite (Stores)
open Arm64CiliumCallerConfigLdpMrtRoute (afterPayload1 writeLow writeHigh)

private theorem enterSeq (a b : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure (.Ssequence a b) k e le memory)
      (.State procedure a (.Kseq b k) e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
private theorem skipSeq (a : CC.Stmt) (k : CC.Cont) (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) :
    InternalRun ge 1 (.State procedure .Sskip (.Kseq a k) e le memory)
      (.State procedure a k e le memory) :=
  .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)

/-- Both stores leave a load from any other block as it was. -/
theorem frame {before : CC.Mem} {wordCell tagCell : CC.Block} {value : CC.Val} {tag : BitVec 8}
    (effect : Stores before wordCell tagCell value tag) {b : CC.Block}
    (notWord : b ≠ wordCell) (notTag : b ≠ tagCell) (c : CC.Chunk) (o : Int) :
    CC.Mem.load c effect.after b o = CC.Mem.load c before b o :=
  (CC.Mem.load_store_other effect.tag c b o (.inl notTag)).trans
    (CC.Mem.load_store_other effect.word c b o (.inl notWord))

theorem valid {before : CC.Mem} {wordCell tagCell : CC.Block} {value : CC.Val} {tag : BitVec 8}
    (effect : Stores before wordCell tagCell value tag) (c : CC.Chunk) (b : CC.Block) (o : Int) (p : CC.Permission) :
    CC.Mem.validAccess effect.after c b o p = CC.Mem.validAccess before c b o p :=
  (CC.Mem.validAccess_store_eq effect.tag c b o p).trans (CC.Mem.validAccess_store_eq effect.word c b o p)

/-- The two register writes of the pair load: X9 receives the first pointer with tag 2
and X8 the second pointer with tag 3, each through the original pointer writer. -/
theorem writes_run (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (entry sp wordTable tagTable wc9 tc9 wc8 tc8 b1 b2 : CC.Block) (o1 o2 : CC.Integers.Ptrofs) (oldSP : CC.Val)
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (free : e.get _kprog_arm64_program_write_pointer = none)
    (mask : le.get ___a64_pm_mask__1 = some (.Vlong (3#64)))
    (v0 : le.get ___a64_pm_v0__1 = some (.Vptr b1 o1)) (v1 : le.get ___a64_pm_v1__1 = some (.Vptr b2 o2))
    (t0 : le.get ___a64_pm_t0__1 = some (.Vint (2#32))) (t1 : le.get ___a64_pm_t1__1 = some (.Vint (3#32)))
    (spPointer : CC.Mem.load .Mint64 memory entry 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 memory sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 memory entry 0 = some (.Vptr wordTable 0))
    (tagRoot : CC.Mem.load .Mint64 memory entry 8 = some (.Vptr tagTable 0))
    (wordSlot9 : CC.Mem.load .Mint64 memory wordTable 72 = some (.Vptr wc9 0))
    (tagSlot9 : CC.Mem.load .Mint64 memory tagTable 72 = some (.Vptr tc9 0))
    (wordSlot8 : CC.Mem.load .Mint64 memory wordTable 64 = some (.Vptr wc8 0))
    (tagSlot8 : CC.Mem.load .Mint64 memory tagTable 64 = some (.Vptr tc8 0))
    (wr9 : CC.Mem.validAccess memory .Mint64 wc9 0 .Writable = true)
    (tr9 : CC.Mem.validAccess memory .Mint8unsigned tc9 0 .Writable = true)
    (wr8 : CC.Mem.validAccess memory .Mint64 wc8 0 .Writable = true)
    (tr8 : CC.Mem.validAccess memory .Mint8unsigned tc8 0 .Writable = true)
    (entry9w : entry ≠ wc9) (table9w : tagTable ≠ wc9) (entry8w : entry ≠ wc8) (table8w : tagTable ≠ wc8)
    (entry9t : entry ≠ tc9) (sp9w : sp ≠ wc9) (sp9t : sp ≠ tc9) (wt9w : wordTable ≠ wc9) (wt9t : wordTable ≠ tc9)
    (tt9t : tagTable ≠ tc9) :
    ∃ effect1 : Stores memory wc9 tc9 (.Vptr b1 o1) 2, ∃ effect2 : Stores effect1.after wc8 tc8 (.Vptr b2 o2) 3,
      ∃ n, InternalRun ge n (.State procedure afterPayload1 k e le memory)
        (.State procedure .Sskip k e le effect2.after) := by
  obtain ⟨effect1⟩ := Arm64CiliumCallerConfigLdpWrite.stores (value := .Vptr b1 o1) (tag := 2) wr9 tr9
  have wr8' : CC.Mem.validAccess effect1.after .Mint64 wc8 0 .Writable = true := (valid effect1 _ _ _ _).trans wr8
  have tr8' : CC.Mem.validAccess effect1.after .Mint8unsigned tc8 0 .Writable = true := (valid effect1 _ _ _ _).trans tr8
  obtain ⟨effect2⟩ := Arm64CiliumCallerConfigLdpWrite.stores (value := .Vptr b2 o2) (tag := 3) wr8' tr8'
  refine ⟨effect1,effect2,?_⟩
  obtain ⟨n1,r1⟩ := Arm64CiliumCallerConfigLdpWrite.low_run e le memory (.Kseq writeHigh k) entry sp wordTable tagTable wc9 tc9 b1 o1
    oldSP entryBinding free mask v0 t0 effect1 spPointer spRead wordRoot wordSlot9 tagRoot tagSlot9 entry9w table9w
  have spPointer' : CC.Mem.load .Mint64 effect1.after entry 40 = some (.Vptr sp 0) :=
    (frame effect1 entry9w entry9t _ _).trans spPointer
  have spRead' : CC.Mem.load .Mint64 effect1.after sp 0 = some oldSP :=
    (frame effect1 sp9w sp9t _ _).trans spRead
  have wordRoot' : CC.Mem.load .Mint64 effect1.after entry 0 = some (.Vptr wordTable 0) :=
    (frame effect1 entry9w entry9t _ _).trans wordRoot
  have tagRoot' : CC.Mem.load .Mint64 effect1.after entry 8 = some (.Vptr tagTable 0) :=
    (frame effect1 entry9w entry9t _ _).trans tagRoot
  have wordSlot8' : CC.Mem.load .Mint64 effect1.after wordTable 64 = some (.Vptr wc8 0) :=
    (frame effect1 wt9w wt9t _ _).trans wordSlot8
  have tagSlot8' : CC.Mem.load .Mint64 effect1.after tagTable 64 = some (.Vptr tc8 0) :=
    (frame effect1 table9w tt9t _ _).trans tagSlot8
  obtain ⟨n2,r2⟩ := Arm64CiliumCallerConfigLdpWrite.high_run e le effect1.after k entry sp wordTable tagTable wc8 tc8 b2 o2
    oldSP entryBinding free mask v1 t1 effect2 spPointer' spRead' wordRoot' wordSlot8' tagRoot' tagSlot8'
    entry8w table8w
  exact ⟨_,((enterSeq writeLow writeHigh k e le memory).trans (r1.trans
    ((skipSeq writeHigh k e le effect1.after).trans r2)))⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigLdpDone
