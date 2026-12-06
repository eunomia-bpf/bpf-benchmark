from pathlib import Path
import sys,subprocess,json
w=Path('/var/tmp/kprog-worktrees/kprog-xframe95');r=Path('/workspaces/kprog-raw/xframe97');s=Path('/var/tmp/kprog-tmp/xframe97')
sys.path[:0]=[str(w/'kprog/verify'),str(w/'kprog')]
import test_byte_frame_reuse as t
from verifier_shaping import reuse_frame_storage
report={}
for key,read in [('dead_word','    $r5 = LDD %stack.0, 0\n'),('live_word',''),('annotations','    $r5 = LDD %stack.0, 0\n')]:
 source=t.ByteFrameReuse().example(read)
 if key=='live_word':source=source.replace('    RET','    $r5 = LDD %stack.0, 0\n    RET')
 if key=='annotations':
  for i,reg in [(1,2),(2,3)]:source=source.replace(f'STB32 $w{reg}, %stack.{i}, 0',f'STB32 $w{reg}, %stack.{i}, 0 :: (store (s8) into %stack.{i})')
 source=source.replace('---\nname:', '--- |\n  target triple = "bpf"\n  define i64 @byte_reuse(i64 %arg) { ret i64 %arg }\n...\n---\nname:',1)
 source=source.replace('stack:\n','tracksRegLiveness: false\nstack:\n',1)
 for version,text in [('before',source),('after',reuse_frame_storage(source)[0])]:
  p=s/f'unit-{key}-{version}.mir';p.write_text(text)
  with (r/f'unit-{key}-{version}.log').open('w') as log:
   q=subprocess.run(['llc-18','-march=bpf','-mcpu=v4','-start-before=prologepilog',str(p),'-filetype=obj','-o',str(s/'unit.o')],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
  report[key+'-'+version]=dict(exit=q.returncode,log=str(r/f'unit-{key}-{version}.log'))
(r/'llvm-emission.json').write_text(json.dumps(report,indent=2)+'\n')
print('LLVM unit emissions:',len(report),'passed:',sum(x['exit']==0 for x in report.values()))
