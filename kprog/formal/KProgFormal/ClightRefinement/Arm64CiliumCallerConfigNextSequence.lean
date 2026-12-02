import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextRead
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextImmediate
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextTag
import KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextWrite

set_option Elab.async false
set_option maxRecDepth 2048

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextSequence
open Arm64CiliumCallerUnit
open Arm64CiliumCallerConfigHalfCopy (procedure)

private theorem sequence {world : CC.CGenv} {function : CC.Function} {left right : CC.Stmt}
    {k : CC.Cont} {e : CC.Env} {le ready : CC.TempEnv} {before middle : CC.Mem}
    {last : CC.State} {n m : Nat}
    (first : InternalRun world n (.State function left (.Kseq right k) e le before)
      (.State function .Sskip (.Kseq right k) e ready middle))
    (next : InternalRun world m (.State function right k e ready middle) last) :
    ∃ count, InternalRun world count (.State function (.Ssequence left right) k e le before) last :=
  ⟨_,.step trivial (CC.doStep_sound _ _ _ _ rfl)
    (first.trans (.step trivial (CC.doStep_sound _ _ _ _ rfl) next))⟩

noncomputable def prefixEnv (le : CC.TempEnv) (value : CC.Val) (tag : BitVec 8) : CC.TempEnv :=
  Arm64CiliumCallerConfigNextTag.resultEnv
    ((Arm64CiliumCallerConfigNextImmediate.resultEnv
      (Arm64CiliumCallerConfigNextRead.resultEnv (le.set ___a64_alu_width__1 (.Vint 8)) value)).set
      ___a64_alu_op__1 (.Vint 0)) tag

/-- The original reader, immediate selector and tag reader reach the actual
ALU loop on one unchanged heap. The observed scalar or pointer value is retained. -/
theorem prepare_alu (world : CC.CGenv) (layout : Arm64RegisterReads.GprLayout world)
    (e : CC.Env) (le : CC.TempEnv) (memory : CC.Mem) (k : CC.Cont)
    (entry readCallee selectorCallee tagCallee frontier table cell : CC.Block)
    (value : CC.Val) (raw : BitVec 64) (tag : BitVec 8)
    (addresses : Arm64Registers.PointerOrigins)
    (widthInput : le.get ___a64_l_width__10 = some (.Vint 8))
    (binding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (readFree : e.get _kprog_arm64_program_read = none)
    (readSymbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_read = some readCallee)
    (readFunction : CC.Genv.findFunctPtr world.genv_genv readCallee = some (.Internal Arm64Program.f_kprog_arm64_program_read))
    (selectorFree : e.get _kprog_arm64_alu_source = none)
    (selectorSymbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_alu_source = some selectorCallee)
    (selectorFunction : CC.Genv.findFunctPtr world.genv_genv selectorCallee = some (.Internal Arm64Numeric.f_kprog_arm64_alu_source))
    (tagFree : e.get _kprog_arm64_program_tag = none)
    (tagSymbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_tag = some tagCallee)
    (tagFunction : CC.Genv.findFunctPtr world.genv_genv tagCallee = some (.Internal Arm64Program.f_kprog_arm64_program_tag))
    (observed : Arm64EntryMemory.gpr frontier memory (.Vptr entry 0) 9 = some (value,.Vint (tag.setWidth 32)))
    (represented : Arm64Registers.ValueRep addresses value raw)
    (notStack : tag ≠ 4) (notReturn : tag ≠ 10)
    (root : CC.Mem.load .Mint64 memory entry 8 = some (.Vptr table 0))
    (slot : CC.Mem.load .Mint64 memory table 72 = some (.Vptr cell 0))
    (stored : CC.Mem.load .Mint8unsigned memory cell 0 = some (.Vint (tag.setWidth 32))) :
    ∃ count, InternalRun world count
      (.State procedure s_trusted_arm64_arm64_sim_xdp_1516 k e le memory)
      (.State procedure Arm64CiliumCallerConfigNextALU.aluLoop
        (.Kseq Arm64CiliumCallerConfigNextALU.tests k) e (prefixEnv le value tag) memory) := by
  let ta : CC.Stmt := .Ssequence Arm64CiliumCallerConfigNextALU.aluLoop Arm64CiliumCallerConfigNextALU.tests
  let tt : CC.Stmt := .Ssequence Arm64CiliumCallerConfigNextALU.tag ta
  let to : CC.Stmt := .Ssequence Arm64CiliumCallerConfigNextALU.operation tt
  let tr : CC.Stmt := .Ssequence Arm64CiliumCallerConfigNextALU.rhs to
  let tl : CC.Stmt := .Ssequence Arm64CiliumCallerConfigNextALU.lhs tr
  let leW := le.set ___a64_alu_width__1 (.Vint 8)
  let leL := Arm64CiliumCallerConfigNextRead.resultEnv leW value
  let leR := Arm64CiliumCallerConfigNextImmediate.resultEnv leL
  let leO := leR.set ___a64_alu_op__1 (.Vint 0)
  let leT := Arm64CiliumCallerConfigNextTag.resultEnv leO tag
  have enter : InternalRun world 1 (.State procedure ta k e leT memory)
      (.State procedure Arm64CiliumCallerConfigNextALU.aluLoop
        (.Kseq Arm64CiliumCallerConfigNextALU.tests k) e leT memory) :=
    .step trivial (CC.Step.seq procedure _ _ k e leT memory) (.refl _)
  have tagged := Arm64CiliumCallerConfigNextTag.execute world layout e leO memory (.Kseq ta k)
    entry tagCallee table cell tag binding tagFree tagSymbol tagFunction root slot stored
  obtain ⟨nt,runT⟩ := sequence tagged enter
  have operated : InternalRun world 1
      (.State procedure Arm64CiliumCallerConfigNextALU.operation (.Kseq tt k) e leR memory)
      (.State procedure .Sskip (.Kseq tt k) e leO memory) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  obtain ⟨no,runO⟩ := sequence operated runT
  have immediate := Arm64CiliumCallerConfigNextImmediate.execute world e leL memory (.Kseq to k)
    selectorCallee selectorFree selectorSymbol selectorFunction
  obtain ⟨nr,runR⟩ := sequence immediate runO
  have loaded := Arm64CiliumCallerConfigNextRead.execute world layout e leW memory (.Kseq tr k)
    entry readCallee frontier value raw tag addresses binding readFree readSymbol readFunction
    observed represented notStack notReturn
  obtain ⟨nl,runL⟩ := sequence loaded runR
  have widthSource : Arm64CiliumCallerConfigNextALU.width = .Sset ___a64_alu_width__1
      (.Ecast (.Etempvar ___a64_l_width__10 CC.tuchar) CC.tuchar) := rfl
  have widthRun : InternalRun world 1
      (.State procedure Arm64CiliumCallerConfigNextALU.width (.Kseq tl k) e le memory)
      (.State procedure .Sskip (.Kseq tl k) e leW memory) := by
    apply InternalRun.step
    · trivial
    · apply CC.doStep_sound
      simp only [widthSource,CC.doStep,CC.doEvalExpr,widthInput,CC.typeof]
      rfl
    · exact .refl _
  obtain ⟨count,run⟩ := sequence widthRun runL
  exact ⟨count,by simpa only [Arm64CiliumCallerConfigNextALU.source,tl,tr,to,tt,ta,prefixEnv,
    leT,leO,leR,leL,leW] using run⟩

/-- The original label34 body reads X9 and its tag, calls the real immediate
selector, executes numeric ADD34 and writes X11 through the actual scalar
helper. Every read precedes the same final word/tag stores in one source run. -/
theorem execute (world : CC.CGenv)
    (readLayout : Arm64RegisterReads.GprLayout world)
    (writeLayout : Arm64CiliumCallerConfigHalfScalarStore.Layout world)
    (e : CC.Env) (le : CC.TempEnv) (before middle after : CC.Mem) (k : CC.Cont)
    (entry frontier readCallee selectorCallee tagCallee writeCallee : CC.Block)
    (sourceTags sourceTag sp words wordCell tags tagCell : CC.Block)
    (oldSP : CC.Val) (x : BitVec 64)
    (widthInput : le.get ___a64_l_width__10 = some (.Vint 8))
    (entryBinding : e.get ___a64_entry = some (entry,.Tstruct _kprog_arm64_entry CC.noattr))
    (readFree : e.get _kprog_arm64_program_read = none)
    (readSymbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_read = some readCallee)
    (readFunction : CC.Genv.findFunctPtr world.genv_genv readCallee = some (.Internal Arm64Program.f_kprog_arm64_program_read))
    (selectorFree : e.get _kprog_arm64_alu_source = none)
    (selectorSymbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_alu_source = some selectorCallee)
    (selectorFunction : CC.Genv.findFunctPtr world.genv_genv selectorCallee = some (.Internal Arm64Numeric.f_kprog_arm64_alu_source))
    (tagFree : e.get _kprog_arm64_program_tag = none)
    (tagSymbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_tag = some tagCallee)
    (tagFunction : CC.Genv.findFunctPtr world.genv_genv tagCallee = some (.Internal Arm64Program.f_kprog_arm64_program_tag))
    (writeFree : e.get _kprog_arm64_program_write = none)
    (writeSymbol : CC.Genv.findSymbol world.genv_genv _kprog_arm64_program_write = some writeCallee)
    (writeFunction : CC.Genv.findFunctPtr world.genv_genv writeCallee = some (.Internal Arm64Program.f_kprog_arm64_program_write))
    (observed : Arm64EntryMemory.gpr frontier before (.Vptr entry 0) 9 = some (.Vlong x,.Vint 0))
    (sourceRoot : CC.Mem.load .Mint64 before entry 8 = some (.Vptr sourceTags 0))
    (sourceSlot : CC.Mem.load .Mint64 before sourceTags 72 = some (.Vptr sourceTag 0))
    (sourceRead : CC.Mem.load .Mint8unsigned before sourceTag 0 = some (.Vint 0))
    (spPointer : CC.Mem.load .Mint64 before entry 40 = some (.Vptr sp 0))
    (spRead : CC.Mem.load .Mint64 before sp 0 = some oldSP)
    (wordRoot : CC.Mem.load .Mint64 before entry 0 = some (.Vptr words 0))
    (wordSlot : CC.Mem.load .Mint64 before words 88 = some (.Vptr wordCell 0))
    (tagRoot : CC.Mem.load .Mint64 middle entry 8 = some (.Vptr tags 0))
    (tagSlot : CC.Mem.load .Mint64 middle tags 88 = some (.Vptr tagCell 0))
    (wordStore : CC.Mem.store .Mint64 before wordCell 0 (.Vlong (x+34)) = some middle)
    (tagStore : CC.Mem.store .Mint8unsigned middle tagCell 0 (.Vint 0) = some after) :
    ∃ count reached, InternalRun world count (.State procedure s_trusted_arm64_arm64_sim_xdp_1516 k e le before)
      (.State procedure .Sskip k e reached after) := by
  let leT := prefixEnv le (.Vlong x) 0
  let leA := (((leT.set ___kprog_alu64_res__1 (.Vlong 0)).set
    ___kprog_alu64_res__1 (.Vlong (x+34))).set ___a64_alu_result__1 (.Vlong (x+34)))
  have widthW : leA.get ___a64_alu_width__1 = some (.Vint 8) := by
    simp (disch := decide +kernel) only [leA,leT,prefixEnv,
      Arm64CiliumCallerConfigNextTag.resultEnv,Arm64CiliumCallerConfigNextImmediate.resultEnv,
      Arm64CiliumCallerConfigNextRead.resultEnv,CC.PTree.gss,CC.PTree.gso] <;> rfl
  have opW : leA.get ___a64_alu_op__1 = some (.Vint 0) := by
    simp (disch := decide +kernel) only [leA,leT,prefixEnv,Arm64CiliumCallerConfigNextTag.resultEnv,CC.PTree.gss,CC.PTree.gso] <;> rfl
  have tagW : leA.get ___a64_alu_src_tag__1 = some (.Vint 0) := by
    simp (disch := decide +kernel) only [leA,leT,prefixEnv,Arm64CiliumCallerConfigNextTag.resultEnv,CC.PTree.gss,CC.PTree.gso] <;> rfl
  have valueW : leA.get ___a64_alu_result__1 = some (.Vlong (x+34)) := CC.PTree.gss _ _ _
  obtain ⟨nw,reached,written⟩ := Arm64CiliumCallerConfigNextWrite.execute world writeLayout e leA before middle after k
    entry sp words wordCell tags tagCell writeCallee oldSP (x+34) widthW opW tagW valueW entryBinding
    writeFree writeSymbol writeFunction spPointer spRead wordRoot wordSlot tagRoot tagSlot wordStore tagStore
  have opA : leT.get ___a64_alu_op__1 = some (.Vint 0) := by
    simp (disch := decide +kernel) only [leT,prefixEnv,Arm64CiliumCallerConfigNextTag.resultEnv,CC.PTree.gss,CC.PTree.gso] <;> rfl
  have lhsA : leT.get ___a64_alu_lhs__1 = some (.Vlong x) := by
    simp (disch := decide +kernel) only [leT,prefixEnv,Arm64CiliumCallerConfigNextTag.resultEnv,
      Arm64CiliumCallerConfigNextImmediate.resultEnv,Arm64CiliumCallerConfigNextRead.resultEnv,CC.PTree.gss,CC.PTree.gso] <;> rfl
  have rhsA : leT.get ___a64_alu_rhs__1 = some (.Vlong 34) := by
    simp (disch := decide +kernel) only [leT,prefixEnv,Arm64CiliumCallerConfigNextTag.resultEnv,
      Arm64CiliumCallerConfigNextImmediate.resultEnv,CC.PTree.gss,CC.PTree.gso] <;> rfl
  obtain ⟨na,added⟩ := Arm64CiliumCallerConfigNextALU.execute world e leT before (.Kseq Arm64CiliumCallerConfigNextALU.tests k) x opA lhsA rhsA
  have suffix := added.trans
    (.step trivial (CC.Step.skip_seq procedure Arm64CiliumCallerConfigNextALU.tests k e leA before) written)
  obtain ⟨np,prepared⟩ := prepare_alu world readLayout e le before k
    entry readCallee selectorCallee tagCallee frontier sourceTags sourceTag (.Vlong x) x 0 (fun _ => none)
    widthInput entryBinding readFree readSymbol readFunction selectorFree selectorSymbol selectorFunction
    tagFree tagSymbol tagFunction observed rfl (by decide +kernel) (by decide +kernel)
    sourceRoot sourceSlot sourceRead
  exact ⟨_,reached,prepared.trans suffix⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerConfigNextSequence
