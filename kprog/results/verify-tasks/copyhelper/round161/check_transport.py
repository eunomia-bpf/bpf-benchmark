"""Check single-entry update regions and surviving cursor registers."""
import collections
import json
from pathlib import Path

R=Path('/workspaces/kprog-raw/copyhelper161')
P=Path('/workspaces/kprog-raw/copyhelper159')
results=[]
for kind,file,start,end,commits,removed in [
    ('main','native-instructions.json',0xf25,0xf63,{0xfce,0xfe5,0x1000,0x103f},{(0xf66,0x1095),(0xf73,0x1095)}),
    ('callback','native-functions.json',0x4b3e,0x4b86,{0x4be8,0x4c31,0x4c7c},{(0x4b79,0x4c0d),(0x4b86,0x4c0d)}),
]:
    body=json.loads((P/file).read_text())
    if kind=='callback':body=[i for i in body if i['function']=='native_link_sub_4957']
    by={int(i['pc'],16):i for i in body}
    pcs=list(by);following=dict(zip(pcs,pcs[1:]));parents=collections.defaultdict(set);graph={}
    for pc,i in by.items():
        succ=[] if i['op'] in {'ret','jmp'} else [following[pc]] if pc in following else []
        if i['op'].startswith('j'):succ.append(int(i['args'][0].split()[0],16))
        graph[pc]=succ
        for q in succ:parents[q].add(pc)
    internal={p for p in pcs if start<=p<=end}
    entries=[(p,q) for q in internal if q!=start for p in parents[q] if p not in internal]
    assert not entries,entries
    if kind=='main':
        expected={0xf25:['r12','QWORD PTR [rsp+0x40]'],0xf2a:['r15','QWORD PTR [rsp+0x60]'],0xf33:['r13d','DWORD PTR [rsp+0x68]']}
        surviving={'r12','r12d','r12b','r12w','r15','r15d','r15b','r15w'}
        allowed_adds={0xfcb,0xfe2,0xffd,0x103c}
        for commit in commits:
            previous=pcs[pcs.index(commit)-1]
            assert parents[commit]=={previous}
            assert previous in allowed_adds
        root=following[end]
    else:
        expected={0x4b3e:['rdi','QWORD PTR [rbx+0x10]'],0x4b42:['r8','QWORD PTR [rbx+0x30]'],0x4b49:['ebp','DWORD PTR [rbx+0x38]']}
        surviving={'r12','r12d','r12b','r12w'}
        allowed_adds=set()
        root=following[0x4b99]
    for p,a in expected.items():assert by[p]['op']=='mov' and by[p]['args']==a
    work=[root];seen=set();calls=[]
    while work:
        pc=work.pop()
        if pc in commits or pc in seen:continue
        seen.add(pc);i=by[pc]
        if i['op']=='call':
            assert i['symbol'] in {'bpf_probe_read_user','memset'},i
            calls.append(hex(pc))
        elif i['args'] and i['args'][0] in surviving and i['op'] not in {'test','cmp'}:
            assert kind=='main' and pc in allowed_adds and i['op']=='add' and i['args']==['r12','r15'],i
        assert i['op'] not in {'push','pop','rep','ret'},i
        work.extend(q for q in graph[pc] if (pc,q) not in removed)
    results.append(dict(kind=kind,single_entry=True,interior_incoming_edges=entries,
        surviving_register_nodes=len(seen),calls_preserving_callee_saved_registers=sorted(calls),
        reads={hex(p):a for p,a in expected.items()}))
(R/'transport-proof.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,sort_keys=True))
