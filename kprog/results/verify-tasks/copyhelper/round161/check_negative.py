"""Check that changed arithmetic and added CFG bypasses are detected."""
import contextlib
import copy
import io
import json
import runpy
from pathlib import Path

R=Path('/workspaces/kprog-raw/copyhelper161')
P=Path('/workspaces/kprog-raw/copyhelper159')
with contextlib.redirect_stdout(io.StringIO()):
    d=runpy.run_path(str(R/'check_symbolic_updates.py'))
    paths=runpy.run_path(str(R/'check_paths.py'))
M=d['Machine']
mutants=[
 ('main','0xf4a','mov',['dil','0x0']),
 ('main','0xf58','add',['esi','edi']),
 ('main','0xf5d','add',['edi','esi']),
 ('main','0xf63','add',['r15','rsi']),
 ('callback','0x4b5b','mov',['al','0x0']),
 ('callback','0x4b66','add',['r9d','esi']),
 ('callback','0x4b6b','add',['eax','r9d']),
 ('callback','0x4b76','add',['r8','r9']),
]
results=[]
for kind,pc,op,args in mutants:
    file='native-instructions.json' if kind=='main' else 'native-functions.json'
    low,high=(0xf38,0xf63) if kind=='main' else (0x4b46,0x4b86)
    body=[i for i in json.loads((P/file).read_text()) if low<=int(i['pc'],16)<=high]
    changed=next(i for i in body if i['pc']==pc)
    changed['op'],changed['args']=op,args
    detected=False
    for remaining,name in [(1,0),(4,2),(4096,0),(4096,4095),(4096,4096),(4096,(1<<32)-1)]:
        try:
            m=M(name,name,remaining,kind)
            offset,length=m.execute(body)
            expected=remaining-min(name,remaining)-int(name<remaining)
            if m.bounds(offset)!=(expected,expected) or m.bounds(length)!=(expected,expected):
                detected=True
                break
        except AssertionError:
            detected=True
            break
    assert detected,(kind,pc)
    results.append(dict(kind=kind,pc=pc,detected=True))
# A control-flow edge around every cursor commit must become visible.
walk=paths['walk']
g=walk.__globals__['graph']
g[0xf79].append(0x10b0)
seen,_=walk(0xf63,paths['main_cursors'],paths['main_removed'])
assert 0x10b0 in seen
results.append(dict(kind='main_cursor_commit_bypass',detected=True))
# A path around initialization must likewise reach the reload uninitialized.
g[0xb61].append(0x10b0)
seen,_=walk(0,{0xc35})
assert 0x10b0 in seen
results.append(dict(kind='initializer_bypass',detected=True))
(R/'negative-checks.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(dict(negative_cases=len(results),detected=sum(x['detected'] for x in results)),sort_keys=True))
