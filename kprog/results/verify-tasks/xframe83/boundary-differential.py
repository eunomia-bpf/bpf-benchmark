import json,random,sys,time,subprocess
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-xframe81');sys.path.insert(0,str(w/'kprog'))
import verifier_shaping as new
old=dict(new.__dict__)
source=subprocess.run(['git','show','12eece1317:kprog/verifier_shaping.py'],cwd=w,stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True).stdout
exec(compile(source,'reference','exec'),old)
def capture(function,blocks,refs):
    found=[]
    def profile(frame,event,arg):
        if frame.f_code is function.__code__ and event=='return': found.append(frame.f_locals['definitions'])
    sys.setprofile(profile)
    try: function('',blocks,set(),refs,None,None,None)
    finally: sys.setprofile(None)
    return found[0]
rng=random.Random(830);start=time.time();queries=0
for case in range(1000):
    blocks={n:dict(successors=sorted(set(rng.randrange(8) for _ in range(rng.randrange(4)))),lines=['']*6,label=f'bb.{n}:') for n in range(8)}
    refs={s:[] for s in range(3)}
    for n in blocks:
        for i in range(6):
            if rng.randrange(3):
                slot=rng.randrange(3);op=rng.choice(['STD','STW32','STH','STB','STX'])
                text=f'    {op} $r1, %stack.{slot}, 0';refs[slot].append((n,i,text));blocks[n]['lines'][i]=text
    a=capture(old['rematerialize_frame_lifetimes'],blocks,refs);b=capture(new.rematerialize_frame_lifetimes,blocks,refs)
    for n in blocks:
        for end in (0,3,6):
            for slot in refs:
                for mask in (1,3,15,255):
                    x=a(n,end,slot,mask);y=b(n,end,slot,mask);queries+=1
                    if x!=y: raise AssertionError((case,n,end,slot,mask,x,y))
report=dict(reference='12eece1317',graphs=1000,queries=queries,differences=0,seconds=time.time()-start)
Path('/workspaces/kprog-raw/xframe83/boundary-differential.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
