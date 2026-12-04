from pathlib import Path
p=Path('kprog/formal/KProgFormal/ClightRefinement/X86CallFrameClearWord.lean');s=p.read_text()
a=s.index('private def pointerAddress')
s=s[:a]+'''private def wordPointer (slot : Fin 6) (id : CC.Ident) : CC.Expr :=
  .Ebinop .Oadd (.Etempvar id wordTy)
    (.Ebinop .Oshr (.Econst_int (CC.Integers.Int.repr slot.val) CC.tint)
      (.Econst_int (CC.Integers.Int.repr 4) CC.tint) CC.tint) wordTy
'''+s[a:]
a=s.index('theorem load_source');b=s.index('theorem clearPointer_source',a)
s=s[:a]+'''theorem load_source (slot : Fin 6) : load slot =
    .Sset (wordIdent slot) (.Ederef (wordPointer slot (readIdent slot)) CC.tulong) := by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl

theorem store_source (slot : Fin 6) : store slot =
    .Sassign (.Ederef (wordPointer slot (writeIdent slot)) CC.tulong)
      (.Etempvar (valueIdent slot) CC.tulong) := by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl

'''+s[b:]
a=s.index('/-- The exported ordinary load')
s=s[:a]+'''private theorem word_pointer (ge : CC.CGenv) (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem)
    (slot : Fin 6) (id : CC.Ident) (block : CC.Block) (offset : CC.Integers.Ptrofs)
    (ptr : le.get id = some (.Vptr block offset)) :
    CC.doEvalExpr ge e le m (wordPointer slot id) = some (.Vptr block offset) := by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl
  all_goals simp only [wordPointer,wordTy,CC.doEvalExpr,ptr]
  all_goals change some (CC.Val.Vptr block (offset + 0)) = _
  all_goals exact congrArg (fun n => some (CC.Val.Vptr block n)) (BitVec.add_zero offset)

'''+s[a:]
a=s.index('  rw [load_source]');b=s.index('/-- The exported ordinary assignment',a)
s=s[:a]+'''  rw [load_source]
  apply CC.doStep_sound
  simp only [CC.doStep,CC.doEvalExpr,CC.doEvalLvalue,
    word_pointer ge e le m slot (readIdent slot) block offset ptr,
    CC.doDerefLoc,CC.accessMode,CC.tulong,CC.Mem.loadv,read]

'''+s[b:]
a=s.index('  rw [store_source]');b=s.index('/-- The pointer clearing',a)
s=s[:a]+'''  rw [store_source]
  apply CC.doStep_sound
  simp only [CC.doStep,CC.doEvalExpr,CC.doEvalLvalue,
    word_pointer ge e le before slot (writeIdent slot) block offset ptr,value,
    CC.typeof,CC.Cop.semCast,CC.Cop.classifyCast,CC.tulong,
    CC.doAssignLoc,CC.accessMode,CC.Mem.storev,written]

'''+s[b:]
p.write_text(s)
