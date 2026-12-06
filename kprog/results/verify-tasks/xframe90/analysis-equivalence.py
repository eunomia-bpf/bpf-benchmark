import json,random,re,sys,time
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-xframe90');sys.path[:0]=[str(w/'kprog'),str(w/'kprog/verify')]
import verifier_shaping as v
import importlib.util
spec=importlib.util.spec_from_file_location('previous_shaping','/var/tmp/kprog-worktrees/kprog-xframe89/kprog/verifier_shaping.py')
previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
actual=v.rematerialize_comparison_spills
def compare(text):
    expected=previous.rematerialize_comparison_spills(text)
    result=actual(text)
    assert result == expected, 'reaching-definition results changed'
    return result
v.rematerialize_comparison_spills=compare
from test_comparison_rematerialize import split_example,snapshot_example,greater_example
MASK=(1<<64)-1
def signed(x):return (x+(1<<63))%(1<<64)-(1<<63)
def run(text,value):
 blocks=v.machine_blocks(text.split('body:             |')[1]);keys=list(blocks);n=keys[0];regs=dict.fromkeys(range(11),0);regs[5]=value;memory={1:value}
 for _ in range(20):
  target=None
  for line in blocks[n]['lines']:
   line=line.strip().replace('killed ','')
   m=re.fullmatch(r'(STD|STW32) \$[rw](\d+), %stack\.(\d+), 0',line)
   if m:
    mask=MASK if m[1]=='STD' else (1<<32)-1;slot=int(m[3]);memory[slot]=memory.get(slot,0)&~mask|regs[int(m[2])]&mask;continue
   m=re.fullmatch(r'\$([rw])(\d+) = (\w+) (.*)',line)
   if m:
    lane,dst,op,args=m.groups();mask=MASK if lane=='r' else (1<<32)-1
    if op in ('LDD','LDW32'):result=memory[int(re.search(r'%stack\.(\d+)',args)[1])]
    elif op in ('MOV_ri','MOV_ri_32'):result=int(args)
    elif op in ('MOV_rr_32','MOV_rr'):result=regs[int(re.search(r'\$[rw](\d+)',args)[1])]
    else:
     src,imm=re.fullmatch(r'\$[rw](\d+), \$?[rw]?(-?\d+)',args).groups();a=regs[int(src)];imm=int(imm)
     if op=='ADD_ri':result=a+imm
     elif op=='SRA_ri':result=signed(a)>>imm
     elif op=='AND_ri_32':result=a&imm
     elif op=='XOR_ri_32':result=a^imm
     elif op=='SUB_rr':result=a-regs[imm]
     elif op in ('OR_rr','AND_rr'):
      result=a|regs[imm] if op=='OR_rr' else a&regs[imm]
     else:raise AssertionError(op)
    regs[int(dst)]=result&mask;continue
   m=re.fullmatch(r'(JSLT|JSGT|JEQ)_ri \$r(\d+), (-?\d+), %bb\.(\d+)',line)
   if m:
    a,b=signed(regs[int(m[2])]),int(m[3])
    if {'JSLT':a<b,'JSGT':a>b,'JEQ':a==b}[m[1]]:target=int(m[4]);break
   if line.startswith('RET'):return regs[0],memory[0],regs[6],regs[4]
  n=target if target is not None else keys[keys.index(n)+1]
 raise AssertionError('step bound')
rng=random.Random(86);start=time.time();runs=changes=0
for case in range(2400):
 text=split_example() if case%2 else snapshot_example()
 shift=rng.choice([1,3,7,31,63]);bound=rng.choice([-2147483647,-17,0,1,17,2147483647]);offset=rng.choice([-2147483648,-172,0,172,2147483647])
 text=text.replace('SRA_ri killed $r5, 3',f'SRA_ri killed $r5, {shift}').replace('JSLT_ri $r5, 17,',f'JSLT_ri $r5, {bound},')
 if case%3:
  text=text.replace('STD $r5, %stack.1, 0',f'$r5 = LDD %stack.1, 0\n    $r5 = ADD_ri killed $r5, {offset}')
 if case>=600:
  text=greater_example(bound,offset)
 if case>=1600:
  text=split_example().replace('JSLT_ri $r5, 17,',f'JEQ_ri $r5, {bound},').replace('SRA_ri killed $r5, 3',f'SRA_ri killed $r5, {shift}')
  if case%2:
   text=text.replace('    RET implicit $w0','    STW32 $w0, %stack.0, 0\n    $w2 = LDW32 %stack.0, 0\n    RET implicit $w0')
 text=text.replace('    $w1 = MOV_ri_32 1',
  f'    $r2 = MOV_ri {case+100}\n    STD $r2, %stack.0, 0\n'
  '    $r6 = LDD %stack.0, 0\n    $w1 = MOV_ri_32 1',1)
 text=text.replace('    RET implicit $w0',
  f'    $r2 = MOV_ri {case+200}\n    STD $r2, %stack.0, 0\n'
  '    $r4 = LDD %stack.0, 0\n    RET implicit $w0, implicit $r6, implicit $r4')
 output,records=v.rematerialize_comparison_spills(text);changes+=len(records)
 for x in [0,1,7,(1<<63)-1,1<<63,MASK,MASK-171,171,rng.getrandbits(64),
           (bound-offset)&MASK,(bound+1-offset)&MASK,(bound-1-offset)&MASK,
           ((1<<63)-offset)&MASK,((1<<63)-1-offset)&MASK,
           *[((bound<<shift)+k)&MASK for k in (-1,0,1,(1<<shift)-1,1<<shift)]]:
  a,b=run(text,x),run(output,x)
  if a!=b:raise AssertionError((case,x,a,b,records))
  runs+=1
report=dict(cfgs=2400,executions=runs,reconstructed_lifetimes=changes,differences=0,seconds=time.time()-start)
Path('/workspaces/kprog-raw/xframe90/analysis-equivalence.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
