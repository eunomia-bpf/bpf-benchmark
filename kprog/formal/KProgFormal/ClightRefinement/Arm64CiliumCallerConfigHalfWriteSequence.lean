import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfResultTag
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfScalarStore

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfWriteSequence
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)
open Arm64CiliumCallerConfigHalfPre

variable (world : CC.CGenv)

/-- The same result-tag execution selects the real scalar call, executes its
width-two writer and returns through the original zero-offset post-writeback. -/
theorem execute (layout : Arm64CiliumCallerConfigHalfScalarStore.Layout world)
    (e : CC.Env) (le : CC.TempEnv) (before middle after : CC.Mem) (k : CC.Cont)
    (entry sp words wordCell tags tagCell sourceTags sourceTag callee : CC.Block)
    (oldSP : CC.Val) (value : BitVec 64)
    (loaded : le.get ___a64_load_value__2 = some (.Vlong value))
    (width : le.get ___a64_l_width__9 = some (.Vint 2))
    (clear : le.get ___a64_load_fault__2 = some (.Vint 0))
    (sourceBinding : e.get ___a64_tag_cells = some (sourceTags,CC.tarray (CC.tptr CC.tuchar) 31))
    (sourceSlot : CC.Mem.load .Mint64 before sourceTags 72 = some (.Vptr sourceTag 0))
    (sourceRead : CC.Mem.load .Mint8unsigned before sourceTag 0 = some (.Vint 2))
    (binding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (free : e.get _kprog_arm64_program_write = none)
    (symbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_write = some callee)
    (found : CC.Genv.findFunctPtr world.genv_genv callee = some (.Internal Arm64Program.f_kprog_arm64_program_write))
    (spPointer : CC.Mem.load .Mint64 before entry 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 before sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 before entry 0 = some (.Vptr words 0))
    (wordSlot : CC.Mem.load .Mint64 before words 104 = some (.Vptr wordCell 0))
    (tagRoot : CC.Mem.load .Mint64 middle entry 8 = some (.Vptr tags 0))
    (tagSlot : CC.Mem.load .Mint64 middle tags 104 = some (.Vptr tagCell 0))
    (wordStore : CC.Mem.store .Mint64 before wordCell 0 (.Vlong (value &&& BitVec.ofInt 64 65535)) = some middle)
    (tagStore : CC.Mem.store .Mint8unsigned middle tagCell 0 (.Vint 0) = some after) :
    ∃ count reached, InternalRun world count
      (.State procedure Arm64CiliumCallerConfigHalfReadHead.rest (.Kseq Arm64CiliumCallerConfigHalfWrite.tail k) e le before)
      (.State procedure .Sskip k e reached after) := by
  have first : InternalRun world 1
      (.State procedure Arm64CiliumCallerConfigHalfReadHead.rest (.Kseq Arm64CiliumCallerConfigHalfWrite.tail k) e le before)
      (.State procedure Arm64CiliumCallerConfigHalfWrite.tagLoop
        (.Kseq Arm64CiliumCallerConfigHalfWrite.rest (.Kseq Arm64CiliumCallerConfigHalfWrite.tail k)) e le before) := by
    rw [Arm64CiliumCallerConfigHalfWrite.source.1]
    exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  obtain ⟨nt,tagged,tagRun,tagValue,tagWidth,tagLoaded,tagFault⟩ :=
    Arm64CiliumCallerConfigHalfResultTag.execute world e le before
      (.Kseq Arm64CiliumCallerConfigHalfWrite.rest (.Kseq Arm64CiliumCallerConfigHalfWrite.tail k)) sourceTags sourceTag sourceBinding sourceSlot sourceRead
  have toPrepare : InternalRun world 1
      (.State procedure .Sskip (.Kseq Arm64CiliumCallerConfigHalfWrite.rest (.Kseq Arm64CiliumCallerConfigHalfWrite.tail k)) e tagged before)
      (.State procedure Arm64CiliumCallerConfigHalfWrite.rest (.Kseq Arm64CiliumCallerConfigHalfWrite.tail k) e tagged before) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  obtain ⟨np,prepare⟩ := Arm64CiliumCallerConfigHalfWrite.prepare world e tagged before k 0
    tagValue (tagWidth.trans width)
  let ready := Arm64CiliumCallerConfigHalfWrite.resultEnv tagged 0
  let postK := CC.Cont.Kseq Arm64CiliumCallerConfigHalfWrite.post k
  let saved := CC.Cont.Kcall none procedure e ready postK
  have actualValue : ready.get ___a64_load_value__2 = some (.Vlong value) :=
    (Arm64CiliumCallerConfigHalfWrite.value_frame tagged 0).trans (tagLoaded.trans loaded)
  have actualWidth : ready.get ___a64_l_width__9 = some (.Vint 2) :=
    (Arm64CiliumCallerConfigHalfWrite.width_frame tagged 0).trans (tagWidth.trans width)
  have call : InternalRun world 1
      (.State procedure Arm64CiliumCallerConfigHalfWrite.scalar postK e ready before)
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write)
        [.Vptr entry 0,.Vlong 13,.Vlong value,.Vint 2] saved before) :=
    .step trivial (Arm64CiliumCallerConfigHalfWrite.call world e ready before postK entry callee value
      binding free symbol found actualValue actualWidth) (.refl _)
  have helper : InternalRun world 63
      (.Callstate (.Internal Arm64Program.f_kprog_arm64_program_write)
        [.Vptr entry 0,.Vlong 13,.Vlong value,.Vint 2] saved before)
      (.Returnstate .Vundef saved after) :=
    Arm64CiliumCallerConfigHalfScalarStore.execute world layout saved rfl before middle after
      entry sp words wordCell tags tagCell oldSP (13 : Fin 31) value
      spPointer spRead wordRoot wordSlot tagRoot tagSlot wordStore tagStore
  have resume : InternalRun world 2 (.Returnstate .Vundef saved after)
      (.State procedure Arm64CiliumCallerConfigHalfWrite.post k e ready after) := by
    apply InternalRun.step
    · trivial
    · exact CC.doStep_sound _ _ _ _ rfl
    · exact .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have actualClear : ready.get ___a64_load_fault__2 = some (.Vint 0) := by
    simp (disch := decide +kernel) only [ready,Arm64CiliumCallerConfigHalfWrite.resultEnv,CC.PTree.gso]
    exact tagFault.trans clear
  obtain ⟨nf,finish⟩ := Arm64CiliumCallerConfigHalfWrite.post_run world e ready after k actualClear
  exact ⟨_,_,first.trans (tagRun.trans (toPrepare.trans
    (prepare.trans (call.trans (helper.trans (resume.trans finish))))))⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigHalfWriteSequence
