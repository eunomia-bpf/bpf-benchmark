from pathlib import Path
import sys,subprocess,json
w=Path('/var/tmp/kprog-worktrees/kprog-xframe95');r=Path('/workspaces/kprog-raw/xframe98');s=Path('/var/tmp/kprog-tmp/xframe98')
sys.path[:0]=[str(w/'kprog/verify'),str(w/'kprog')]
import test_local_word_lifetimes as t
from verifier_shaping import split_local_word_lifetimes,reuse_frame_storage
report={}
base=t.LocalWordLifetimes().source()
for key,source in [('partial_word',base.replace('$r5 = LDD', '$w5 = LDW32')),('partial_byte',base.replace('$r5 = LDD %stack.0, 0', 'STB32 $w3, %stack.0, 1\n    $w5 = LDB32 %stack.0, 1')),('word',base),('default',base.replace('type: spill-slot','type: default')),('annotations',base.replace('STD $r1, %stack.0, 0','STD $r1, %stack.0, 0 :: (store (s64) into %stack.0)')),('successor',base.replace('    RET','    JMP %bb.1\n  bb.1:\n    $r7 = LDD %stack.0, 0\n    RET'))]:
 source=source.replace('---\nname:', '--- |\n  target triple = "bpf"\n  define i64 @reuse(i64 %arg) { ret i64 %arg }\n...\n---\nname:',1)
 source=source.replace('stack:\n','tracksRegLiveness: false\nstack:\n',1)
 for version,text in [('before',source),('after',split_local_word_lifetimes(source)[0]),('packed',reuse_frame_storage(split_local_word_lifetimes(source)[0])[0])]:
  p=s/f'unit-{key}-{version}.mir';p.write_text(text)
  with (r/f'unit-{key}-{version}.log').open('w') as log:
   q=subprocess.run(['llc-18','-march=bpf','-mcpu=v4','-start-before=prologepilog',str(p),'-filetype=obj','-o',str(s/'unit.o')],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
  report[key+'-'+version]=dict(exit=q.returncode,log=str(r/f'unit-{key}-{version}.log'))
(r/'llvm-emission.json').write_text(json.dumps(report,indent=2)+'\n')
print('LLVM unit emissions:',len(report),'passed:',sum(x['exit']==0 for x in report.values()))
