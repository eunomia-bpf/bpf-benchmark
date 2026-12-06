"""Discharge the initializer equality by all-path affine substitution."""
import collections
import hashlib
import json
from pathlib import Path

R=Path('/workspaces/kprog-raw/copyhelper161')
P=Path('/workspaces/kprog-raw/copyhelper159/native-instructions.json')
insns=json.loads(P.read_text())
by={int(i['pc'],16):i for i in insns}
pcs=list(by)
parents=collections.defaultdict(set)
for n,pc in enumerate(pcs):
    i=by[pc]
    out=[] if i['op'] in {'jmp','ret'} else pcs[n+1:n+2]
    if i['op'].startswith('j'):
        out.append(int(i['args'][0].split()[0],16))
    for dest in out:
        parents[dest].add(pc)
MOD=1<<64
def normal(e):
    return tuple(sorted((k,v%MOD) for k,v in e.items() if v%MOD))
def replace(e,k,value):
    d=dict(e)
    coeff=d.pop(k,0)
    for x,v in value.items():
        d[x]=d.get(x,0)+coeff*v
    return normal(d)
def register(op):
    return {'eax':'rax','r13d':'r13','r15d':'r15'}.get(op,op)
def step(pc,e):
    i=by[pc];op=i['op'];a=i['args'];d=dict(e)
    if op=='call':
        assert not ({'rax','rcx','rdx','rdi','rsi','r8','r9','r10','r11'} & d.keys()),hex(pc)
        assert not ({'cursor_cell','base_cell'} & d.keys()),hex(pc)
        return e
    if op.startswith('j') or op in {'test','cmp','nop'} or not a:
        return e
    key={'QWORD PTR [rsp+0x60]':'cursor_cell','QWORD PTR [rsp+0x40]':'base_cell'}.get(a[0],register(a[0]))
    if key not in d:
        return e
    if op=='mov':
        src=a[1]
        if src.startswith('0x') or src.isdecimal():
            return replace(e,key,{'#':int(src,0)})
        assert a[0] in {'rax','r13','r15','QWORD PTR [rsp+0x60]','QWORD PTR [rsp+0x40]'},i
        return replace(e,key,{register(src):1})
    if op=='lea':
        assert a[0]=='r15' and a[1]=='[r13+0x1000]',i
        return replace(e,key,{'r13':1,'#':4096})
    if op in {'add','sub'}:
        assert a[0] in {'r13','r15','rax'} and a[1].startswith('0x'),i
        return replace(e,key,{key:1,'#':int(a[1],0)*(1 if op=='add' else -1)})
    raise AssertionError(i)
pending=[(0xc35,normal({'cursor_cell':1,'base_cell':-1,'rax':-1}))]
seen=set();zero_paths=0
while pending:
    pc,e=pending.pop()
    if not e:
        zero_paths+=1
        continue
    assert pc>=0xb61,(hex(pc),e)
    if (pc,e) in seen:
        continue
    seen.add((pc,e))
    assert parents[pc],hex(pc)
    for parent in parents[pc]:
        pending.append((parent,step(parent,e)))
assert zero_paths>0
pending=[0xc35];seen_defs=set();values=set()
while pending:
    pc=pending.pop()
    if pc in seen_defs:
        continue
    seen_defs.add(pc)
    assert parents[pc],hex(pc)
    for p in parents[pc]:
        i=by[p]
        if i['args'] and register(i['args'][0])=='rax' and i['op'] not in {'cmp','test'}:
            assert i['op']=='mov' and i['args'][0]=='eax' and i['args'][1].startswith('0x'),i
            values.add(int(i['args'][1],0))
        else:
            assert i['op']!='call',i
            pending.append(p)
assert values=={4086,4096}
report=dict(task='copyhelper161',input_sha256=hashlib.sha256(P.read_bytes()).hexdigest(),
    checked_at='0xc35',relation='cursor_cell-base_cell == zext_u32(eax)',
    arithmetic='modulo 2^64',reaching_remaining_values=sorted(values),
    maximum_remaining=max(values),affine_states=len(seen),zero_frontiers=zero_paths,
    length_definition_states=len(seen_defs),
    scope='Initializer equality and full-width displacement bound; later writes require separate checks.')
(R/'initialization-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,sort_keys=True))
