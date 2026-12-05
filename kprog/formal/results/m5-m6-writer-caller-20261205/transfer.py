from pathlib import Path
import difflib,subprocess
base=Path('kprog/formal/KProgFormal/ClightRefinement')
def transfer(name,mov,commit):
 p=base/(name+'.lean');old=subprocess.check_output(['git','show',commit+'^:'+str(p)],text=True).splitlines(True);new=p.read_text().splitlines(True);q=base/(mov+'.lean');s=q.read_text();done=0;skip=0
 for group in difflib.SequenceMatcher(None,old,new,autojunk=False).get_grouped_opcodes(2):
  a,b=group[0][1],group[-1][2];c,d=group[0][3],group[-1][4];before=''.join(old[a:b]);after=''.join(new[c:d]);n=s.count(before)
  if n==1:s=s.replace(before,after,1);done+=1
  else:skip+=1
 q.write_text(s);print(mov,'transferred',done,'custom hunks',skip)
transfer('Arm64CiliumCallerMemoryWriterGuard','Arm64CiliumCallerMOVMemoryWriterGuard','69ff86ba99')
p=base/'Arm64CiliumCallerMOVMemoryWriterGuard.lean';s=p.read_text().replace('reached.2.1 reached.2.2','reached.2').replace('InternalRun ge 38','InternalRun ge 32');p.write_text(s)
print('SP files:',[f.stem for f in base.glob('Arm64CiliumCallerMOVMemoryWriter*.lean')])
