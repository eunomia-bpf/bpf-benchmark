import subprocess,re,json,collections
from pathlib import Path
r=Path('/workspaces/kprog-raw/atrlimit15')
for post in ['BYpc61','JKA8lH']:
 p=Path('/workspaces/kprog-raw/atrlimit14/gen')/('arm64_qemu_corpus_19700101_000002_713901-post-'+post)/'trusted_arm64.proof.o'
 text=subprocess.check_output(['llvm-objdump-18','-d',str(p)],text=True)
 ins={}
 for l in text.splitlines():
  m=re.match(r'\s*([0-9a-f]+):\s+[0-9a-f]{8}\s+\t(\S+)\s*(.*)',l)
  if m:ins[int(m[1],16)]=(m[2],m[3])
 edges={};unknown=[]
 for a,(op,args) in ins.items():
  n=a+4
  if op=='b': dest=[int(args.split()[0],16)]
  elif op.startswith('b.') or op in {'cbz','cbnz','tbz','tbnz'}:
   dest=[n,int(args.split(',')[-1].strip().split()[0],16)]
  elif op in {'ret','br'}:
   dest=[]
   if op=='br':unknown.append(hex(a))
  else:dest=[n]
  edges[a]=[d for d in dest if d in ins]
 def path(a,b):
  q=collections.deque([a]);pred={a:None}
  while q:
   x=q.popleft()
   if x==b:
    out=[]
    while x is not None:out.append(hex(x));x=pred[x]
    return out[::-1]
   for d in edges[x]:
    if d not in pred:pred[d]=x;q.append(d)
  return None
 result={'request':'post-'+post,'instruction_count':len(ins),'unmodeled_br':unknown,'call_model':'Calls return to their native fallthrough; external call bodies are outside this object.', 'paths':{f'{a:#x}->{b:#x}':path(a,b) for a,b in [(0x4c48,0x50d0),(0x4c48,0x5018),(0x504c,0x5018),(0x5018,0x504c),(0x5018,0x50d0)]},'successors':{hex(a):[hex(d) for d in edges[a]] for a in [0x50d0,0x4c48,0x4c4c,0x322c,0x3230,0x3234,0x3238,0x5018,0x501c,0x5034]}}
 (r/('post-'+post+'-cfg.json')).write_text(json.dumps(result,indent=2)+'\n')
 print(post,'unknown',unknown,'path_exists',{k:v is not None for k,v in result['paths'].items()})
