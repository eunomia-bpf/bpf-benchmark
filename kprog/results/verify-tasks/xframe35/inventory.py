from pathlib import Path
import json,re,csv,collections,hashlib
raw=Path('/workspaces/kprog-raw/xframe35')
for req in ['post-MtIuQx','post-6yvtCV']:
 old=json.loads(Path('/workspaces/kprog-raw/xframe30/'+req+'-slots.json').read_text());source=Path(old['source'])
 slots={s['slot']:dict(slot=s['slot'],bytes=s['size'],reads=s['reads'],stores=s['stores'],first_block=s['first_block'],last_block=s['last_block'],live_in_blocks=s['live_in_blocks'],live_out_blocks=s['live_out_blocks'],store_classes=s['classes'],read_sites=[],guards=collections.Counter()) for s in old['slots'] if s['kind']=='default' and s['size']==8}
 blocks={};parents=collections.defaultdict(list);active=False;b=None
 with source.open() as f:
  for line in f:
   if line.startswith('body:             |'):active=True;continue
   if not active:continue
   m=re.match(r'  bb\.(\d+)',line)
   if m:b=int(m[1]);blocks[b]={'branches':[],'stack_reads':[]};continue
   if b is None:continue
   if line.lstrip().startswith('successors:'):
    for child in re.findall(r'%bb\.(\d+)',line):parents[int(child)].append(b)
   if re.match(r'\s+J(?!AL)[A-Za-z0-9_]+ ',line):blocks[b]['branches'].append(line.strip().split(', debug-location')[0])
   m=re.search(r'= LDD %stack\.(\d+),',line)
   if m and int(m[1]) in slots:
    slot=int(m[1]);blocks[b]['stack_reads'].append(slot)
    slots[slot]['read_sites'].append({'block':b,'instruction':line.strip().split(' :: ')[0]})
 for b,data in blocks.items():
  for slot in data['stack_reads']:
   contexts=[];work=[(b,0)];seen=set()
   while work:
    cur,depth=work.pop()
    if cur in seen or depth==5:continue
    seen.add(cur)
    for parent in parents[cur]:
     branches=blocks[parent]['branches']
     conditional=[x for x in branches if not x.startswith('JMP ')]
     if conditional:contexts.extend(conditional)
     else:work.append((parent,depth+1))
   for context in contexts:slots[slot]['guards'][context]+=1
 rows=[]
 for slot,d in slots.items():
  # Distinguish actual private representative cells from unrelated default locals.
  if not any('volatile ' in r['instruction'] for r in d['read_sites']):
   # Memory annotations are omitted from stored instructions; use existing source-class references instead.
   original=next(s for s in old['slots'] if s['slot']==slot)
   if not any('volatile' in x for x in original['sources']):continue
  d['guards']=dict(d['guards']);rows.append(d)
 (raw/(req+'-representatives.json')).write_text(json.dumps({'source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'guard_basis':'first predecessor conditional on each backward path, through at most four unconditional predecessor blocks; branch context is evidence, not a path proof','representatives':rows},indent=2))
 with (raw/(req+'-representatives.tsv')).open('w') as f:
  w=csv.writer(f,delimiter='\t');w.writerow(['slot','bytes','reads','stores','live_in_blocks','live_out_blocks','first_block','last_block','guard_contexts'])
  for d in rows:w.writerow([d[k] for k in ['slot','bytes','reads','stores','live_in_blocks','live_out_blocks','first_block','last_block']]+[len(d['guards'])])
 print(req,'representatives',len(rows),'bytes',sum(d['bytes'] for d in rows),'guarded read contexts',sum(sum(d['guards'].values()) for d in rows),flush=True)
