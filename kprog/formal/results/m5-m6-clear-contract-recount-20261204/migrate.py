from pathlib import Path
import subprocess,json,hashlib
D=Path('/workspaces/kprog-raw/formal78'); F=Path('kprog/formal'); p=F/'KProgFormal/ClightRefinement/X86CallFrameClearWord.lean'
(D/'start-head.txt').write_text(subprocess.check_output(['git','rev-parse','HEAD'],text=True))
(D/'proof-before.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (F/'KProgFormal').rglob('*.lean')},indent=2))
s=p.read_text().replace('nine','eight').replace('= 9','= 8').replace('Fin 9','Fin 8')
s=s.replace('ident slot 2','ident slot 1').replace('ident slot 5','ident slot 4').replace('ident slot 7','ident slot 6')
s=s.replace('command slot 6','command slot 5').replace('command slot 8','command slot 7')
s=s.replace('CC.tptr (CC.tvolatile CC.tulong)','CC.tptr CC.tulong')
a=s.index('/-- The original two loops'); b=s.index('theorem clearPointer_source',a)
s=s[:a]+'''/-- The original two loops retain their nesting and all eight primitive commands. -/
theorem source (slot : Fin 6) : X86CallFrameStages.clear slot =
    .Sloop (.Ssequence
      (.Sloop (.Ssequence (.Ssequence (command slot 0) (command slot 1))
        (.Ssequence (command slot 2) (.Ssequence (command slot 3)
          (.Ssequence (command slot 4) (command slot 5))))) .Sbreak)
      (.Ssequence (command slot 6) (command slot 7))) .Sbreak := by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl

theorem load_source (slot : Fin 6) : load slot =
    .Sset (wordIdent slot) (.Ederef (.Ebinop .Oadd (.Etempvar (readIdent slot) wordTy)
      (.Ebinop .Oshr (.Econst_int (CC.Integers.Int.repr slot.val) CC.tint)
        (.Econst_int (CC.Integers.Int.repr 4) CC.tint) CC.tint) wordTy) CC.tulong) := by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl

theorem store_source (slot : Fin 6) : store slot =
    .Sassign (.Ederef (.Ebinop .Oadd (.Etempvar (writeIdent slot) wordTy)
      (.Ebinop .Oshr (.Econst_int (CC.Integers.Int.repr slot.val) CC.tint)
        (.Econst_int (CC.Integers.Int.repr 4) CC.tint) CC.tint) wordTy) CC.tulong)
      (.Etempvar (valueIdent slot) CC.tulong) := by
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl

''' +s[b:]
a=s.index('/-- A shared tag-word read');b=s.index('/-- The pointer clearing',a)
s=s[:a]+'''/-- The exported ordinary load reads the shared numeric tag word. -/
theorem load_step (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (m : CC.Mem) (k : CC.Cont) (slot : Fin 6) (block : CC.Block) (offset : CC.Integers.Ptrofs)
    (word : BitVec 64) (ptr : le.get (readIdent slot) = some (.Vptr block offset))
    (read : CC.Mem.load .Mint64 m block (CC.Integers.Ptrofs.unsigned offset) = some (.Vlong word)) :
    CC.Step2 ge (.State function (load slot) k e le m) CC.E0
      (.State function .Sskip k e (le.set (wordIdent slot) (.Vlong word)) m) := by
  rw [load_source]
  apply CC.doStep_sound
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl
  all_goals simp +decide [CC.doStep,CC.doEvalExpr,CC.doEvalLvalue,wordTy,ptr,
    CC.doDerefLoc,CC.accessMode,CC.tulong,CC.Mem.loadv,BitVec.add_zero,read]

/-- The exported ordinary assignment stores the exact updated numeric word. -/
theorem store_step (ge : CC.CGenv) (function : CC.Function) (e : CC.Env) (le : CC.TempEnv)
    (before after : CC.Mem) (k : CC.Cont) (slot : Fin 6) (block : CC.Block) (offset : CC.Integers.Ptrofs)
    (word : BitVec 64) (ptr : le.get (writeIdent slot) = some (.Vptr block offset))
    (value : le.get (valueIdent slot) = some (.Vlong word))
    (written : CC.Mem.store .Mint64 before block (CC.Integers.Ptrofs.unsigned offset) (.Vlong word) = some after) :
    CC.Step2 ge (.State function (store slot) k e le before) CC.E0
      (.State function .Sskip k e le after) := by
  rw [store_source]
  apply CC.doStep_sound
  rcases cases6 slot with rfl | rfl | rfl | rfl | rfl | rfl
  all_goals simp +decide [CC.doStep,CC.doEvalExpr,CC.doEvalLvalue,wordTy,ptr,value,
    CC.doAssignLoc,CC.accessMode,CC.tulong,CC.Mem.storev,BitVec.add_zero,written,
    CC.Cop.semCast,CC.Cop.classifyCast,CC.typeconv,CC.removeAttributes,CC.tattr]

''' +s[b:]
a=s.index('def copyWord'); b=s.index('def clearedWord',a)
s=s[:a]+'''def maskWord (slot : Fin 6) : CC.Stmt := command slot 2
def insertZero (slot : Fin 6) : CC.Stmt := command slot 3

'''+s[b:]
s=s.replace('    copyWord slot = .Sset (valueIdent slot) (.Etempvar (wordIdent slot) (CC.tvolatile CC.tulong)) ∧\n','')
s=s.replace('exact ⟨rfl,rfl,rfl⟩','exact ⟨rfl,rfl⟩',1)
a=s.index('/-- The volatile read result');b=s.index('/-- The source mask',a)
s=s[:a]+s[b:]
s=s.replace('[(numeric_source slot).2.1]','[(numeric_source slot).1]').replace('[(numeric_source slot).2.2]','[(numeric_source slot).2]')
s=s.replace('writeWordPointer (slot : Fin 6) : CC.Stmt := command slot 5','writeWordPointer (slot : Fin 6) : CC.Stmt := command slot 4').replace('readPointer (slot : Fin 6) : CC.Stmt := command slot 7','readPointer (slot : Fin 6) : CC.Stmt := command slot 6')
s=s.replace('all seven commands','all six commands')
s=s.replace('(((((le.set (readIdent slot) (.Vptr block offset)).set (wordIdent slot) (.Vlong word)).set\n    (valueIdent slot) (.Vlong word)).set','((((le.set (readIdent slot) (.Vptr block offset)).set (wordIdent slot) (.Vlong word)).set')
s=s.replace('Both original nested loops compose the nine commands, including the three\nvolatile builtins','Both original nested loops compose the eight commands, including the pointer\nclearing builtin')
s=s.replace('  let l2 := l1.set (valueIdent slot) (.Vlong word)\n','').replace('let l3 := l2.set','let l3 := l1.set').replace('[l4,l3,l2,l1,l0','[l4,l3,l1,l0')
s=s.replace('(CC.PTree.gss ..) tagNonvolatile wordRead','(CC.PTree.gss ..) wordRead').replace('value tagNonvolatile tagStored','value tagStored')
a=s.index('  have s2 : Runs');b=s.index('  have s3 : Runs',a)
s=s[:a]+s[b:]
s=s.replace('(command slot 3) l2 before','(command slot 2) l1 before').replace('ge function e l2 before cont','ge function e l1 before cont')
s=s.replace('(command slot 4) l3 before','(command slot 3) l3 before').replace('(command slot 5) l4 before','(command slot 4) l4 before')
# store and pointer command indices were already reduced by the initial replacement; restore pointer read.
s=s.replace('(command slot 7) l5 middle','(command slot 6) l5 middle')
s=s.replace('(sequence_run (sequence_run (sequence_run s0 s1) s2)\n      (sequence_run s3','(sequence_run (sequence_run s0 s1)\n      (sequence_run s3')
p.write_text(s)
for name in ['Arm64ProducerVectorView','Arm64ProgramEntryFields']:
 p=F/'KProgFormal/ClightRefinement'/f'{name}.lean';s=p.read_text();i=s.index('namespace ');p.write_text(s[:i]+'noncomputable section\n\n'+s[i:]+'\nend\n')
for n in ['build.sh','monitor.py']:
 (D/n).write_text((Path('/workspaces/kprog-raw/formal77')/n).read_text().replace('formal77','formal78'))
