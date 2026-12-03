from pathlib import Path
import re,json,sys,hashlib,tarfile,gzip,subprocess
sys.setrecursionlimit(10000)
r=Path('/workspaces/kprog-raw/atrlimit');out=r/'continuation6';prior=r/'continuation5';data=[]
text=(r/'post-tEHD9B.native.txt').read_text();ins={};active=False
for line in text.splitlines():
 m=re.match(r'^([0-9a-f]+) <([^>]+)>:',line)
 if m:active=m[2]=='lkm_seeker_new_mod_only_tail';continue
 if not active:continue
 m=re.match(r'^\s*([0-9a-f]+):\s+[0-9a-f]{8}\s+(\S+)\s*(.*)',line)
 if m:ins[int(m[1],16)]=(m[2],m[3])
if 0x63c not in ins:raise RuntimeError('expected native copy loop missing')
graph={}
for a,(op,args) in ins.items():
 targets=[];n=a+4
 if op not in {'ret','br','b'} and n in ins:targets.append(n)
 if op=='b' or op.startswith('b.') or op in {'tbz','tbnz','cbz','cbnz'}:
  m=re.search(r'(?:^|,\s*)([0-9a-f]+)\s*<',args)
  if m and int(m[1],16) in ins:targets.append(int(m[1],16))
 graph[a]=targets
index={};low={};stack=[];on=set();components=[]
def visit(a):
 index[a]=low[a]=len(index);stack.append(a);on.add(a)
 for b in graph[a]:
  if b not in index:visit(b);low[a]=min(low[a],low[b])
  elif b in on:low[a]=min(low[a],index[b])
 if low[a]==index[a]:
  c=[]
  while True:
   b=stack.pop();on.remove(b);c.append(b)
   if b==a:break
  components.append(c)
for a in ins:
 if a not in index:visit(a)
def comp(a):
 c=next(c for c in components if a in c)
 return {'native_address':hex(a),'component_instructions':len(c),'component_addresses':[hex(n) for n in sorted(c)],'cyclic':len(c)>1 or a in graph[a]}
rec={'post':'post-tEHD9B','native_instruction_count':len(ins),'copy_loop':comp(0x63c),'refusal_mapped_tail':comp(0xc6c),'native_evidence_sha256':hashlib.sha256(text.encode()).hexdigest(),'interpretation':'The refusal maps to an acyclic copy remainder. Its SCC is not the preceding copy loop. The native 8-byte copy loop has a separate SCC. A refusal at its remainder does not establish a P-side defect.'}
(out/'copy-cfg.json').write_text(json.dumps(rec,indent=2)+'\n')
for post in ('post-1Pr8DN','post-tEHD9B'):
 key='arm64_qemu_corpus_19700101_000002_713901-'+post;p=prior/'gen-v7'/key
 g=json.loads((p/'gen.json').read_text());v=json.loads((prior/'small1-verdicts'/(key+'.json')).read_text())
 log=gzip.open(prior/'small1-verdicts'/(key+'.log.gz'),'rt',errors='replace').read()
 proc=re.findall(r'processed (\d+) insns',log)
 d={k:g.get(k) for k in ('source_commit','source_diff','source_commit_end','source_diff_end','tool_sha256')}
 d.update(post=post,status=v['status'],processed=int(proc[-1]) if proc else None,B_sha256=hashlib.sha256((p/'trusted_arm64.bpf.o').read_bytes()).hexdigest(),first_refusal='BPF program is too large. Processed 16777217 insn' if post=='post-tEHD9B' else '',B_index=1363 if post=='post-tEHD9B' else None)
 data.append(d)
with tarfile.open(prior/'small1-input.tar.gz') as t:
 b=t.extractfile('repository/kprog/verify/verify_guest.py').read()
 tool={'verification_tool_commit':'8991e944c9c63730bac0b60e84d43ad8ffc7a415','verify_guest_sha256':hashlib.sha256(b).hexdigest(),'input_archive_sha256':hashlib.sha256((prior/'small1-input.tar.gz').read_bytes()).hexdigest(),'archive_generation':'gen-v7','later_candidate':'bridge2 has generated objects and no retained load receipt in continuation5'}
(out/'retained-load-provenance.json').write_text(json.dumps({'tool':tool,'programs':data},indent=2)+'\n')
print('post-tEHD9B copy-loop SCC instructions',rec['copy_loop']['component_instructions'],'refusal-tail SCC instructions',rec['refusal_mapped_tail']['component_instructions'])
for d in data:print(d['post'],d['status'],'B'+str(d['B_index']),d['first_refusal'],'processed='+str(d['processed']))
