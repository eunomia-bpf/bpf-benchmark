"""Extract residual guarded map-origin candidates and reject CFG contradictions.

Surviving conjunctions remain obligations: reaching-store and scalar conditions
must still be solved together. Structural reachability is not feasibility.
"""
import argparse
from collections import deque
import json
from pathlib import Path
import re

ap=argparse.ArgumentParser()
ap.add_argument('--source',type=Path,required=True)
ap.add_argument('--frontier',type=Path,required=True)
ap.add_argument('--output',type=Path,required=True)
a=ap.parse_args()
j=json.loads(a.source.read_text())
g=json.loads(a.frontier.read_text()); nodes=g['nodes']
b={int(k) if k!='null' else None:v for k,v in j['blocks'].items()}
succ={n:set(int(v) for line in lines for v in re.findall(r'label %(\d+)',line)) for n,lines in b.items()}

def shortest(root,predicate):
    q=deque([root]);parent={root:None};hits=[]
    while q:
        i=q.popleft()
        if predicate(nodes[i]):
            chain=[];cursor=i
            while parent[cursor] is not None:
                prev, edge=parent[cursor];chain.append(edge);cursor=prev
            hits.append(dict(node=i,leaf=nodes[i],guards=list(reversed(chain))))
        for edge in nodes[i]['edges']:
            child=edge['child']
            if child not in parent:
                parent[child]=(i,edge['guard']);q.append(child)
    return hits

A=shortest(g['roots'][1]['root'],lambda n:n['payload']=='%1297' and n['tag']==['constant',6] and not n['edges'])
C=shortest(g['roots'][2]['root'],lambda n:n['kind']=='constant payload' and n['tag']==['constant',4])
assert len(A)==1 and len(C)==5
rows=[]
for cp in C:
    guards=A[0]['guards']+cp['guards']
    incoming={60756:60753,60762:60756,60773:60762};conditions={};conflicts=[];events={60756,60762}
    for guard in guards:
        if guard['kind']=='incoming edge':
            block=guard['block'];pred=guard['predecessor']
            if block in incoming and incoming[block]!=pred:conflicts.append(dict(kind='incoming edge',block=block,predecessors=[incoming[block],pred]))
            incoming[block]=pred;events.update([block,pred])
        elif guard['kind']=='condition':
            value=guard['value'];truth=guard['truth']
            if value in conditions and conditions[value]!=truth:conflicts.append(dict(kind='condition',value=value))
            conditions[value]=truth
        elif guard['kind']=='last stores on one path':
            events.update([guard['read_block'],guard['payload_store'][0],guard['tag_store'][0]])
        elif guard['kind']=='last tag store':
            events.update([guard['read_block'],guard['store'][0]])
    reachable=set();q=[None]
    while q:
        n=q.pop()
        if n in reachable:continue
        reachable.add(n)
        q.extend(v for v in succ[n] if v not in incoming or incoming[v]==n)
    missing=events-reachable
    row=dict(A_leaf=A[0]['node'],A_payload='%1297',A_tag=6,C_leaf=cp['node'],C_value=cp['leaf']['value'],
             guards=guards,required_incoming_edges=incoming,guard_conflicts=conflicts,
             unreachable_required_blocks=sorted(v for v in missing if v is not None),
             status='excluded by CFG constraints' if conflicts or missing else 'open joint source conditions and last-store constraints')
    rows.append(row)
result=dict(request='post-LSEu4v',map_source=j['defs']['%1297'],candidates=rows,
            excluded=sum(r['status']=='excluded by CFG constraints' for r in rows),
            open=sum(r['status']!='excluded by CFG constraints' for r in rows),
            semantic_feasibility_proved=False)
a.output.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(candidates=len(rows),excluded=result['excluded'],open=result['open'],guard_counts=[len(r['guards']) for r in rows])))
