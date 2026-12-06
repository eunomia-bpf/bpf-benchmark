import json,re,sys
from pathlib import Path
sys.path[:0]=['/var/tmp/kprog-worktrees/kprog-xframe95/kprog/verify','/var/tmp/kprog-worktrees/kprog-xframe95/kprog']
from test_frame_lifetimes import FrameLifetimes, transform
from verifier_shaping import machine_blocks
MASK=(1<<64)-1

def execute(text,x,branch):
    blocks=machine_blocks(text.split('body:             |',1)[1]);regs=[0]*11;regs[1]=x;mem={};block=0
    for step in range(10):
        nxt=None
        for raw in blocks[block]['lines']:
            line=raw.strip().replace('killed ','')
            if line.startswith('RET'):return regs[2],regs[3]
            if line.startswith('JEQ_ri '):
                if branch:nxt=2;break
                continue
            if line.startswith('JMP '):nxt=int(re.search(r'%bb\.(\d+)',line)[1]);break
            m=re.fullmatch(r'(STD|STW32) \$[rw](\d+), %stack\.(\d+), 0',line)
            if m:
                op,r,s=m.groups();mask=MASK if op=='STD' else (1<<32)-1;s=int(s)
                mem[s]=(mem.get(s,0)&~mask)|(regs[int(r)]&mask);continue
            m=re.fullmatch(r'\$([rw])(\d+) = (LDD|LDW32) %stack\.(\d+), 0',line)
            if m:
                lane,r,op,s=m.groups();regs[int(r)]=mem[int(s)]&(MASK if lane=='r' else (1<<32)-1);continue
            m=re.fullmatch(r'\$([rw])(\d+) = (MOV_ri_32|ADD_ri) (.*)',line)
            if m:
                lane,r,op,arg=m.groups()
                value=int(arg) if op=='MOV_ri_32' else regs[int(re.search(r'\$r(\d+)',arg)[1])]+int(arg.rsplit(', ',1)[1])
                regs[int(r)]=value&(MASK if lane=='r' else (1<<32)-1);continue
        if nxt is None:raise ValueError((block,'no successor'))
        block=nxt
    raise ValueError('step bound')
values=[0,1,7,172,(1<<31)-1,1<<31,(1<<32)-1,1<<32,(1<<63)-1,1<<63,MASK]
checks=[]
case=FrameLifetimes()
for offset in [-2147483648,-173,0,172,2147483647]:
    source=case.joined_example().replace('ADD_ri killed $r5, 172','ADD_ri killed $r5, '+str(offset));target,changes=transform(source)
    assert len(changes)==1
    for x in values:
        for branch in [False,True]:
            before=execute(source,x,branch);after=execute(target,x,branch)
            checks.append(dict(root=x,offset=offset,branch=branch,before=before,after=after))
            assert before==after,(x,offset,branch,before,after)
for cyclic in [False,True]:
    source=case.dependency_example(cyclic=cyclic);target,changes=transform(source)
    for x in values:
        before=execute(source,x,False);after=execute(target,x,False)
        checks.append(dict(root=x,cyclic=cyclic,before=before,after=after))
        assert before==after,(x,cyclic,before,after)
p=Path('/workspaces/kprog-raw/xframe95/scalar-executions.json');p.write_text(json.dumps(dict(executions=len(checks),differences=0,cases=checks),indent=2)+'\n');print(len(checks),'scalar executions, zero differences')
