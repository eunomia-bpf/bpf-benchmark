from pathlib import Path
import json,re,collections,resource
resource.setrlimit(resource.RLIMIT_AS,(6*1024**3,6*1024**3))
R=Path('/workspaces/kprog-raw/xspill/spill-origins')
def normal(r):return r.replace('$w','$r')
for p in sorted(R.glob('post*.json')):
 x=json.loads(p.read_text());preds=collections.defaultdict(set);last=collections.defaultdict(dict);definitions={};ir=collections.defaultdict(list);body=False;block=None
 for n,l in enumerate(Path(x['mir']).open(),1):
  if not body:
   if '!dbg !' in l and not l.lstrip().startswith('!'):
    m=re.search(r'!dbg !(\d+)',l)
    if m:ir[m[1]].append(dict(mir_line=n,ir=l.strip()))
   if l.startswith('body:'):body=True
   continue
  m=re.match(r'  bb\.(\d+)',l)
  if m:block=m[1];continue
  if block is None:continue
  if l.strip().startswith('successors:'):
   for dst in re.findall(r'%bb\.(\d+)',l):preds[dst].add(block)
  regs=[]
  m=re.match(r'    (?:(?:dead|renamable|early-clobber) )*(\$[rw]\d+) =',l)
  if m:regs.append(normal(m[1]))
  if l.strip().startswith('INLINEASM'):
   if '&""' in l or '&"$0 = $0"' in l:continue
   regs.extend(normal(r) for r in re.findall(r'(?<!-)\bdef (\$[rw]\d+)',l))
  if re.match(r'    (JAL|CALL)',l):regs.extend('$r'+str(i) for i in range(6))
  regs.extend(normal(r) for r in re.findall(r'implicit-def(?: dead)? (\$[rw]\d+)',l))
  if regs:
   dl=re.search(r'debug-location !(\d+)',l);dl=dl[1] if dl else None
   definitions[n]=dict(mir_line=n,block=block,machine=l.strip(),debug_location=dl,ir_candidates=ir.get(dl,[]))
   for r in regs:last[block][r]=n
 registry={};summary=collections.Counter();cache={}
 for slot in x['slots']:
  f=slot['first_store']
  if not f or f['category']!='incoming-block-value':continue
  reg=re.search(r'\$[rw]\d+',f['store']);b=re.search(r'bb\.(\d+)',f['block'])
  if not reg or not b:continue
  r=normal(reg[0]);start=b[1];key=(start,r)
  if key not in cache:
   queue=list(preds[start]);visited=set();reaching=set();entries=set()
   while queue:
    b=queue.pop()
    if b in visited:continue
    visited.add(b)
    if r in last[b]:reaching.add(last[b][r]);continue
    if not preds[b]:entries.add(b)
    queue.extend(preds[b]-visited)
   cache[key]=(sorted(reaching),sorted(entries))
  reaching,entries=cache[key]
  slot['incoming_reaching_definitions']=reaching;slot['incoming_entry_blocks']=entries
  cats=set()
  for n in reaching:
   d=definitions[n];registry[str(n)]=d;s=d['machine']
   if re.search(r'= (?:MOV_ri(?:_32)?|LD_imm64) -?\d+',s):cat='constant'
   elif 'kprog_unspecified_input' in s:cat='unspecified-input-load'
   elif 'INLINEASM' in s:cat='inline-asm-result'
   elif '= ' in s:cat='computed-'+re.sub(r'^(?:nuw |nsw |exact )*','',s.split(' = ',1)[1]).split()[0]
   elif re.match(r'(JAL|CALL)',s):cat='call-clobber-or-return'
   else:cat='other'
   cats.add(cat)
  if entries:cats.add('function-entry')
  summary[','.join(sorted(cats)) or 'unresolved-cycle']+=slot['size']
 x['incoming_definition_registry']=registry;x['incoming_source_sets_bytes']=dict(summary.most_common())
 p.write_text(json.dumps(x,indent=2)+'\n');print(x['request'],summary.most_common(4),'producer endpoints',len(registry),flush=True)
(R/'incoming.done').write_text('done\n')
