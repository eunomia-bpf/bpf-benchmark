from pathlib import Path
p=Path('/workspaces/repository/kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferLoop.lean');s=p.read_text()
a=s.index('/-- The actual unsigned increment');b=s.index('theorem guard_false',a)
old=s[a:b];simp=old[old.index('  · simp only [steps,CC.doStep'):];simp=simp[simp.index('[')+1:simp.index(']\n    rfl')]
simp=simp.replace('continuation,increment','continuation,loopContinuation,increment,advanceBody').replace('CC.doEvalExpr,hi,','CC.doEvalExpr,hi,hat,hlen,')
simp+=',stepSize,advanceTemps,nextTemps,position,CC.PTree.gss,CC.PTree.gso,CC.Cop.semSub,CC.Cop.classifySub,CC.Cop.semAnd,CC.Cop.semCmp,CC.Cop.classifyCmp,CC.Integers.Int64.sub,CC.Integers.Int64.and,CC.Integers.Int64.cmpu,CC.Integers.MI.sub,CC.Integers.MI.and,CC.Integers.MI.cmpu,CC.Integers.MI.leu,CC.Integers.MI.ltu,CC.Integers.MI.eq,CC.Integers.Int64.eq,CC.Integers.Int64.zero,CC.Integers.MI.zero,CC.Cop.boolVal,CC.Cop.classifyBool,progress'
new='''/-- The exported transfer body moves to the next aligned position. -/
def stepSize (i : Fin 16) : BitVec 64 := (8#64) - (position i &&& (7#64))
def advanceTemps (le : CC.TempEnv) (i : Fin 16) : CC.TempEnv :=
  le.set Arm64Program.___a64_mt_step (.Vlong (stepSize i))
def nextTemps (le : CC.TempEnv) (i : Fin 16) : CC.TempEnv :=
  (advanceTemps le i).set Arm64Program.___a64_mt_i (.Vlong (BitVec.ofNat 64 i.val + stepSize i))

'''
for name, count, progress, target in [('advance',10,'false','Arm64MemcpyTransferSetup.loop k e (nextTemps le i)'),('advance_exit',8,'true','.Sskip k e (advanceTemps le i)')]:
 new+=f'''theorem {name} (e : CC.Env) (le : CC.TempEnv) (m : CC.Mem) (k : CC.Cont) (i : Fin 16)
    (hi : le.get Arm64Program.___a64_mt_i = some (.Vlong (BitVec.ofNat 64 i.val)))
    (hat : le.get Arm64Program.___a64_mt_at = some (.Vlong (position i)))
    (hlen : le.get Arm64Program.___a64_mt_len = some (.Vlong 16))
    (progress : ((16#64) - BitVec.ofNat 64 i.val).ule (stepSize i) = {progress}) :
    InternalRun world {count} (.State handler .Sskip (continuation k) e le m)
      (.State handler {target} m) := by
'''
 if name=='advance':new+='  rw [loop_source]\n'
 new+='  apply internalRun_of_steps\n'
 for ending in ['decide','rfl']:
  new+='  · simp +decide only ['+simp+']\n    '+ending+'\n'
 new+='\n'
s=s[:a]+new+s[b:]
a=s.index('/-- Each of the fourteen inactive');b=s.index('/-- Counter16 executes',a);s=s[:a]+s[b:]
p.write_text(s)
