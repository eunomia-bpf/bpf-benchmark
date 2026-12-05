from pathlib import Path
from collections import deque,Counter
import sys,re,gzip,json,time
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-atetframe48/kprog')
import verifier_shaping as v
R=Path('/workspaces/kprog-raw/atetframe48'); S=Path('/var/tmp/kprog-tmp/atetframe48'); reports=[]
for req in ['BZEDvA']:
 start=time.time();text=gzip.decompress(next((R/'mir').glob('*post-'+req+'*.mir.gz')).read_bytes()).decode();doc=next(d for d in text.split('\n---\n') if 'body:             |' in d);head,body=doc.split('body:             |',1)
 declarations={int(m[1]):m[0] for m in re.finditer(r'^  - \{ id: (\d+),[^\n]*type: spill-slot, offset: 0, size: 8, alignment: 8,[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n',head,re.M)}
 access=re.compile(r'\s*(?:(STD|STW32) (?:killed )?\$[rw](\d+), %stack\.(\d+), 0|(?:dead )?\$[rw](\d+) = (LDD|LDW32) %stack\.(\d+), 0)(?:, debug-location !\d+)?(?: :: .*)?')
 eligible=set(declarations);observed=set();lines=body.splitlines()
 for line in lines:
  refs=set(map(int,re.findall(r'%stack\.(\d+)',line)))
  if refs:
   m=access.fullmatch(line)
   if m:observed |= refs
   else:eligible-=refs
 slots=sorted(eligible&observed);index={s:i for i,s in enumerate(slots)};blocks={};current=None;events=[];parent=[];scalar=[];examples=[]
 def node(safe,example):
  i=len(parent);parent.append(i);scalar.append(safe);examples.append(example);return i
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def union(a,b):
  a=root(a);b=root(b)
  if a!=b:parent[b]=a
 for lineno,line in enumerate(lines):
  label=re.match(r'  bb\.(\d+)[^:]*:',line)
  if label:current=int(label[1]);blocks[current]=dict(events=[],succ=[],uses=0,kills=0);known=set();continue
  if current is None:continue
  b=blocks[current]
  if line.strip().startswith('successors:'):b['succ']=list(map(int,re.findall(r'%bb\.(\d+)',line)));continue
  m=access.fullmatch(line)
  if m:
   slot=int(m[3] or m[6]);i=index.get(slot)
   if i is not None:
    store=m[1] is not None;width=8 if (m[1] or m[5]) in ['STD','LDD'] else 4;mask=(3 if width==8 else 1)<<(2*i)
    nd=node(width==4 or int(m[2]) in known,dict(block=current,line=lineno,slot=slot,instruction=line.strip())) if store else -1
    event=dict(line=lineno,slot=slot,index=i,width=width,store=store,node=nd,block=current);events.append(event);b['events'].append(event)
    if store:b['kills']|=mask
    else:b['uses']|=mask&~b['kills']
  definition=re.match(r'\s*(?:dead )?\$([rw])(\d+) = (?:(?:nuw|nsw|exact) )*(\w+)(?: (.*))?',line)
  if definition:
   lane,rr,op,operands=definition.groups();rr=int(rr);operands=operands or '';before=set(known);known.discard(rr);sources=list(map(int,re.findall(r'\$[rw](\d+)',operands.split(', debug-location')[0])))
   safe=lane=='w' and (op.endswith('_32') or op in ['LDW32','LDB32','LDH32'])
   if op in ['COPY','MOV_rr']:safe=bool(sources) and sources[0] in before
   elif op in ['MOV_ri','LD_imm64']:safe=re.match(r'-?\d+(?:,|\s*$)',operands) is not None
   elif op in ['ADD_ri','SUB_ri','AND_ri','OR_ri','XOR_ri','SLL_ri','SRL_ri','SRA_ri','MOVSX_rr_8','MOVSX_rr_16']:safe=bool(sources) and sources[0] in before
   elif op in ['ADD_rr','SUB_rr','AND_rr','OR_rr','XOR_rr','SLL_rr','SRL_rr']:safe=len(sources)>=2 and all(r in before for r in sources[:2])
   if safe and 'undef ' not in operands:known.add(rr)
  for rr in re.findall(r'(?:implicit-def|\bdef|early-clobber) (?:dead )?\$[rw](\d+)',line):known.discard(int(rr))
 parents={n:[] for n in blocks}
 for n,b in blocks.items():
  for s in b['succ']:parents[s].append(n)
 before=dict.fromkeys(blocks,0);after=dict(before);q=deque(blocks);queued=set(q)
 while q:
  n=q.popleft();queued.remove(n);b=blocks[n];out=0
  for s in b['succ']:out|=before[s]
  after[n]=out;incoming=b['uses']|(out&~b['kills'])
  if incoming!=before[n]:
   before[n]=incoming
   for p in parents[n]:
    if p not in queued:q.append(p);queued.add(p)
 entries={};outgoing={}
 for n,b in blocks.items():
  live=before[n];state={}
  while live:
   bit=live&-live;live-=bit;lane=bit.bit_length()-1;state[lane]=node(True,dict(block=n,entry_lane=lane))
  entries[n]=dict(state)
  for e in b['events']:
   lanes=range(2*e['index'],2*e['index']+(2 if e['width']==8 else 1))
   if e['store']:
    for lane in lanes:state[lane]=e['node']
   else:
    ns=[state[lane] for lane in lanes];e['node']=ns[0]
    for x in ns[1:]:union(ns[0],x)
  outgoing[n]={lane:state[lane] for lane in state if after[n]&(1<<lane)}
 for n,state in entries.items():
  for lane,nd in state.items():
   if not parents[n]:scalar[nd]=False
   for p in parents[n]:union(nd,outgoing[p][lane])
 safety={};counts=Counter();members={}
 for i,safe in enumerate(scalar):
  rt=root(i);safety[rt]=safety.get(rt,True) and safe
 for e in events:
  rt=root(e['node']);counts[(e['slot'],rt)]+=1;members.setdefault(rt,[]).append(e)
 from provenance import classify
 safety,provenance=classify(lines,blocks,events,root,examples,parent)
 rows=[];mapping={};nextslot=max(map(int,re.findall(r'id: (\d+)',head)))+1
 for slot in slots:
  groups=[rt for s,rt in counts if s==slot];groups.sort(key=lambda rt:min(e['line'] for e in members[rt]))
  for j,rt in enumerate(groups):
   ev=[e for e in members[rt] if e['slot']==slot];width=max(e['width'] for e in ev);newslot=slot if j==0 else nextslot
   if j:nextslot+=1
   mapping[(slot,rt)]=newslot
   rows.append(dict(slot=slot,component=rt,scalar=safety[rt],context_tag=rt in provenance['context_components'],sp_alignment=rt in provenance['alignment_components'],width=width,storage=newslot,stores=sum(e['store'] for e in ev),reads=sum(not e['store'] for e in ev),first=ev[0]['line'],last=ev[-1]['line'],evidence=[examples[e['node']] for e in ev if e['store']][:2]))
  # Keep initial declaration and append independent definitions with their actual width.
  for rt in groups:
   dst=mapping[(slot,rt)];width=max(e['width'] for e in members[rt] if e['slot']==slot)
   decl=declarations[slot].replace('id: '+str(slot)+',','id: '+str(dst)+',',1).replace('size: 8, alignment: 8,','size: '+str(width)+', alignment: '+str(width)+',',1)
   if dst==slot:head=head.replace(declarations[slot],decl,1)
   else:head=head.replace('body:',decl+'body:',1) if 'body:' in head else head+decl
 for e in events:
  dst=mapping[(e['slot'],root(e['node']))];lines[e['line']]=re.sub(r'%stack\.'+str(e['slot'])+r'(?!\d)','%stack.'+str(dst),lines[e['line']])
 # New declarations belong to the MIR stack sequence, before the next top-level key.
 # Rebuild it from originals and append the newly created definitions there.
 extra=[]
 for row in rows:
  if row['storage']!=row['slot']:
   decl=declarations[row['slot']].replace('id: '+str(row['slot'])+',','id: '+str(row['storage'])+',',1).replace('size: 8, alignment: 8,','size: '+str(row['width'])+', alignment: '+str(row['width'])+',',1);extra.append(decl);head=head.replace(decl,'',1)
 end=max(head.index(decl)+len(decl) for decl in declarations.values() if decl in head) if any(d in head for d in declarations.values()) else 0
 head=head[:end]+''.join(extra)+head[end:]
 output=head+'body:             |'+'\n'.join(lines)+'\n';(S/(req+'.separate-ext.mir')).write_text((chr(10)+'---'+chr(10)).join(output if 'body:             |' in d else d for d in text.split(chr(10)+'---'+chr(10))));output,reused=v.reuse_frame_storage(output);outdocs=text.split('\n---\n');outdocs=[output if 'body:             |' in d else d for d in outdocs];(S/(req+'.split-ext.mir')).write_text(v.compact_mir_debug('\n---\n'.join(outdocs)))
 report=dict(request='post-'+req,slots=len(slots),components=len(rows),scalar_components=sum(r['scalar'] for r in rows),split_cells=sum(len({r['component'] for r in rows if r['slot']==s})>1 for s in slots),reused=len(reused),rows=rows,provenance=provenance,seconds=round(time.time()-start,2));reports.append(report);(R/'lifetimes-ext.json').write_text(json.dumps(reports,indent=2)+'\n');print(req,'slots',len(slots),'components',len(rows),'scalar',report['scalar_components'],'split',report['split_cells'],flush=True)
(R/'lifetimes-ext.rc').write_text('0\n')
