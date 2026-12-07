import gzip,re,json,collections,sys
from pathlib import Path
functions=[];f=None;b=None;index=0
with gzip.open(sys.argv[1],'rt',errors='replace') as stream:
 for lineno,line in enumerate(stream,1):
  m=re.match(r'# Machine code for function (.*?):',line)
  if m:
   f=dict(function=m[1],objects={},blocks={},pinned=set(),unknown=[],opcodes=collections.Counter());functions.append(f);index=0;b=None;continue
  if f is None:continue
  m=re.match(r'\s+fi#(\d+): size=(\d+), align=(\d+)',line)
  if m:
   i,size,align=map(int,m.groups());f['objects'][i]=dict(id=i,bytes=size,alignment=align);continue
  m=re.match(r'bb\.(\d+)',line)
  if m:b=dict(id=int(m[1]),header=line.strip(),succ=[],events=[]);f['blocks'][b['id']]=b;continue
  if b is None:continue
  if line.strip().startswith('successors:'):
   b['succ']=list(map(int,re.findall(r'%bb\.(\d+)',line.split(';')[0])));continue
  if re.match(r'\s+(?:\$r\d+ = |[A-Z][A-Za-z_0-9]* )',line):index+=1
  code=line.split(', debug-location')[0].split(' :: ')[0].strip()
  slots=list(map(int,re.findall(r'%stack\.(\d+)',code)))
  if not slots:continue
  opcode=code.split(' = ')[-1].split()[0];f['opcodes'][opcode]+=1
  m=re.match(r'(?:LD|ST)([BHWD])',opcode)
  match=re.search(r'%stack\.(\d+), (-?\d+)',code)
  if m and match and len(slots)==1:
   i,off=map(int,match.groups());size={'B':1,'H':2,'W':4,'D':8}[m[1]]
   if i not in f['objects'] or off<0 or off+size>f['objects'][i]['bytes']:
    f['pinned'].update(slots);f['unknown'].append(dict(instruction=index,log_line=lineno,operation=code[:160]));continue
   b['events'].append((index,lineno,i,off,size,opcode.startswith('ST')))
  elif 'LIFETIME' not in opcode and not opcode.startswith('DBG_'):
   f['pinned'].update(slots)
   if len(f['unknown'])<20:f['unknown'].append(dict(instruction=index,log_line=lineno,operation=code[:160]))
results=[]
for f in functions:
 objects=f['objects'];base={};n=0
 for i,o in objects.items():base[i]=n;n+=o['bytes']
 masks={i:((1<<o['bytes'])-1)<<base[i] for i,o in objects.items()}
 pinned=0
 for i in f['pinned']:pinned|=masks.get(i,0)
 blocks=f['blocks']
 for b in blocks.values():
  use=kill=0;events=[]
  for ins,line,i,off,size,store in b['events']:
   mask=((1<<size)-1)<<(base[i]+off)
   events.append((ins,line,i,mask,store))
   if store:kill|=mask
   else:use|=mask&~kill
  b.update(use=use,kill=kill,events=events,livein=0,liveout=0)
 print('parsed', f['function'], 'blocks', len(blocks), flush=True)
 predecessors={i:[] for i in blocks}
 for b in blocks.values():
  for successor in b['succ']:predecessors[successor].append(b['id'])
 work=collections.deque(reversed(list(blocks)));queued=set(blocks);iterations=0
 while work:
  key=work.popleft();queued.remove(key);b=blocks[key];iterations+=1
  out=0
  for successor in b['succ']:out|=blocks[successor]['livein']
  incoming=b['use']|(out&~b['kill'])
  if incoming!=b['livein']:
   for predecessor in predecessors[key]:
    if predecessor not in queued:work.append(predecessor);queued.add(predecessor)
  b.update(livein=incoming,liveout=out)
 print('dataflow', f['function'], 'worklist_visits', iterations, flush=True)
 peak=None;exact_peak=None
 def record(live,b,ins,line,position,object_bytes):
  global peak,exact_peak
  direct=live&~pinned; all_live=live|pinned
  if peak is not None and object_bytes<=peak['live_object_bytes'] and direct.bit_count()<=exact_peak['direct_only_live_bytes']:return
  item=dict(block=b['id'],ir_block=b['header'],instruction=ins,log_line=line,position=position,live_bytes=all_live.bit_count(),direct_only_live_bytes=direct.bit_count(),objects=[dict(**o,live_bytes=(all_live&masks[i]).bit_count(),pinned=i in f['pinned']) for i,o in objects.items() if all_live&masks[i]])
  item['live_object_bytes']=sum(o['bytes'] for o in item['objects'])
  if peak is None or item['live_object_bytes']>peak['live_object_bytes']:peak=item
  if exact_peak is None or direct.bit_count()>exact_peak['direct_only_live_bytes']:exact_peak=item
 for b in blocks.values():
  live=b['liveout'];full=live|pinned
  object_bytes=sum(o['bytes'] for i,o in objects.items() if full&masks[i])
  for ins,line,i,mask,store in reversed(b['events']):
   record(live,b,ins,line,'after',object_bytes)
   was=bool((live|pinned)&masks[i])
   live=(live&~mask) if store else (live|mask)
   now=bool((live|pinned)&masks[i])
   object_bytes+=(int(now)-int(was))*objects[i]['bytes']
   record(live,b,ins,line,'before',object_bytes)
 results.append(dict(function=f['function'],method='backward byte read/write liveness over machine CFG; address-taken or unmodeled objects pinned throughout; object allocation peak is an upper bound, direct-only byte peak excludes pinned objects; this is CFG may-liveness of current values, before rematerialization',blocks=len(blocks),iterations=iterations,object_count=len(objects),object_bytes=n,pinned_objects=sorted(f['pinned']),pinned_bytes=pinned.bit_count(),stack_opcodes=dict(f['opcodes']),unmodeled_witnesses=f['unknown'],peak=peak,direct_only_peak=exact_peak))
Path(sys.argv[2]).write_text(json.dumps(dict(input=sys.argv[1],functions=results),indent=2)+'\n')
for r in results: print(json.dumps(dict(function=r['function'],objects=r['object_count'],pinned_bytes=r['pinned_bytes'],object_peak=r['peak']['live_object_bytes'],direct_only_live_bytes=r['direct_only_peak']['direct_only_live_bytes'],instruction=r['peak']['instruction'])))
