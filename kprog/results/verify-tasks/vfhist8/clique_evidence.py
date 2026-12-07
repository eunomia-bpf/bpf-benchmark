import gzip,json,re,hashlib
from pathlib import Path
raw=Path('/workspaces/kprog-raw/vfhist8')
graph=json.load(gzip.open(raw/'main-interference.json.gz','rt'));clique=json.loads((raw/'clique.json').read_text());ids=[w['web'] for w in clique['webs']]
mask=sum(1<<w for w in ids)
assert all((mask & ~(1<<w)) & ~graph['neighbors'][w]==0 for w in ids)
access=json.load(gzip.open('/workspaces/kprog-raw/vfhist6/frame-accesses.json.gz','rt'))['accesses']
e=[]
for member in clique['webs']:
 s=str(member['slot']);sites=access[s]
 e.append(dict(member=member,object_instruction_contexts=[{k:x.get(k) for k in ['block','index','instruction','source_line','native_pc']} for x in sites[:2]],context_scope='Original object access contexts; web-specific membership is recorded in the retained interference graph.'))
out=dict(clique_bytes=clique['bytes'],clique_webs=len(ids),edge_count=len(ids)*(len(ids)-1)//2,all_edges_checked=True,pinned_bytes=9,aligned_aggregate_bytes=(clique['bytes']+7)//8*8,minimum_frame_for_current_aggregate_layout=528,graph_sha256=hashlib.sha256((raw/'main-interference.json.gz').read_bytes()).hexdigest(),members=e)
(raw/'clique-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ['clique_bytes','clique_webs','edge_count','all_edges_checked','minimum_frame_for_current_aggregate_layout']}))
