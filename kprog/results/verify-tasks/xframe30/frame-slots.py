from pathlib import Path
import re,csv,json,collections
R=Path('/workspaces/kprog-raw/xframe30')
for p in Path('/var/tmp/kprog-tmp/xframe29-analysis').glob('*/*.packed.mir'):
 post=p.parent.name.rsplit('-post-',1)[-1]; text=p.read_text();head,body=text.split('body:             |',1)
 start=head.rfind('\nstack:'); end=head.find('\ncallSites:',start); stack=head[start:end if end>=0 else None]
 slots={int(m[1]):dict(slot=int(m[1]),kind=m[2],size=int(m[3]),reads=0,stores=0,first_line=None,last_line=None,first_block=None,last_block=None,classes=collections.Counter(),sources=collections.Counter(),literals=set()) for m in re.finditer(r'id: (\d+),[^}]*?type: (default|spill-slot),[^}]*?size: (\d+)',stack)}
 reg={};block='entry';cfg={};sequence={};parents=collections.defaultdict(set)
 bits={slot:1<<i for i,slot in enumerate(slots)}
 for n,line in enumerate(body.splitlines(),1):
  m=re.match(r'  (bb\.\d+)',line)
  if m:
   block=m[1];reg={};cfg[block]=[];sequence[block]=[]
  if line.lstrip().startswith('successors:'):
   cfg[block]=re.findall(r'%bb\.(\d+)',line)
   for target in cfg[block]:parents['bb.'+target].add(block)
  m=re.match(r'\s*(?:renamable )?\$([rw]\d+) = (.*)',line)
  if m:
   name,expr=m.groups();expr=re.sub(r'^(?:(?:nuw|nsw|exact) )+','',expr);op=expr.split(' ',1)[0];lit=re.match(r'MOV_ri(?:_32)? (-?\d+)',expr)
   src=re.search(r'COPY (?:killed )?\$([rw]\d+)',expr)
   value=('constant',int(lit[1]),expr) if lit else reg.get(src[1],('incoming',None,expr)) if src else ('computed-'+op,None,expr)
   reg[name]=value;reg[('w' if name[0]=='r' else 'r')+name[1:]]=value
  elif re.match(r'\s*(?:JAL|CALL)',line):
   for i in range(6):reg.pop('r'+str(i),None);reg.pop('w'+str(i),None)
  elif line.lstrip().startswith('INLINEASM'):
   for name in re.findall(r'\bdef \$([rw]\d+)',line):reg[name]=('inline-asm',None,line.strip())
   reg={} # Inline assembly may define register aliases.
  refs=re.findall(r'%stack\.(\d+)',line)
  for s in map(int,refs):
   if s not in slots:continue
   a=slots[s]
   if a['first_line'] is None:a.update(first_line=n,first_block=block)
   a.update(last_line=n,last_block=block)
   store=re.match(r'\s*(STD|STW32|STW|STH32|STH|STB32|STB)(?:_imm)? (?:killed )?(\$[rw]\d+|-?\d+), %stack\.'+str(s)+r', (\d+)',line)
   if store:
    op,v,offset=store.groups();a['stores']+=1
    width={'STD':8,'STW32':4,'STW':4,'STH32':2,'STH':2,'STB32':1,'STB':1}[op];sequence[block].append(('kill' if int(offset)==0 and width==a['size'] else 'partial',bits[s]))
    c=('constant',int(v),line.strip()) if not v.startswith('$') else reg.get(v[1:],('incoming',None,'incoming block value'))
    a['classes'][c[0]]+=1;a['sources'][c[2]]+=1
    if c[1] is not None:a['literals'].add(c[1])
   else:
    a['reads']+=1;sequence[block].append(('read',bits[s]))
 uses={};kills={}
 for block,events in sequence.items():
  u=k=0
  for kind,bit in events:
   if kind=='read':u|=bit & ~k
   elif kind=='kill':k|=bit
  uses[block]=u;kills[block]=k
 before=dict.fromkeys(cfg,0);after=dict(before);q=collections.deque(cfg);queued=set(q)
 while q:
  block=q.popleft();queued.remove(block);live=0
  for target in cfg[block]:live|=before.get('bb.'+target,0)
  after[block]=live;incoming=uses[block]|(live & ~kills[block])
  if incoming!=before[block]:
   before[block]=incoming
   for parent in parents[block]-queued:q.append(parent);queued.add(parent)
 for slot,a in slots.items():
  a['live_in_blocks']=sum(bool(v & bits[slot]) for v in before.values());a['live_out_blocks']=sum(bool(v & bits[slot]) for v in after.values())
 for a in slots.values():
  a['classes']=dict(a['classes']);a['sources']=dict(a['sources']);a['literals']=sorted(a['literals'])
 (R/('post-'+post+'-slots.json')).write_text(json.dumps(dict(source=str(p),live_range_basis='static use span and conservative whole-object backward CFG liveness; partial stores retain incoming liveness',slots=list(slots.values())),indent=2))
 with (R/('post-'+post+'-slots.tsv')).open('w') as f:
  fields=['slot','kind','size','reads','stores','first_line','last_line','first_block','last_block','live_in_blocks','live_out_blocks','classes','literals'];w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',extrasaction='ignore');w.writeheader();w.writerows(slots.values())
 groups=collections.Counter()
 for a in slots.values():groups[','.join(sorted(a['classes']))]+=a['size']
 print(post,'slots',len(slots),'bytes',sum(a['size'] for a in slots.values()),'classes',groups.most_common(8),flush=True)
