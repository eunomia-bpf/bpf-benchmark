import random,re,sys,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xtetlimit41/kprog')
from verifier_shaping import rematerialize_frame_values
head='---\nname: unit\nstack:\n'+''.join(f"  - {{ id: {n}, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default }}\n" for n in (1,2))+'body:             |\n'
base='''  bb.0:
    STD $r0, %stack.1, 0
    $r3 = LDD %stack.1, 0
    $r3 = ADD_ri $r3, 24248
    STD $r3, %stack.2, 0
  bb.1:
    $r2 = LDD %stack.2, 0
'''
# Explicit CFG is necessary even for fallthrough blocks in MIR.
base=base.replace('  bb.0:\n','  bb.0:\n    successors: %bb.1\n')
changed,c=rematerialize_frame_values(head+base);assert c==[dict(slot=2,root=1,offset=24248,bits=64)],c
mutated=base.replace('  bb.1:\n','  bb.1:\n    STD $r0, %stack.1, 0\n');assert rematerialize_frame_values(head+mutated)[1]==[]
redefined=base.replace('  bb.1:\n','  bb.1:\n    STD $r0, %stack.2, 0\n');assert rematerialize_frame_values(head+redefined)[1]==[]
bypass=base.replace('successors: %bb.1','successors: %bb.1, %bb.2').replace('  bb.1:\n','  bb.2:\n    successors: %bb.1\n    STD $r0, %stack.1, 0\n  bb.1:\n');assert rematerialize_frame_values(head+bypass)[1]==[]
clobber=base.replace('  bb.1:\n','  bb.1:\n    $r3 = MOV_ri 0\n');assert rematerialize_frame_values(head+clobber)[1]
def execute(s,value):
 regs={0:value};mem={}
 for l in s.split('body:             |')[1].splitlines():
  m=re.fullmatch(r'\s*STD \$r(\d+), %stack\.(\d+), 0',l)
  if m:mem[int(m[2])]=regs[int(m[1])];continue
  m=re.fullmatch(r'\s*\$r(\d+) = LDD %stack\.(\d+), 0',l)
  if m:regs[int(m[1])]=mem[int(m[2])];continue
  m=re.fullmatch(r'\s*\$r(\d+) = ADD_ri (?:killed )?\$r(\d+), (-?\d+)',l)
  if m:regs[int(m[1])]=(regs[int(m[2])]+int(m[3]))&((1<<64)-1)
 return regs[2]
rng=random.Random(41)
for v in [0,1,(1<<64)-1,(1<<64)-24248]+[rng.getrandbits(64) for _ in range(4096)]:assert execute(head+base,v)==execute(changed,v)
print(json.dumps(dict(structural_cases=5,value_cases=4100,status='passed')))
