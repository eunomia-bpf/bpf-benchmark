"""Refine guarded CFG candidates with path-specific bitvector constraints.

Unknown loads and calls are independent symbolic values. Only proved inconsistent
edge conjunctions are excluded. SAT means an abstract path, not source feasibility.
"""
import argparse, ast, json, re, sys
from pathlib import Path
from collections import deque, Counter
from functools import lru_cache
import z3
ap=argparse.ArgumentParser()
ap.add_argument('--source',type=Path,required=True)
ap.add_argument('--bits-source',type=Path,required=True)
ap.add_argument('--candidates',type=Path,required=True)
ap.add_argument('--output',type=Path,required=True)
ap.add_argument('--iterations',type=int,default=12)
ap.add_argument('--seed',type=Path)
a=ap.parse_args()
J=json.loads(a.source.read_text());D=J['defs']
B={int(k) if k!='null' else None:v for k,v in J['blocks'].items()}
def op(v):return D.get(v,{}).get('operation','').split(', !')[0]
module=ast.parse(a.bits_source.read_text())
functions=[n for n in module.body if isinstance(n,ast.FunctionDef) and n.name in ['bits','events']]
exec(compile(ast.fix_missing_locations(ast.Module(body=functions,type_ignores=[])),'retained-bit-functions','exec'))
succ={n:sorted(set(int(v) for line in ls for v in re.findall(r'label %(\d+)',line))) for n,ls in B.items()}
parents={n:set() for n in B}
for n,vs in succ.items():
 for v in vs:parents[v].add(n)
ancestors=set();q=[60811]
while q:
 n=q.pop()
 if n in ancestors:continue
 ancestors.add(n);q.extend(parents[n])

def solve(path):
 if len(path)!=len(set(path)):return dict(status='open repeated-block path')
 pred=dict(zip(path[1:],path));cache={};active=set();unsupported=Counter()
 def ev(v,w):
  v=v.strip()
  if v in ['true','false']:return z3.BitVecVal(int(v=='true'),w),set()
  if re.fullmatch(r'-?\d+',v):return z3.BitVecVal(int(v),w),set()
  if v=='null':return z3.BitVecVal(0,w),set()
  key=(v,w)
  if key in cache:return cache[key]
  if key in active:return z3.BitVec('cycle_'+v,w),set()
  active.add(key);s=op(v);deps=set()
  def sub(x,width=w):
   value,ds=ev(x,width);deps.update(ds);return value
  out=None
  m=re.match(r'phi (i\d+|ptr) (.*)',s)
  if m:
   n=D[v]['block'];p=pred.get(n,'missing');arms={int(p):x for x,p in re.findall(r'\[ (.*?), %(\d+) \]',m[2])}
   if p in arms:out=sub(arms[p]);deps.add((p,n))
  m=re.fullmatch(r'freeze (?:i\d+|ptr) (.+)',s)
  if m:out=sub(m[1])
  m=re.fullmatch(r'(ptrtoint|inttoptr|trunc|zext|sext) (i\d+|ptr) (.+) to (i\d+|ptr)',s)
  if m:
   sw=64 if m[2]=='ptr' else int(m[2][1:]);x=sub(m[3],sw)
   out=z3.Extract(w-1,0,x) if w<sw else z3.SignExt(w-sw,x) if m[1]=='sext' else z3.ZeroExt(w-sw,x)
  m=re.fullmatch(r'(add|sub|mul|and|or|xor|shl|lshr|ashr|urem) (?:(?:nuw|nsw|exact) )*(i\d+) ([^,]+), (.+)',s)
  if m:
   width=int(m[2][1:]);x=sub(m[3],width);y=sub(m[4],width)
   out={'add':lambda:x+y,'sub':lambda:x-y,'mul':lambda:x*y,'and':lambda:x&y,'or':lambda:x|y,'xor':lambda:x^y,'shl':lambda:x<<y,'lshr':lambda:z3.LShR(x,y),'ashr':lambda:x>>y,'urem':lambda:z3.URem(x,y)}[m[1]]()
  m=re.fullmatch(r'icmp (\w+) (i\d+|ptr) ([^,]+), (.+)',s)
  if m:
   width=64 if m[2]=='ptr' else int(m[2][1:]);x=sub(m[3],width);y=sub(m[4],width)
   test={'eq':lambda:x==y,'ne':lambda:x!=y,'ult':lambda:z3.ULT(x,y),'ule':lambda:z3.ULE(x,y),'ugt':lambda:z3.UGT(x,y),'uge':lambda:z3.UGE(x,y),'slt':lambda:x<y,'sle':lambda:x<=y,'sgt':lambda:x>y,'sge':lambda:x>=y}[m[1]]()
   out=z3.If(test,z3.BitVecVal(1,1),z3.BitVecVal(0,1))
  m=re.fullmatch(r'select i1 ([^,]+), (i\d+|ptr) ([^,]+), (?:i\d+|ptr) (.+)',s)
  if m:out=z3.If(sub(m[1],1)==1,sub(m[3]),sub(m[4]))
  if out is None:
   unsupported[s.split()[0] if s else 'external']+=1
   out=z3.BitVec('unknown_'+v,w);deps=set()
  active.remove(key);cache[key]=(z3.simplify(out),deps);return cache[key]
 solver=z3.Solver();solver.set(timeout=20000);constraints={};branches=[]
 for n,target in zip(path,path[1:]):
  term=next((l for l in B[n] if l.startswith('br i1 ')),None)
  if not term:continue
  m=re.match(r'br i1 ([^,]+), label %(\d+), label %(\d+)',term);v=m[1];truth=target==int(m[2]);x,deps=ev(v,1)
  deps=deps|{(n,target)};name='branch_'+str(n);expr=x==int(truth)
  solver.assert_and_track(expr,name);constraints[name]=dict(block=n,target=target,value=v,truth=truth,definition=op(v),expression=str(z3.simplify(expr)),dependencies=sorted(deps,key=str))
  branches.append(name)
 result=solver.check()
 row=dict(status=str(result),branches=len(branches),unsupported=dict(unsupported))
 if result==z3.unsat:
  core=[constraints[str(v)] for v in solver.unsat_core()];edges=set(tuple(e) for c in core for e in c['dependencies'])
  row.update(core=core,excluded_edge_conjunction=sorted(edges,key=str))
 elif result==z3.unknown:row['reason']=solver.reason_unknown()
 return row

@lru_cache(None)
def ancestors_of(n):
 reached=set();todo=[n]
 while todo:
  v=todo.pop()
  if v in reached:continue
  reached.add(v);todo.extend(parents[v])
 return reached

def search(candidate,nogoods):
 guard=next(g for g in candidate['guards'] if g['kind']=='last stores on one path')
 cell,packed,shift=guard['cell'],guard['packed'],guard['shift'];ps,ts,uses,escapes=events(cell,packed,shift)
 assert not escapes
 payload_store=tuple(guard['payload_store']);tag_store=tuple(guard['tag_store']);start=payload_store[0];read=guard['read_block']
 read_index=next(i for i,l in enumerate(B[read]) if re.search(r'load volatile ptr, ptr '+re.escape(cell)+r',',l))
 incoming={int(k):v for k,v in candidate['required_incoming_edges'].items()}
 required=sorted(set(incoming)|{read,start});bit={n:1<<i for i,n in enumerate(required)};full=(1<<len(required))-1
 actions={}
 for n in set(ps)|set(ts)|{read}:
  rows=[(i,'payload',(n,i)==payload_store) for i,v in ps.get(n,[])]+[(i,'tag',(n,i)==tag_store) for i,v,t in ts.get(n,[])]
  if n==read:rows.append((read_index,'read',None))
  actions[n]=sorted(rows)
 edge_bits={};ngfull=[]
 for i,ng in enumerate(nogoods):
  ngfull.append((1<<len(ng))-1)
  for k,e in enumerate(ng):edge_bits.setdefault(tuple(e),[]).append((i,1<<k))
 work=deque([(None,False,False,False,0,(0,)*len(nogoods),None)]);seen={};previous={};visited=0
 while work:
  n,pv,tv,matched,mask,history,parent=work.popleft();mask|=bit.get(n,0)
  for i,kind,value in actions.get(n,[]):
   if kind=='payload':pv=value
   elif kind=='tag':tv=value
   else:matched=pv and tv
  key=n,pv,tv,matched,history;masks=seen.setdefault(key,[])
  if any(old|mask==old for old in masks):continue
  masks[:]=[old for old in masks if old|mask!=mask];masks.append(mask)
  visited+=1;state=n,pv,tv,matched,mask,history;previous[state]=parent
  if n==60811 and matched and mask==full:
   path=[]
   while state is not None:path.append(state[0]);state=previous[state]
   return dict(status='path',visited=visited,path=list(reversed(path)))
  for v in succ[n]:
   if v not in ancestors or v in incoming and incoming[v]!=n:continue
   h=list(history)
   for i,b in edge_bits.get((n,v),[]):
    if h[i]>=0:h[i]|=b
   if any(x==f for x,f in zip(h,ngfull)):continue
   for i,ng in enumerate(nogoods):
    if h[i]<0:continue
    if any(not h[i]&(1<<k) and v not in ancestors_of(e[0]) for k,e in enumerate(ng)):h[i]=-1
   work.append((v,pv,tv,matched,mask,tuple(h),state))
  if visited>1000000:return dict(status='search size limit',visited=visited)
 return dict(status='excluded by guarded CFG and proved edge conjunctions',visited=visited)

out=dict(request='post-LSEu4v',semantics='unknown loads/calls overapproximation',candidates=[])
shared_nogoods=[]
if a.seed:
 for row in json.loads(a.seed.read_text())['candidates']:
  for record in row['iterations']:
   ng=record.get('constraints',{}).get('excluded_edge_conjunction')
   if ng and ng not in shared_nogoods:shared_nogoods.append(ng)
for candidate in json.loads(a.candidates.read_text())['candidates']:
 row=dict(C_value=candidate['C_value'],iterations=[]);out['candidates'].append(row);nogoods=list(shared_nogoods);row['initial_exclusions']=list(nogoods)
 for i in range(a.iterations):
  found=search(candidate,nogoods);record=dict(search=found);row['iterations'].append(record)
  if found['status']!='path':break
  checked=solve(found['path']);record['constraints']=checked
  if checked['status']!='unsat':break
  ng=checked['excluded_edge_conjunction'];assert ng and ng not in nogoods;nogoods.append(ng)
  print(json.dumps(dict(C_value=row['C_value'],iteration=i+1,status=checked['status'],core=[c['block'] for c in checked['core']],excluded_edges=len(ng))),flush=True)
  a.output.write_text(json.dumps(out,indent=2)+'\n')
 row['status']=row['iterations'][-1].get('constraints',row['iterations'][-1]['search'])['status']
 if row['status']=='unsat':row['status']='open refinement iteration limit'
 shared_nogoods=list(nogoods)
 a.output.write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps(dict(C_value=row['C_value'],status=row['status'],iterations=len(row['iterations']))),flush=True)
