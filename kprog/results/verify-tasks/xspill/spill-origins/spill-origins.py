from pathlib import Path
import re,json,collections,hashlib,resource
resource.setrlimit(resource.RLIMIT_AS,(6*1024**3,6*1024**3))
R=Path('/workspaces/kprog-raw/xspill');S=Path('/var/tmp/kprog-tmp/xspill');D=R/'spill-origins';D.mkdir(exist_ok=True)
reg_re=re.compile(r'\$[rw]\d+')
def normal(r):return r.replace('$w','$r')
def analyze(arch,row):
 post=row[2]; candidates=list((S/('default-'+arch)).glob('*'+post+'/cache/*/generated/*.before.mir'))+list((S/('default-'+arch)).glob('*'+post+'/cache/.build-*/generated/*.before.mir'))
 p=candidates[0];ir=collections.defaultdict(list);loc={};objects={};refs=collections.defaultdict(set);stores=collections.defaultdict(list);defs={};block='';body=False;in_stack=False
 def origin(line,n,deps):
  dl=re.search(r'debug-location !(\d+)',line);dl=dl[1] if dl else None
  matches=ir.get(dl,[]) if dl else []
  return dict(mir_line=n,machine=line.strip(),debug_location=dl,source_location=loc.get(dl),ir_candidates=matches,inputs=deps)
 def classify(o):
  if not o:return 'incoming-block-value'
  s=o['machine'];children=o.get('inputs',[])
  if '= LDD' in s or '= LDW' in s or '= LDH' in s or '= LDB' in s:
   if 'kprog_unspecified_input' in s or any('kprog_unspecified_input' in c['machine'] for c in children):return 'unspecified-input-load'
   if '%stack.' in s:return 'stack-reload'
   if '@' in s:return 'global-load'
   return 'memory-load'
  if 'LD_imm64 @' in s:return 'global-address'
  if re.search(r'= (?:MOV_ri(?:_32)?|LD_imm64) -?\d+',s):return 'constant'
  if '= COPY' in s or '= MOV_rr' in s:return 'register-copy'
  if 'INLINEASM' in s:return 'inline-asm-result'
  if '$r10' in s:return 'frame-address'
  if s.startswith('livein '):return 'function-argument' if block.startswith('bb.0 ') else 'incoming-block-value'
  op=s.split(' = ')[-1].split();op=[x for x in op if x not in ('nuw','nsw','exact')];return 'computed-'+op[0]
 with p.open() as f:
  for n,l in enumerate(f,1):
   if not body:
    if '!dbg !' in l and not l.lstrip().startswith('!'):
     m=re.search(r'!dbg !(\d+)',l)
     if m:ir[m[1]].append(dict(mir_line=n,ir=l.strip()))
    if '= !DILocation(' in l:
     m=re.search(r'!(\d+) = !DILocation\(line: (\d+), column: (\d+)',l)
     if m:loc[m[1]]=dict(line=int(m[2]),column=int(m[3]))
    if l.startswith('stack:'):in_stack=True
    elif l.startswith('callSites:'):in_stack=False
    if in_stack:
     m=re.search(r'id: (\d+), name: (.*?), type: (default|spill-slot), offset: (-?\d+), size: (\d+)',l)
     if m:objects[int(m[1])]=dict(id=int(m[1]),name=m[2],kind=m[3],offset=int(m[4]),size=int(m[5]))
    if l.startswith('body:'):body=True
    continue
   if l.startswith('  bb.'):
    block=l.strip();defs={};continue
   if l.strip().startswith('liveins:'):
    for r in reg_re.findall(l):defs[normal(r)]=dict(machine='livein '+r,mir_line=n,inputs=[],ir_candidates=[],debug_location=None,source_location=None)
   for sid in re.findall(r'%stack\.(\d+)',l):refs[int(sid)].add(block)
   m=re.match(r'    ST(?:D|W|H|B)(?:32)? (?:killed |renamable |undef )*(\$[rw]\d+), %stack\.(\d+),',l)
   if m and int(m[2]) in objects:
    r=normal(m[1]);o=defs.get(r);sid=int(m[2]);stores[sid].append(dict(mir_line=n,block=block,store=l.strip(),producer=o,category=classify(o)))
   m=re.match(r'    (?:(?:dead|renamable|early-clobber) )*(\$[rw]\d+) = (.*)',l)
   if m:
    deps=[]
    for r in reg_re.findall(m[2].split('debug-location')[0]):
     if normal(r) in defs:
      d=defs[normal(r)];deps.append({k:v for k,v in d.items() if k!='inputs'})
    defs[normal(m[1])]=origin(l,n,deps)
   elif l.strip().startswith('INLINEASM'):
    newdefs={}
    for r in re.findall(r'(?<!-)\bdef (\$[rw]\d+)',l):
     nr=normal(r)
     if '&\"\"' in l or '&\"$0 = $0\"' in l:continue
     newdefs[nr]=origin(l,n,[])
    defs.update(newdefs)
   elif re.match(r'    (JAL|CALL)',l):
    for r in range(6):defs.pop('$r'+str(r),None)
    defs['$r0']=origin(l,n,[])
 groups=collections.Counter();result=[]
 for sid,o in objects.items():
  if o['kind']!='spill-slot':continue
  sites=stores[sid];first=sites[0] if sites else None;category=first['category'] if first else 'no-store-observed'
  groups[category]+=o['size']
  result.append(dict(**o,first_store=first,store_count=len(sites),other_categories=dict(collections.Counter(x['category'] for x in sites[1:])),referenced_blocks=len(refs[sid])))
 counts=collections.Counter();sizes=collections.Counter()
 for o in objects.values():counts[o['kind']]+=1;sizes[o['kind']]+=o['size']
 summary=dict(arch=arch,request=post,application=row[1],mir=str(p),mir_bytes=p.stat().st_size,counts=dict(counts),bytes=dict(sizes),first_store_origin_bytes=dict(groups.most_common()),method='Each spill-slot counted once by its first static store; physical-register definitions traced only within that basic block. Debug locations map to embedded IR candidates. Ambiguous and incoming values remain explicit.',slots=result)
 (D/(post+'.json')).write_text(json.dumps(summary,indent=2)+'\n')
 print(arch,post,dict(sizes),groups.most_common(5),flush=True)
 return {k:v for k,v in summary.items() if k!='slots'}
allrows=[]
for arch in ['arm64','x86']:
 for line in (R/('requests-'+arch+'.tsv')).read_text().splitlines():allrows.append(analyze(arch,line.split('\t')))
(D/'summary.json').write_text(json.dumps(allrows,indent=2)+'\n');(D/'done').write_text('done\n')
