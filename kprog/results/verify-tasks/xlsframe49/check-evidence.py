"""Check source identity, concrete store pairs, graph closure and operand bounds."""
from pathlib import Path
from collections import Counter,deque
import argparse,json,hashlib,re,ast
ap=argparse.ArgumentParser()
ap.add_argument('--source',type=Path,required=True)
ap.add_argument('--frontiers',type=Path,required=True)
ap.add_argument('--graph',type=Path,required=True)
ap.add_argument('--output',type=Path,required=True)
a=ap.parse_args()
J=json.loads(a.source.read_text());D=J['defs']; B={int(k) if k!='null' else None:v for k,v in J['blocks'].items()}
F=json.loads(a.frontiers.read_text());G=json.loads(a.graph.read_text())
sha=hashlib.sha256(a.source.read_bytes()).hexdigest();assert F['source_sha256']==G['source_sha256']==sha
helpers=ast.parse((Path(__file__).parent/'frontiers.py').read_text())
from functools import lru_cache
exec(compile(ast.Module(body=[n for n in helpers.body if isinstance(n,ast.FunctionDef) and n.name in ('op','bits')],type_ignores=[]),'<bit-projection>','exec'))
pairs=0
for f in F['frontiers']:
 assert not f['entries_without_pair'] and not f['escapes']
 _,packed,shift,width,t=f['tag'];assert width==4
 for s in f['pairs']:
  pb,pi=s['payload_store'];tb,ti=s['tag_store']
  assert pb==tb
  assert re.fullmatch(r'store volatile ptr '+re.escape(s['payload'])+r', ptr '+re.escape(f['cell'])+r', align 8(?:,.*)?',B[pb][pi])
  assert re.fullmatch(r'store(?: volatile)? i64 '+re.escape(s['tag_value'])+r', ptr '+re.escape(packed)+r', align 8(?:,.*)?',B[tb][ti])
  assert list(bits(s['tag_value'],shift,4))==s['nibble']
  assert not any(re.fullmatch(r'store volatile ptr .*?, ptr '+re.escape(f['cell'])+r', align 8(?:,.*)?',l) for l in B[pb][min(pi,ti)+1:max(pi,ti)])
  pairs+=1

def freeze(x):return tuple(map(freeze,x)) if isinstance(x,list) else x
ix={(freeze(n['tag']),n['payload'],n.get('offset',0)):n for n in G['nodes']}
assert len(ix)==len(G['nodes'])
for n in G['nodes']:
 for child in n['children']:assert freeze(child) in ix

def summarize(k):
 todo=[k];seen=set();constants=set();opens=set();indegree=Counter()
 while todo:
  k=todo.pop()
  if k in seen:continue
  seen.add(k);n=ix[k]
  if n['status']=='full-width constant':constants.add(n['expression'])
  if n['status']=='open full-width value':opens.add(n['payload'])
  todo.extend(freeze(child) for child in n['children'])
 for k in seen:
  for child in ix[k]['children']:indegree[freeze(child)]+=1
 q=deque(k for k in seen if indegree[k]==0);removed=0
 while q:
  k=q.popleft();removed+=1
  for raw_child in ix[k]['children']:
   child=freeze(raw_child);indegree[child]-=1
   if indegree[child]==0:q.append(child)
 return dict(nodes=len(seen),constants=sorted(constants),open_values=sorted(opens),acyclic=removed==len(seen),interval=[min(constants),max(constants)] if not opens and constants else None)
second=summarize((('value','%60500',0,4),'%60501',0))
assert second['acyclic'] and not second['open_values']
assert second['constants']==[-224,-192,-172,-88,-80]
first=summarize((('value','%43959',0,4),'%43957',0))
wanted=['%.0..0..0..0.15719','%.0..0..0..0.15712','%.0..0..0..0.15708','%.0..0..0..0.15675','%.0..0..0..0.15676','%.0..0..0..0.15678']
findex={f['value']:f for f in F['frontiers']}
six={v:summarize((freeze(findex[v]['tag']),v,0)) for v in wanted}
assert len(six)==6 and first['acyclic'] and not first['open_values']
assert first['constants']==[0,96,352,793,4328]
assert all(s['acyclic'] and s['constants']==first['constants'] and not s['open_values'] for s in six.values())
assert G['guarded_addition']==dict(value='%2490',scalar=3976,dominating_edge=[1846,1849],edge_removed_reaches_use=False)
# Independently check the guarding phi: only its true arms carry 3976.
phi_ptr={int(p):v for v,p in re.findall(r'\[ (.*?), %(\d+) \]',op('%1847'))}
phi_guard={int(p):v for v,p in re.findall(r'\[ (.*?), %(\d+) \]',op('%1848'))}
assert phi_ptr.keys()==phi_guard.keys()
assert {v for p,v in phi_ptr.items() if phi_guard[p]=='true'}=={'inttoptr (i64 3976 to ptr)'}
report=dict(source_sha256=sha,paired_stores_checked=pairs,graph_edges_closed=True,second_operand=second,first_operand=first,six_cell1001=six,full_sum_equality_proved=False,full_sum_interval_proved=False)
a.output.write_text(json.dumps(report,indent=2)+'\n')
print('checked',pairs,'paired stores; graph closed; second operand interval',second['interval'])
print('first operand open values',first['open_values'],'six cell1001 summaries',len(six))
