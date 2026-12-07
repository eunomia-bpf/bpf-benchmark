import sys,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-vfhist17/kprog')
from frame_webs import private_tag_values
from verifier_shaping import machine_blocks
head="stack:\n  - { id: 0, name: '', type: spill-slot, offset: 0, size: 4, alignment: 4,\n       stack-id: default }\nbody:             |\n"
prefix='  bb.0:\n    successors: %bb.1, %bb.2\n  bb.1:\n    successors: %bb.3\n    $w1 = MOV_ri_32 6\n  bb.2:\n    successors: %bb.3\n    $w1 = MOV_ri_32 0\n  bb.3:\n'
tail='    STW32 $w1, %stack.0, 0 :: (store (s32) into %stack.0)\n    $w3 = LDW32 %stack.0, 0 :: (load (s32) from %stack.0)\n'
cases=[]
for name,body,expected in [
 ('mixed path tags',prefix+tail,1),
 ('copy source alias lifetime',prefix.replace('$w1 = MOV_ri_32', '$w4 = MOV_ri_32')+'    $w1 = COPY $w4, implicit killed $r4\n'+tail,1),
 ('copy source alias live',prefix.replace('$w1 = MOV_ri_32', '$w4 = MOV_ri_32')+'    $w1 = COPY $w4, implicit $r4\n'+tail,1),
 ('copy clobbered source',prefix.replace('$w1 = MOV_ri_32', '$w4 = MOV_ri_32')+'    CALL @fn, implicit-def $r4\n    $w1 = COPY $w4, implicit killed $r4\n'+tail,0),
 ('copy explicit second operand',prefix+'    $w1 = COPY $w4, $r4\n'+tail,0),
 ('full register constants',prefix.replace('$w1 = MOV_ri_32','$r1 = MOV_ri')+tail,1),
 ('high word',prefix.replace('MOV_ri_32 0','LD_imm64 4294967296').replace('$w1 = LD_imm64','$r1 = LD_imm64')+tail,0),
 ('clobbered',prefix+'    CALL @fn, implicit-def $r1\n'+tail,0),
 ('address taken',prefix+tail+'    $r2 = MOV_rr %stack.0\n',0),
 ('volatile',prefix+tail.replace('(store','(volatile store'),0),
 ('partial load',prefix+tail.replace('LDW32','LDH32'),0),
 ('loop',prefix.replace('  bb.3:\n','  bb.3:\n    successors: %bb.3\n')+tail,1),
]:
 blocks=machine_blocks(body)
 parents={n:set() for n in blocks}
 group=[]
 import re
 for n,b in blocks.items():
  for t in b['successors']:parents[t].add(n)
  for i,line in enumerate(b['lines']):
   if 'STW32' in line or 'LDW32' in line:group.append((n,i,'STW32' in line,0,4))
 refs=[l for b in blocks.values() for l in b['lines'] if '%stack.0' in l]
 eligible=all('STW32' in l or 'LDW32' in l for l in refs)
 values=private_tag_values(blocks,parents,0,group) if eligible else None
 got=int(values is not None and len(values)>1)
 assert got==expected,(name,values)
 if expected:
  for tag in (0,6):
   before=(tag&0xffffffff).to_bytes(4,'little')
   after=tag.to_bytes(8,'little')
   assert int.from_bytes(before,'little')==int.from_bytes(after,'little')
 cases.append(dict(case=name,widened=got))
Path('/workspaces/kprog-raw/vfhist17/unit-tag-copy.json').write_text(json.dumps(cases,indent=2)+'\n')
print('private tag checks passed:',len(cases))
