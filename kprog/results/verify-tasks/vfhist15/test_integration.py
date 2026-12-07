import sys,re,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-vfhist15/kprog')
from frame_webs import pack_frame_webs
from verifier_shaping import machine_blocks
head="stack:\n"
for slot in (0,1):
 head+=f"  - {{ id: {slot}, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n       stack-id: default }}\n"
body="""  bb.0:
    successors: %bb.1, %bb.2
    $r7 = MOV_rr $r8
    STD $r7, %stack.1, 0
    $r9 = LDD %stack.1, 0
  bb.1:
    successors: %bb.3
    $w1 = MOV_ri_32 6
  bb.2:
    successors: %bb.3
    $w1 = MOV_ri_32 0
  bb.3:
    STW32 $w1, %stack.0, 0
    $w3 = LDW32 %stack.0, 0
"""
original=head+'body:             |\n'+body
packed,report=pack_frame_webs(original)
assert report.get('widened')==[dict(slot=0,values=[0,6])],report
assert 'STD $r1' in packed and '$r3 = LDD' in packed

def execute(doc,path,seed):
 blocks=machine_blocks(doc.split('body:             |',1)[1]);regs={8:seed};memory={}
 for n in path:
  for line in blocks[n]['lines']:
   if m:=re.search(r'\$([rw])(\d+) = MOV_ri_32 (\d+)',line):regs[int(m[2])]=int(m[3])&0xffffffff
   elif m:=re.search(r'\$r(\d+) = MOV_rr \$r(\d+)',line):regs[int(m[1])]=regs[int(m[2])]
   elif m:=re.search(r'(STW32|STD) \$[rw](\d+), %stack\.(\d+), (\d+)',line):
    width=4 if m[1]=='STW32' else 8
    value=regs[int(m[2])]&((1<<(width*8))-1)
    for j,b in enumerate(value.to_bytes(width,'little')):memory[int(m[3]),int(m[4])+j]=b
   elif m:=re.search(r'\$[rw](\d+) = (LDW32|LDD) %stack\.(\d+), (\d+)',line):
    width=4 if m[2]=='LDW32' else 8
    regs[int(m[1])]=int.from_bytes(bytes(memory[int(m[3]),int(m[4])+j] for j in range(width)),'little')
 return regs
cases=0
for branch in (1,2):
 for seed in (0,1,0xffffffff,0xffffffffffffffff):
  a=execute(original,[0,branch,3],seed);b=execute(packed,[0,branch,3],seed)
  assert a==b,(branch,seed,a,b)
  cases+=1
result=dict(paths=2,inputs=cases,widened=report['widened'],extent=report['extent'],live_bytes=report['live_bytes'])
Path('/workspaces/kprog-raw/vfhist15/unit-integration.json').write_text(json.dumps(result,indent=2)+'\n')
print('value web equivalence passed:',cases)
