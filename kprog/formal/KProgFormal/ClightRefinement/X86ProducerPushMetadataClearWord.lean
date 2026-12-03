import KProgFormal.ClightRefinement.X86ProducerPushMetadataClearAddress

noncomputable section
namespace KProgFormal.ClightRefinement.X86ProducerPushMetadataClearWord
open X86ProducerLayout (ge)
open X86ProducerPushMetadataClearSource
private abbrev load := wordRead
private abbrev store := tagStore
private abbrev clearPointer := pointerStore

def clearedWord (word : BitVec 64) : BitVec 64 := X86CallFrameClearWord.clearedWord 5 word
private theorem word_address (ge : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (id : CC.Ident) (block : CC.Block) (offset : CC.Integers.Ptrofs)
    (ptr : le.get id = some (.Vptr block offset)) :
    CC.doEvalExpr ge e le m (wordAddress id) = some (.Vptr block offset) := by
  all_goals simp only [wordAddress,CC.doEvalExpr,CC.doEvalLvalue,ptr]
  all_goals change some (CC.Val.Vptr block (offset + 0)) = _
  all_goals exact congrArg (fun n => some (CC.Val.Vptr block n)) (BitVec.add_zero offset)

/-- A shared tag-word read is the exported volatile builtin on a nonvolatile block. -/
theorem load_step (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (m : CC.Mem) (k : CC.Cont) (block : CC.Block) (offset : CC.Integers.Ptrofs)
    (word : BitVec 64) (ptr : le.get (X86_program_profile_bpf._t'236) = some (.Vptr block offset))
    (nonvolatile : ge.genv_genv.toSenv.block_is_volatile block = false)
    (read : CC.Mem.load .Mint64 m block (CC.Integers.Ptrofs.unsigned offset) = some (.Vlong word)) :
    CC.Step2 ge (.State function (load) k e le m) CC.E0
      (.State function .Sskip k e (le.set (X86_program_profile_bpf._t'23) (.Vlong word)) m) := by
  rw [show load = _ from word_read]
  apply CC.Step.builtin (vargs := [.Vptr block offset]) (vres := .Vlong word)
  · apply CC.doEvalExprlist_sound
    simp only [CC.doEvalExprlist,word_address ge e le m (X86_program_profile_bpf._t'236) block offset ptr]
    rfl
  · exact CC.VolatileLoadSem.intro _ _ _ _ _ _ (.nonvol _ _ _ _ _ nonvolatile read)

/-- The word store preserves the exact updated numeric word supplied by the source. -/
theorem store_step (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (before after : CC.Mem) (k : CC.Cont) (block : CC.Block) (offset : CC.Integers.Ptrofs)
    (word : BitVec 64) (ptr : le.get (X86_program_profile_bpf._t'235) = some (.Vptr block offset))
    (value : le.get (X86_program_profile_bpf.___x86_nb_w__5) = some (.Vlong word))
    (nonvolatile : ge.genv_genv.toSenv.block_is_volatile block = false)
    (written : CC.Mem.store .Mint64 before block (CC.Integers.Ptrofs.unsigned offset) (.Vlong word) = some after) :
    CC.Step2 ge (.State function (store) k e le before) CC.E0
      (.State function .Sskip k e le after) := by
  rw [show store = _ from stores.1]
  apply CC.Step.builtin (vargs := [.Vptr block offset,.Vlong word]) (vres := .Vundef)
  · apply CC.doEvalExprlist_sound
    simp only [CC.doEvalExprlist,word_address ge e le before (X86_program_profile_bpf._t'235) block offset ptr,
      CC.doEvalExpr,value]
    rfl
  · exact CC.VolatileStoreSem.intro _ _ _ _ _ _ _ (.nonvol _ _ _ _ _ _ nonvolatile written)

/-- The pointer clearing builtin stores the original null pointer with Mint64. -/
theorem clearPointer_step (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (before after : CC.Mem) (k : CC.Cont) (block : CC.Block) (offset : CC.Integers.Ptrofs)
    (ptr : le.get (X86_program_profile_bpf._t'234) = some (.Vptr block offset))
    (nonvolatile : ge.genv_genv.toSenv.block_is_volatile block = false)
    (written : CC.Mem.store .Mint64 before block (CC.Integers.Ptrofs.unsigned offset) (.Vlong (0#64)) = some after) :
    CC.Step2 ge (.State function (clearPointer) k e le before) CC.E0
      (.State function .Sskip k e le after) := by
  rw [show clearPointer = _ from stores.2]
  apply CC.Step.builtin (vargs := [.Vptr block offset,.Vlong (0#64)]) (vres := .Vundef)
  · apply CC.doEvalExprlist_sound
    simp only [CC.doEvalExprlist,CC.doEvalExpr,CC.doEvalLvalue,ptr]
    rfl
  · exact CC.VolatileStoreSem.intro _ _ _ _ _ _ _ (.nonvol _ _ _ _ _ _ nonvolatile written)


private def shiftExpr : CC.Expr :=
  .Ebinop .Omul
    (.Ebinop .Oand (.Econst_int (CC.Integers.Int.repr 5) CC.tint)
      (.Econst_int (CC.Integers.Int.repr 15) CC.tuint) CC.tuint)
    (.Econst_int (CC.Integers.Int.repr 4) CC.tuint) CC.tuint

private theorem numeric_source :
    copyWord = .Sset (X86_program_profile_bpf.___x86_nb_w__5) (.Etempvar (X86_program_profile_bpf._t'23) (CC.tvolatile CC.tulong)) ∧
    maskWord = .Sset (X86_program_profile_bpf.___x86_nb_w__5)
      (.Ebinop .Oand (.Etempvar (X86_program_profile_bpf.___x86_nb_w__5) CC.tulong)
        (.Eunop .Onotint (.Ebinop .Oshl (.Econst_long (CC.Integers.Int64.repr 15) CC.tulong)
          (shiftExpr) CC.tulong) CC.tulong) CC.tulong) ∧
    insertZero = .Sset (X86_program_profile_bpf.___x86_nb_w__5)
      (.Ebinop .Oor (.Etempvar (X86_program_profile_bpf.___x86_nb_w__5) CC.tulong)
        (.Ebinop .Oshl (.Ecast
          (.Ebinop .Oand (.Econst_int 0 CC.tuint)
            (.Econst_int (CC.Integers.Int.repr 15) CC.tuint) CC.tuint) CC.tulong)
          (shiftExpr) CC.tulong) CC.tulong) := by
  exact ⟨rfl,rfl,rfl⟩

/-- The volatile read result becomes the source's numeric working word. -/
theorem copyWord_step (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (memory : CC.Mem) (k : CC.Cont) (word : BitVec 64)
    (read : le.get (X86_program_profile_bpf._t'23) = some (.Vlong word)) :
    InternalRun ge 1 (.State function (copyWord) k e le memory)
      (.State function .Sskip k e (le.set (X86_program_profile_bpf.___x86_nb_w__5) (.Vlong word)) memory) := by
  rw [numeric_source.1]
  apply internalRun_of_steps
  all_goals simp only [steps,InternalPath,InternalState,CC.doStep,CC.doEvalExpr,read,
    CC.E0,CC.Eapp,true_and,List.nil_append]

/-- The source mask clears exactly the selected four-bit tag in the working word. -/
theorem maskWord_step (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (memory : CC.Mem) (k : CC.Cont) (word : BitVec 64)
    (read : le.get (X86_program_profile_bpf.___x86_nb_w__5) = some (.Vlong word)) :
    InternalRun ge 1 (.State function (maskWord) k e le memory)
      (.State function .Sskip k e (le.set (X86_program_profile_bpf.___x86_nb_w__5) (.Vlong (clearedWord word))) memory) := by
  rw [numeric_source.2.1]
  all_goals apply internalRun_of_steps
  all_goals simp +decide [steps,InternalPath,InternalState,CC.doStep,CC.doEvalExpr,CC.typeof,
    read,shiftExpr,clearedWord,X86CallFrameClearWord.clearedWord,CC.Cop.semBinaryOperation,CC.Cop.semUnaryOperation,
    CC.Cop.semAnd,CC.Cop.semShl,CC.Cop.semShift,CC.Cop.semMul,CC.Cop.semNotint,
    CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,CC.Cop.classifyShift,
    CC.Cop.classifyNotint,CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,
    CC.typeconv,CC.removeAttributes,CC.tattr,
    CC.tint,CC.tuint,CC.tulong,CC.E0,CC.Eapp]
  all_goals rfl

/-- Inserting the source's zero tag leaves the masked numeric word unchanged. -/
theorem insertZero_step (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (memory : CC.Mem) (k : CC.Cont) (word : BitVec 64)
    (read : le.get (X86_program_profile_bpf.___x86_nb_w__5) = some (.Vlong word)) :
    InternalRun ge 1 (.State function (insertZero) k e le memory)
      (.State function .Sskip k e (le.set (X86_program_profile_bpf.___x86_nb_w__5) (.Vlong word)) memory) := by
  rw [numeric_source.2.2]
  all_goals apply internalRun_of_steps
  all_goals simp +decide [steps,InternalPath,InternalState,CC.doStep,CC.doEvalExpr,CC.typeof,
    read,shiftExpr,CC.Cop.semBinaryOperation,CC.Cop.semOr,CC.Cop.semAnd,CC.Cop.semShl,CC.Cop.semShift,CC.Cop.semMul,
    CC.Cop.semBinarith,CC.Cop.classifyBinarith,CC.Cop.binarithType,CC.Cop.classifyShift,
    CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntInt,CC.Cop.castIntLong,
    CC.typeconv,CC.removeAttributes,CC.tattr,CC.tint,CC.tuint,CC.tulong,
    CC.Integers.Int64.or,CC.Integers.MI.or,CC.E0,CC.Eapp]
  all_goals change le.set _ (.Vlong (word ||| (0#64))) = _
  all_goals rw [BitVec.or_zero]

/-- Temporaries after all seven commands in the shared-word loop. -/
def wordTemps (le : CC.TempEnv) (block : CC.Block)
    (offset : CC.Integers.Ptrofs) (word : BitVec 64) : CC.TempEnv :=
  (((((le.set (X86_program_profile_bpf._t'236) (.Vptr block offset)).set (X86_program_profile_bpf._t'23) (.Vlong word)).set
    (X86_program_profile_bpf.___x86_nb_w__5) (.Vlong word)).set (X86_program_profile_bpf.___x86_nb_w__5) (.Vlong (clearedWord word))).set
    (X86_program_profile_bpf.___x86_nb_w__5) (.Vlong (clearedWord word))).set (X86_program_profile_bpf._t'235) (.Vptr block offset)

/-- Final temporaries include the pointer read after the shared-word store. -/
def temps (le : CC.TempEnv) (tagBlock pointerBlock : CC.Block)
    (tagOffset pointerOffset : CC.Integers.Ptrofs) (word : BitVec 64) : CC.TempEnv :=
  (wordTemps le tagBlock tagOffset word).set (X86_program_profile_bpf._t'234) (.Vptr pointerBlock pointerOffset)

private def Runs (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (stmt : CC.Stmt)
    (le : CC.TempEnv) (before : CC.Mem) (le' : CC.TempEnv) (after : CC.Mem) : Prop :=
  ∀ k, CC.Star (CC.Step2 ge) (.State function stmt k e le before) CC.E0
    (.State function .Sskip k e le' after)

private theorem sequence_run {ge : CC.CGenv} {function : CC.Function} {e : CC.Env}
    {a b : CC.Stmt} {le mid last : CC.TempEnv} {before middle after : CC.Mem}
    (first : Runs ge function e a le before mid middle)
    (second : Runs ge function e b mid middle last after) :
    Runs ge function e (.Ssequence a b) le before last after := by
  intro k
  have enter : InternalRun ge 1 (.State function (.Ssequence a b) k e le before)
      (.State function a (.Kseq b k) e le before) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have next : InternalRun ge 1 (.State function .Sskip (.Kseq b k) e mid middle)
      (.State function b k e mid middle) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  exact star_trans enter.sound (star_trans (first _) (star_trans next.sound (second k)))

private theorem loop_run {ge : CC.CGenv} {function : CC.Function} {e : CC.Env}
    {body : CC.Stmt} {le last : CC.TempEnv} {before after : CC.Mem}
    (run : Runs ge function e body le before last after) :
    Runs ge function e (.Sloop body .Sbreak) le before last after := by
  intro k
  have enter : InternalRun ge 1 (.State function (.Sloop body .Sbreak) k e le before)
      (.State function body (.Kloop1 body .Sbreak k) e le before) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _)
  have leave : InternalRun ge 2 (.State function .Sskip (.Kloop1 body .Sbreak k) e last after)
      (.State function .Sskip k e last after) :=
    .step trivial (CC.doStep_sound _ _ _ _ rfl)
      (.step trivial (CC.doStep_sound _ _ _ _ rfl) (.refl _))
  exact star_trans enter.sound (star_trans (run _) leave.sound)

/-- Both original nested loops compose the nine commands, including the three
volatile builtins, with the source's exact numeric shared-word update. -/
theorem execute_stores (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (before middle after : CC.Mem) (k : CC.Cont) 
    (binding tagBlock pointerBlock : CC.Block) (tagOffset pointerOffset : CC.Integers.Ptrofs)
    (word : BitVec 64)
    (bindingRead : le.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0))
    (tagRead : CC.Mem.load CC.Mptr before binding 64 = some (.Vptr tagBlock tagOffset))
    (pointerRead : CC.Mem.load CC.Mptr before binding 56 =
      some (.Vptr pointerBlock pointerOffset))
    (wordRead : CC.Mem.load .Mint64 before tagBlock (CC.Integers.Ptrofs.unsigned tagOffset) = some (.Vlong word))
    (notHeader : tagBlock ≠ binding)
    (tagNonvolatile : ge.genv_genv.toSenv.block_is_volatile tagBlock = false)
    (pointerNonvolatile : ge.genv_genv.toSenv.block_is_volatile pointerBlock = false)
    (tagStored : CC.Mem.store .Mint64 before tagBlock (CC.Integers.Ptrofs.unsigned tagOffset)
      (.Vlong (clearedWord word)) = some middle)
    (pointerStored : CC.Mem.store .Mint64 middle pointerBlock (CC.Integers.Ptrofs.unsigned pointerOffset)
      (.Vlong (0#64)) = some after) :
    CC.Star (CC.Step2 ge) (.State function (X86ProducerPushMetadataSource.clear 5) k e le before) CC.E0
      (.State function .Sskip k e (temps le tagBlock pointerBlock tagOffset pointerOffset word) after) := by
  let l0 := le.set (X86_program_profile_bpf._t'236) (.Vptr tagBlock tagOffset)
  let l1 := l0.set (X86_program_profile_bpf._t'23) (.Vlong word)
  let l2 := l1.set (X86_program_profile_bpf.___x86_nb_w__5) (.Vlong word)
  let l3 := l2.set (X86_program_profile_bpf.___x86_nb_w__5) (.Vlong (clearedWord word))
  let l4 := l3.set (X86_program_profile_bpf.___x86_nb_w__5) (.Vlong (clearedWord word))
  let l5 := l4.set (X86_program_profile_bpf._t'235) (.Vptr tagBlock tagOffset)
  let l6 := l5.set (X86_program_profile_bpf._t'234) (.Vptr pointerBlock pointerOffset)
  have binding4 : l4.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0) := by
    simp +decide [l4,l3,l2,l1,l0,CC.PTree.gso,
      CC.PTree.gso,CC.PTree.gso,bindingRead]
  have binding5 : l5.get X86_program_profile_bpf.___x86_bind = some (.Vptr binding 0) := by
    simp +decide [l5,CC.PTree.gso,binding4]
  have keptPointer := (CC.Mem.load_store_other tagStored CC.Mptr binding
    56 (.inl (Ne.symm notHeader))).trans pointerRead
  have s0 : Runs ge function e (command 0) le before l0 before := by
    intro cont
    have eval := X86ProducerPushMetadataClearAddress.tag_value e le before binding tagBlock tagOffset bindingRead tagRead
    have run : InternalRun ge 1 (.State function (command 0) cont e le before)
        (.State function .Sskip cont e l0 before) := by
      rw [show command 0 = .Sset X86_program_profile_bpf._t'236 tagExpression from reads.1]
      apply internalRun_of_steps
      all_goals simp only [steps,InternalPath,InternalState,CC.doStep,eval,CC.E0,CC.Eapp,true_and,List.nil_append]
      all_goals rfl
    exact run.sound
  have s1 : Runs ge function e (command 1) l0 before l1 before := by
    intro cont
    exact .step _ _ _ _ _ _ (load_step ge function e l0 before cont tagBlock tagOffset word
      (CC.PTree.gss ..) tagNonvolatile wordRead) (.refl _) rfl
  have s2 : Runs ge function e (command 2) l1 before l2 before := by
    intro cont
    exact (copyWord_step ge function e l1 before cont word (CC.PTree.gss ..)).sound
  have s3 : Runs ge function e (command 3) l2 before l3 before := by
    intro cont
    exact (maskWord_step ge function e l2 before cont word (CC.PTree.gss ..)).sound
  have s4 : Runs ge function e (command 4) l3 before l4 before := by
    intro cont
    exact (insertZero_step ge function e l3 before cont (clearedWord word) (CC.PTree.gss ..)).sound
  have s5 : Runs ge function e (command 5) l4 before l5 before := by
    intro cont
    have eval := X86ProducerPushMetadataClearAddress.tag_value e l4 before binding tagBlock tagOffset binding4 tagRead
    have run : InternalRun ge 1 (.State function (command 5) cont e l4 before)
        (.State function .Sskip cont e l5 before) := by
      rw [show command 5 = .Sset X86_program_profile_bpf._t'235 tagExpression from reads.2.2.1]
      apply internalRun_of_steps
      all_goals simp only [steps,InternalPath,InternalState,CC.doStep,eval,CC.E0,CC.Eapp,true_and,List.nil_append]
      all_goals rfl
    exact run.sound
  have s6 : Runs ge function e (command 6) l5 before l5 middle := by
    intro cont
    have value : l5.get (X86_program_profile_bpf.___x86_nb_w__5) = some (.Vlong (clearedWord word)) := by
      simp +decide [l5,l4,CC.PTree.gso,CC.PTree.gss]
    exact .step _ _ _ _ _ _ (store_step ge function e l5 before middle cont tagBlock tagOffset
      (clearedWord word) (CC.PTree.gss ..) value tagNonvolatile tagStored) (.refl _) rfl
  have s7 : Runs ge function e (command 7) l5 middle l6 middle := by
    intro cont
    have eval := X86ProducerPushMetadataClearAddress.pointer_value e l5 middle binding pointerBlock pointerOffset binding5 keptPointer
    have run : InternalRun ge 1 (.State function (command 7) cont e l5 middle)
        (.State function .Sskip cont e l6 middle) := by
      rw [show command 7 = .Sset X86_program_profile_bpf._t'234 pointerExpression from reads.2.1]
      apply internalRun_of_steps
      all_goals simp only [steps,InternalPath,InternalState,CC.doStep,eval,CC.E0,CC.Eapp,true_and,List.nil_append]
      all_goals rfl
    exact run.sound
  have s8 : Runs ge function e (command 8) l6 middle l6 after := by
    intro cont
    exact .step _ _ _ _ _ _ (clearPointer_step ge function e l6 middle after cont pointerBlock
      pointerOffset (CC.PTree.gss ..) pointerNonvolatile pointerStored) (.refl _) rfl
  rw [source.1]
  dsimp only [body,wordBody]
  exact loop_run (sequence_run
    (loop_run (sequence_run (sequence_run (sequence_run s0 s1) s2)
      (sequence_run s3 (sequence_run s4 (sequence_run s5 s6)))))
    (sequence_run s7 s8)) k

end KProgFormal.ClightRefinement.X86ProducerPushMetadataClearWord
