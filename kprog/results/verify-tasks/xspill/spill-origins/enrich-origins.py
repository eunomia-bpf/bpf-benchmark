from pathlib import Path
import json,re,collections,resource
resource.setrlimit(resource.RLIMIT_AS,(6*1024**3,6*1024**3))
R=Path('/workspaces/kprog-raw/xspill/spill-origins')
def enrich(x):
 blocks=collections.defaultdict(lambda:collections.defaultdict(list));defs={};block='1'
 with Path(x['mir']).open() as f:
  for n,l in enumerate(f,1):
   if l.startswith('---\n'):break
   m=re.match(r'  ([\w.]+):',l)
   if m:block=m[1]
   m=re.match(r'    (%[^ ]+) = (.*)',l)
   if m:
    op=m[2].split()[0];rec=dict(mir_line=n,ir=l.strip(),ir_block=block)
    defs[m[1]]=rec;blocks[block][op].append(rec)
 matched=0
 for s in x['slots']:
  first=s['first_store']
  if not first or not first['producer']:continue
  m=re.search(r'%ir-block\.([^ )]+)',first['block']);block=m[1] if m else None
  for o in [first['producer']]+first['producer']['inputs']:
   if not block:continue
   machine=o['machine'];m=re.search(r'= (?:(?:nuw|nsw|exact) )*(AND|OR|ADD|SUB|XOR|SRL|SLL)_',machine)
   if not m:continue
   opname=dict(AND='and',OR='or',ADD='add',SUB='sub',XOR='xor',SRL='lshr',SLL='shl')[m[1]]
   candidates=blocks[block].get(opname,[]);imm=None
   mi=re.search(r'= .*?_ri(?:_32)? (?:killed )?\$[rw]\d+, (-?\d+)',machine)
   if mi:imm=mi[1]
   else:
    for d in o.get('inputs',[]):
     mi=re.search(r'= (?:LD_imm64|MOV_ri(?:_32)?) (-?\d+)',d['machine'])
     if mi:imm=mi[1]
   if imm is not None:candidates=[c for c in candidates if re.search(r', '+re.escape(imm)+r'(?:,|$)',c['ir'])]
   if candidates:
    o['block_opcode_ir_candidates']=candidates
    roots=[]
    for c in candidates:
     for value in re.findall(r'%[^ ,()]+',c['ir'].split(' = ',1)[-1]):
      if value in defs and defs[value] not in roots:roots.append(defs[value])
    o['candidate_operand_definitions']=roots
    if o is first['producer']:matched+=1
 x['block_matched_first_producers']=matched
 return x
for p in sorted(R.glob('post*.json')):
 x=enrich(json.loads(p.read_text()));p.write_text(json.dumps(x,indent=2)+'\n');print(x['request'],x['block_matched_first_producers'],'slots',len(x['slots']),flush=True)
(R/'enriched.done').write_text('done\n')
