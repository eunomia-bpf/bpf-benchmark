import gzip,re,struct,collections,json,sys
from pathlib import Path
sys.path.insert(0,'/workspaces/kprog-raw/xframe206')
from map_evidence import e,mapb,main
code=e.get_section_by_name(main).data()+e.get_section_by_name('.text').data();heads={};edges={}
N=len(code)//8
adj=[[] for _ in range(N)];rev=[[] for _ in range(N)]
backward={}
for n in range(N):
 op,reg,off,imm=struct.unpack_from('<BBhi',code,n*8)
 if op==0x95:targets=[]
 elif op&7 in (5,6) and op!=0x85:
  target=n+1+(imm if op==0x06 else off)
  targets=[target] if op in (0x05,0x06) else [target,n+1]
  if target<=n:backward[n]=target
 else:targets=[n+(2 if op==0x18 else 1)]
 for target in targets:
  if 0<=target<N:adj[n].append(target);rev[target].append(n)
seen=set();order=[]
for root in range(N):
 if root in seen:continue
 stack=[(root,False)]
 while stack:
  n,done=stack.pop()
  if done:order.append(n);continue
  if n in seen:continue
  seen.add(n);stack.append((n,True))
  for dst in adj[n]:
   if dst not in seen:stack.append((dst,False))
components={};cid=0
for root in reversed(order):
 if root in components:continue
 components[root]=cid;stack=[root]
 while stack:
  n=stack.pop()
  for dst in rev[n]:
   if dst not in components:components[dst]=cid;stack.append(dst)
 cid+=1
for n,target in backward.items():
 if components[n]==components[target]:edges[n]=target;heads.setdefault(target,[]).append(n)
c=collections.Counter();samples=collections.defaultdict(list);states=collections.defaultdict(lambda:collections.defaultdict(collections.Counter));pat=re.compile(r'^(\d+): (.*)')
with open('/workspaces/kprog-raw/xframe206/diagnostic/full-state.log',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m: continue
  n=int(m[1])
  if n not in heads:continue
  if m[2].startswith('('):c[n]+=1
  state=line.split(';',1)[1].strip() if ';' in line else (m[2] if not m[2].startswith('(') else '')
  for z in re.finditer(r'(?<!\w)(R\d+|fp-\d+)=(.*?)(?= (?:R\d+|fp-\d+)=|$)',state):states[n][z[1]][z[2]]+=1
  if state and state not in samples[n] and len(samples[n])<8:samples[n].append(state)
rows=[]
for n,count in c.most_common():
 rows.append(dict(**mapb(n),true_cyclic_head=True,visits=count,backedges=heads[n],differing={k:dict(v) for k,v in states[n].items() if len(v)>1},observed={k:dict(v) for k,v in states[n].items()},samples=samples[n]))
Path('/workspaces/kprog-raw/xframe206/all-section-loop-heads.json').write_text(json.dumps(rows,indent=2)+'\n')
for r in rows[:12]:print('B',r['B'],'P',r.get('P'),'visits',r['visits'],'backedges',r['backedges'],'varying',list(r['differing']))
