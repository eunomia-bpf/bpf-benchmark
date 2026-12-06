import sys,re,json
from pathlib import Path
from z3 import BitVec,BitVecVal,ZeroExt,LShR,Solver,unsat
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe59/kprog/x86')
from packed_tag_cells import pack_tag_cells
head="stack:\n"+''.join("  - { id: %d, name: '', type: spill-slot, offset: 0, size: %d, alignment: %d,\n      stack-id: default }\n"%(i,1 if i<8 else 8,1 if i<8 else 8) for i in range(9))
body='body:             |\n  bb.0:\n'+''.join('    STB32 $w5, %%stack.%d, 0\n    $w6 = LDB32 %%stack.%d, 0\n'%(i,i) for i in range(8))
doc,report=pack_tag_cells(head+body,range(8));ops=doc.split('body:             |')[1].splitlines();stores=[i for i,l in enumerate(ops) if 'STB32 ' in l];rows=[]
for byte,pos in enumerate(stores):
 old=BitVec('word',64);source=BitVec('source',32);word=old;regs={5:ZeroExt(32,source)}
 end=stores[byte+1] if byte<7 else len(ops)
 for line in ops[pos:end]:
  m=re.fullmatch(r'    STB32 \$w(\d+), %stack\.(\d+), (\d+)',line)
  if m:
   shift=int(m[3])*8;mask=((1<<64)-1)^(255<<shift);word=(word&mask)|((regs[int(m[1])]&255)<<shift);continue
  m=re.fullmatch(r'    \$r(\d+) = LDD %stack\.\d+, 0',line)
  if m:regs[int(m[1])]=word;continue
  m=re.fullmatch(r'    \$r(\d+) = SRL_ri \$r(\d+), (\d+)',line)
  if m:regs[int(m[1])]=LShR(regs[int(m[2])],int(m[3]));continue
  m=re.fullmatch(r'    \$w(\d+) = AND_ri_32 \$w(\d+), 255',line)
  if m:regs[int(m[1])]=regs[int(m[2])]&255;continue
  if line.strip():raise AssertionError(line)
 expected=(old&(((1<<64)-1)^(255<<(byte*8))))|((ZeroExt(32,source)&255)<<(byte*8))
 solver=Solver();solver.add((word!=expected)|(regs[6]!=(ZeroExt(32,source)&255)));verdict=solver.check();assert verdict==unsat
 rows.append(dict(byte=byte,inequivalence=str(verdict)))
assert report['scratch']==[] and report['stores']==8 and report['loads']==8
assert sum('STD_imm 0' in line for line in ops)==1
Path('/workspaces/kprog-raw/xlsframe59/emitted-proof.json').write_text(json.dumps(dict(cases=rows,initializers=1,scratch_slots=0),indent=2)+'\n')
print('emitted MIR store/read equivalence: eight byte offsets unsat; one initializer; zero scratch slots')
