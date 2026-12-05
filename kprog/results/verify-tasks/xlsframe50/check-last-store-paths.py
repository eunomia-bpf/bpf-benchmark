"""Check concrete paired last-store guards along each residual CFG candidate.

The graph traversal enforces incoming edges and both private-cell stores.
A surviving path still needs all scalar branch conditions proved feasible.
"""
import argparse, ast, json, re
from pathlib import Path
from collections import Counter, deque
from functools import lru_cache

ap=argparse.ArgumentParser()
ap.add_argument('--source',type=Path,required=True)
ap.add_argument('--bits-source',type=Path,required=True)
ap.add_argument('--candidates',type=Path,required=True)
ap.add_argument('--output',type=Path,required=True)
a=ap.parse_args()
J=json.loads(a.source.read_text());D=J['defs']
B={int(k) if k!='null' else None:v for k,v in J['blocks'].items()}
def op(v):return D.get(v,{}).get('operation','').split(', !')[0]
module=ast.parse(a.bits_source.read_text())
functions=[n for n in module.body if isinstance(n,ast.FunctionDef) and n.name in ['bits','events']]
exec(compile(ast.fix_missing_locations(ast.Module(body=functions,type_ignores=[])),'recorded-frontier-functions','exec'))
succ={n:set(int(v) for line in ls for v in re.findall(r'label %(\d+)',line)) for n,ls in B.items()}
parents={n:set() for n in B}
for n,vs in succ.items():
    for v in vs:parents[v].add(n)
ancestors=set();q=[60811]
while q:
    n=q.pop()
    if n in ancestors:continue
    ancestors.add(n);q.extend(parents[n])
candidate_data=json.loads(a.candidates.read_text());out=[]
for candidate in candidate_data['candidates']:
    memory=[g for g in candidate['guards'] if g['kind']=='last stores on one path']
    assert len(memory)==1
    guard=memory[0]
    cell,packed,shift=guard['cell'],guard['packed'],guard['shift']
    ps,ts,uses,escapes=events(cell,packed,shift)
    assert not escapes
    payload_store=tuple(guard['payload_store']);tag_store=tuple(guard['tag_store'])
    assert payload_store[0]==tag_store[0]
    start=payload_store[0];read=guard['read_block']
    anchor_ps=next(v for i,v in ps[start] if i==payload_store[1])
    anchor_ts=next(n for i,v,n in ts[start] if i==tag_store[1])
    assert anchor_ps=='%1297' and anchor_ts==('constant',6)
    read_index=next(i for i,line in enumerate(B[read]) if re.search(r'load volatile ptr, ptr '+re.escape(cell)+r',',line))
    incoming={int(k):v for k,v in candidate['required_incoming_edges'].items()}
    required=sorted(set(incoming)|{read,start})
    bit={n:1<<i for i,n in enumerate(required)};full=(1<<len(required))-1
    actions={}
    for n in set(ps)|set(ts)|{read}:
        rows=[(i,'payload',(n,i)==payload_store) for i,v in ps.get(n,[])]
        rows += [(i,'tag',(n,i)==tag_store) for i,v,t in ts.get(n,[])]
        if n==read:rows.append((read_index,'read',None))
        actions[n]=sorted(rows)
    work=deque([(None,False,False,False,0,None)]);seen={};previous={};found=None;visited=0;killed=Counter()
    while work:
        n,pvalid,tvalid,matched,mask,parent=work.popleft()
        mask|=bit.get(n,0)
        for i,kind,value in actions.get(n,[]):
            if kind=='payload':pvalid=value
            elif kind=='tag':tvalid=value
            else:matched=pvalid and tvalid
        key=n,pvalid,tvalid,matched
        masks=seen.setdefault(key,[])
        if any(old|mask==old for old in masks):continue
        masks[:]=[old for old in masks if old|mask!=mask];masks.append(mask)
        visited+=1
        state=n,pvalid,tvalid,matched,mask
        previous[state]=parent
        if n==60811 and matched and mask==full:found=state;break
        for v in succ[n]:
            if v not in ancestors or v in incoming and incoming[v]!=n:continue
            work.append((v,pvalid,tvalid,matched,mask,state))
        if visited>1000000:break
    path=[]
    if found:
        state=found
        while state is not None:
            path.append(state[0]);state=previous[state]
        path.reverse()
    bounded_out=visited>1000000
    out.append(dict(C_value=candidate['C_value'],A_value='%1297',A_tag=6,
                    visited=visited,required_blocks=required,killed=dict(killed),
                    status='open scalar branch conditions' if found else 'analysis size limit' if bounded_out else 'excluded by paired last-store CFG constraints',
                    cfg_path=path,semantic_feasibility_proved=False))
result=dict(request='post-LSEu4v',candidates=out,excluded=sum(r['status'].startswith('excluded') for r in out),
            open=sum(r['status']=='open scalar branch conditions' for r in out))
a.output.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(excluded=result['excluded'],open=result['open'],visited=[r['visited'] for r in out],path_lengths=[len(r['cfg_path']) for r in out])))
