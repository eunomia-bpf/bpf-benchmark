import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkView

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkFrame
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (allocation)
open Arm64CiliumCallerTables (Table Cell cellName)
open Arm64CiliumCallerHeaderSource (Header Sources)
open Arm64CiliumCallerInitializers (Cells name)
open Arm64CiliumCallerLinkedLinkView (Result)

variable {m before after : CC.Mem} {header : Header m} {sources : Sources m}
  {words : Table false m} {tags : Table true m} {word : Cell false m} {tag : Cell true m}
  {le : CC.TempEnv} {k : CC.Cont}

/-- The SAME result's three concrete store witnesses frame every other block. -/
theorem other_blocks (result : Result header sources words tags word tag le k before after)
    (block : CC.Block) (notLR : block ≠ result.lr.block)
    (notWord : block ≠ word.block) (notTag : block ≠ tag.block) (c : CC.Chunk) (o : Int) :
    CC.Mem.load c after block o = CC.Mem.load c before block o :=
  (CC.Mem.load_store_other result.tagStore c block o (.inl notTag)).trans
    ((CC.Mem.load_store_other result.wordStore c block o (.inl notWord)).trans
      (CC.Mem.load_store_other result.lrStore c block o (.inl notLR)))

/-- Allocator injectivity discharges separation for any other bound local.
No block-aliasing premise or whole-state relation is supplied. -/
theorem bound_frame (result : Result header sources words tags word tag le k before after)
    {id : CC.Ident} {ty : CC.Ty} {block : CC.Block}
    (binding : (allocation m).1.get id = some (block,ty))
    (notLR : id ≠ ___a64_lr) (notWord : id ≠ cellName false) (notTag : id ≠ cellName true)
    (c : CC.Chunk) (o : Int) :
    CC.Mem.load c after block o = CC.Mem.load c before block o := by
  apply other_blocks result block
  · exact (allocated_local_storage (Arm64CiliumCallerLink.allocated m)).2
      _ _ _ _ binding result.lr.binding notLR
  · exact (allocated_local_storage (Arm64CiliumCallerLink.allocated m)).2
      _ _ _ _ binding word.binding notWord
  · exact (allocated_local_storage (Arm64CiliumCallerLink.allocated m)).2
      _ _ _ _ binding tag.binding notTag

theorem cell_names : ∀ which (i : Fin 31), i ≠ 30 →
    name which i ≠ ___a64_lr ∧ name which i ≠ cellName false ∧ name which i ≠ cellName true := by
  decide +kernel

/-- Every other original register cell retains all chunks and offsets. -/
theorem cell_frame (result : Result header sources words tags word tag le k before after)
    (which : Bool) (cells : Cells which m) (i : Fin 31) (different : i ≠ 30)
    (c : CC.Chunk) (o : Int) :
    CC.Mem.load c after (cells.block i) o = CC.Mem.load c before (cells.block i) o := by
  obtain ⟨notLR,notWord,notTag⟩ := cell_names which i different
  exact bound_frame result (cells.binding i) notLR notWord notTag c o

/-- The original word/tag pointer TABLE blocks are distinct from all3 stores. -/
theorem table_frame (result : Result header sources words tags word tag le k before after)
    (which : Bool) (table : Table which m) (c : CC.Chunk) (o : Int) :
    CC.Mem.load c after table.block o = CC.Mem.load c before table.block o := by
  apply bound_frame result table.binding
  all_goals cases which <;> decide +kernel

/-- Preserve all31 real initialized slots through the SAME three stores. -/
theorem table_slots (result : Result header sources words tags word tag le k before after)
    (which : Bool) (table : Table which m) (cells : Cells which m)
    (slots : ∀ i : Fin 31,CC.Mem.load .Mint64 before table.block (8*(i.val : Int)) =
      some (.Vptr (cells.block i) 0)) :
    ∀ i : Fin 31,CC.Mem.load .Mint64 after table.block (8*(i.val : Int)) =
      some (.Vptr (cells.block i) 0) :=
  fun i => (table_frame result which table .Mint64 _).trans (slots i)

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedLinkFrame
