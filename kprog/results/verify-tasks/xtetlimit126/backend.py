"""Retain backend frame identities and spill-value definitions without printing IR."""
from pathlib import Path
import hashlib,json,re,subprocess
R=Path('/workspaces/kprog-raw/xtetlimit126')
BASE=Path('/var/tmp/kprog-tmp/xtetlimit126/generate/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
commands=next(BASE.glob('cache/*/generated/commands.jsonl'))
G=commands.parent
records=[json.loads(l) for l in commands.read_text().splitlines()]
cmd=next(x['command'] for x in records if '-stop-before=prologepilog' in x['command'])
cmd=[x.replace('-stop-before=prologepilog','-stop-after=greedy') for x in cmd]
cmd=[str(G/Path(x).name) if x.endswith('.bc') else x for x in cmd]
cmd[-1]=str(G/'trusted_x86.bpf.greedy.mir')
with (R/'greedy.log').open('w') as f:
 if not Path(cmd[-1]).exists(): subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,check=True)
frame=G/'trusted_x86.bpf.frame.mir'
cmdframe=['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(G/'trusted_x86.bpf.packed.mir'),'-o',str(frame)]
with (R/'frame.log').open('w') as f:
 if not frame.exists(): subprocess.run(cmdframe,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,check=True)
def read(name):
 text=(G/f'trusted_x86.bpf.{name}.mir').read_text()
 head,body=text.split('body:             |',1)
 blocks={}; n=None
 for line in body.splitlines():
  m=re.match(r'  bb\.(\d+)',line)
  if m:n=int(m[1]);blocks[n]=dict(label=line.strip(),lines=[])
  elif n is not None: blocks[n]['lines'].append(line)
 return head,blocks
head,greedy=read('greedy');before_head,before=read('before');packed_head,packed=read('packed');frame_head,framed=read('frame')
metadata={m[1]:m[0].strip() for m in re.finditer(r'^\s*!(\d+) = .*$',head,re.M)}
defs={}
for b,data in greedy.items():
 for line in data['lines']:
  if 'INLINEASM ' in line:
   for v in re.findall(r'\bdef %(\d+)(?:\.sub_\d+)?',line): defs.setdefault(v,[]).append(dict(block=b,instruction=line.strip()))
  if '=' in line:
   for v in re.findall(r'%(\d+)(?:\.sub_\d+)?(?![\w.])',line.split('=',1)[0]):defs.setdefault(v,[]).append(dict(block=b,instruction=line.strip()))
def refs(blocks,slot):
 return [dict(block=b,index=i,instruction=l.strip()) for b,data in blocks.items() for i,l in enumerate(data['lines']) if re.search(r'%stack\.'+str(slot)+r'(?!\d)',l)]
packed_ids=list(map(int,re.findall(r'^  - \{ id: (\d+),[^\n]*type: (?:default|spill-slot)',packed_head,re.M)))
objects=[]
for object_index,m in enumerate(re.finditer(r'^  - \{ id: (\d+),[^\n]*offset: (-?\d+),[^\n]*size: (\d+),[^\n]*alignment: (\d+),',frame_head,re.M)):
 frame_slot,off,size,align=map(int,m.groups())
 slot=packed_ids[object_index]
 if off > -512:continue
 packed_refs=refs(packed,slot); before_refs=refs(before,slot); matches=[]
 for store in [v for v in before_refs if v['instruction'].startswith(('STD ','STW32 '))]:
  b=store['block']; op=store['instruction'].split()[0]
  old=[l for l in before[b]['lines'] if l.strip().startswith(op+' ')]
  new=[l for l in greedy[b]['lines'] if l.strip().startswith(op+' ')]
  ordinal=next(i for i,l in enumerate(old) if l.strip()==store['instruction'])
  if len(old)!=len(new): matches.append(dict(block=b,store_ordinal=ordinal,error='store count differs',counts=[len(old),len(new)]));continue
  virtual=new[ordinal].strip();sm=re.search(r'%stack\.(\d+)',virtual)
  if not sm:matches.append(dict(block=b,error='no greedy stack slot',instruction=virtual));continue
  original=int(sm[1]);pending=set(re.findall(r'%(\d+)(?:\.sub_\d+)?(?![\w.])',virtual)); retained={}
  for depth in range(5):
   following=set()
   for v in pending-retained.keys():
    retained[v]=defs.get(v,[])
    following.update(x for d in retained[v] for x in re.findall(r'%(\d+)(?:\.sub_\d+)?(?![\w.])',d['instruction'].split('=',1)[-1]))
   pending=following-retained.keys()
  dbg={x for ds in retained.values() for d in ds for x in re.findall(r'debug-location !(\d+)',d['instruction'])}
  matches.append(dict(block=b,store_ordinal=ordinal,before=store['instruction'],greedy=virtual,greedy_slot=original,greedy_references=refs(greedy,original),virtual_definitions=retained,debug_metadata={k:metadata.get(k) for k in dbg},llvm_at_debug_locations=[l.strip() for l in head.splitlines() if any(re.search(r'!dbg !'+k+r'(?!\d)',l) for k in dbg)]))
 objects.append(dict(frame_slot=frame_slot,colored_slot=slot,offset=off,size=size,alignment=align,packed_references=packed_refs,before_references=before_refs,matches=matches))
obj=R/'gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o'
result=dict(request='post-13aOPX',source_commit=json.loads((obj.parent/'gen.json').read_text())['source_commit'],object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),frame_bytes=list(map(int,re.findall(r'^  stackSize: +(\d+)$',frame_head,re.M))),intermediates=str(G),commands=[cmd,cmdframe],objects=objects)
(R/'backend-frame-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(frame=result['frame_bytes'],deep_objects=[dict(slot=x['colored_slot'],offset=x['offset'],size=x['size'],references=len(x['packed_references']),matched_stores=len(x['matches'])) for x in objects])))
