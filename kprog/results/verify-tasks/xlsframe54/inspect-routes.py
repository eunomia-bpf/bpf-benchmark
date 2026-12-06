"""Summarize independently replayed source-route certificates."""
import argparse, hashlib, json, re
from pathlib import Path
ap=argparse.ArgumentParser()
ap.add_argument('--source',type=Path,required=True)
ap.add_argument('--input',type=Path,required=True)
ap.add_argument('--replay',type=Path,required=True)
ap.add_argument('--output',type=Path,required=True)
a=ap.parse_args()
s=json.loads(a.source.read_text());j=json.loads(a.input.read_text());r=json.loads(a.replay.read_text())
assert r['source_sha256']==hashlib.sha256(a.source.read_bytes()).hexdigest()
constant=json.loads(a.replay.with_suffix('.single-checks.json').read_text())
known={json.dumps(c['edges']):c for c in constant['certificates']}
known.update({json.dumps(c['edges']):c for c in r['correlated']})
rows=[]
for c in j['candidates']:
 for number,i in enumerate(c['iterations'],1):
  check=i.get('constraints',{});path=i['search'].get('path',[])
  if check.get('status')!='unsat':continue
  edges=check['excluded_edge_conjunction'];proof=known[json.dumps(edges)]
  route_edges=list(map(list,zip(path,path[1:])))
  assert all(e in route_edges for e in edges)
  trace=[]
  incoming=dict(zip(path[1:],path))
  for v in proof['definitions']:
   d=s['defs'][v];op=d['operation'].split(', !')[0]
   match=re.fullmatch(r'phi (i\d+|ptr) (.*)',op)
   if match:
    parent=incoming[d['block']]
    arms={int(p):x for x,p in re.findall(r'\[ (.*?), %(\d+) \]',match[2])}
    trace.append(dict(value=v,block=d['block'],parent=parent,selected=arms[parent]))
  rows.append(dict(C_value=c['C_value'],iteration=number,feasible_in_source=False,
   basis='independently replayed contradictory source predicates',
   route_blocks=len(path),visited=i['search']['visited'],route_edges=route_edges,
   certificate_edges=edges,core=check['core'],phi_selections=trace,independent_check=proof))
a.output.write_text(json.dumps(dict(request='post-LSEu4v',source_sha256=r['source_sha256'],routes=rows),indent=2)+'\n')
print(json.dumps(dict(routes=len(rows),infeasible=len(rows),last_blocks=rows[-1]['route_blocks'] if rows else None)))
