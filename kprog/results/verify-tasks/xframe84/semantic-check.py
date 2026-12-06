import json,random,re,sys,time,importlib.util
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-xframe81');sys.path.insert(0,str(w/'kprog'));import verifier_shaping as v
spec=importlib.util.spec_from_file_location('fixtures',w/'kprog/verify/test_frame_lifetimes.py');fixtures=importlib.util.module_from_spec(spec);spec.loader.exec_module(fixtures)
rng=random.Random(84);started=time.time();runs=changes=0

def execute(document,initial):
 blocks=v.machine_blocks(document.split('body:             |')[1]);n=next(iter(blocks));regs=dict(initial);memory={}
 for _ in range(10):
  target=None
  for line in blocks[n]['lines']:
   line=line.strip().split(', debug-location')[0].replace('killed ','')
   m=re.fullmatch(r'ST(D|W32) \$[rw](\d+), %stack\.(\d+), 0',line)
   if m:
    width=8 if m[1]=='D' else 4
    for j in range(width):memory[int(m[3]),j]=(regs[int(m[2])]>>(8*j))&255
    continue
   m=re.fullmatch(r'\$([rw])(\d+) = (\w+) (.*)',line)
   if m:
    lane,dst,op,args=m.groups();width=32 if lane=='w' else 64
    if op in ('LDD','LDW32'):
     slot=int(re.search(r'%stack\.(\d+)',args)[1]);size=8 if op=='LDD' else 4;value=sum(memory[slot,j]<<(8*j) for j in range(size))
    elif op=='COPY':value=regs[int(re.search(r'\$[rw](\d+)',args)[1])]
    elif op=='MOV_ri_32':value=int(args)
    elif op.startswith(('ADD_ri','AND_ri')):
     register,immediate=re.fullmatch(r'\$[rw](\d+), (-?\d+)',args).groups();left=regs[int(register)];immediate=int(immediate);value=left+immediate if op.startswith('ADD') else left&immediate
    else:raise AssertionError(op)
    regs[int(dst)]=value&((1<<width)-1);continue
   m=re.fullmatch(r'JNE_ri \$r1, 0, %bb\.(\d+)',line)
   if m:
    if regs[1]!=0:target=int(m[1]);break
    continue
   m=re.fullmatch(r'JMP %bb\.(\d+)',line)
   if m:target=int(m[1]);break
   if line=='RET':return regs[2],regs[3]
  if target is None:raise AssertionError((n,'no branch'))
  n=target
 raise AssertionError('step bound')

for case in range(1000):
 word=bool(rng.randrange(2));mask=rng.choice([0,1,3,7,255,2147483647,-1,-2,-2147483648]);offset=rng.choice([0,1,-1,172,2147483647,-2147483648]);mutate=rng.randrange(4);narrow=bool(rng.randrange(2))
 before=f'    $r5 = ADD_ri killed $r5, {offset}\n' if offset else ''
 before+=f'    ${"w" if word else "r"}5 = AND_ri{"_32" if word else ""} killed ${"w" if word else "r"}5, {mask}'
 source=fixtures.example().replace('    $r5 = ADD_ri killed $r5, 172',before)
 if narrow:source=source.replace('    STD $r5, %stack.1','    $w5 = COPY $w5\n    STD $r5, %stack.1')
 if mutate==1:source=source.replace('    $r2 = LDD','    STD $r4, %stack.0, 0\n    $r2 = LDD')
 if mutate==2:source=source.replace('    $r2 = LDD','    STW32 $w4, %stack.0, 0\n    $r2 = LDD')
 if mutate==3:
  source=source.replace('successors: %bb.1','successors: %bb.1, %bb.2').replace('    JMP %bb.1','    JNE_ri $r1, 0, %bb.2\n    JMP %bb.1')
  source=source.replace('  bb.1:', '  bb.2:\n    successors: %bb.1\n    STD $r4, %stack.0, 0\n    JMP %bb.1\n  bb.1:')
 output,records=v.rematerialize_frame_values(source,lifetimes=True);changes+=len(records)
 for value in [0,1,7,0x7fffffff,0x80000000,0xffffffff,0x100000003,0xffffffffffffffff,rng.getrandbits(64)]:
  initial={1:value,4:rng.getrandbits(64)}
  if execute(source,initial)!=execute(output,initial):raise AssertionError((case,initial,records))
  runs+=1
report=dict(candidate='144f268281',cfgs=1000,executions=runs,reconstructed_lifetimes=changes,differences=0,seconds=time.time()-started)
Path('/workspaces/kprog-raw/xframe84/semantic-check.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
