from pathlib import Path
import gzip,re,json,sys,subprocess,time
r=Path('/workspaces/kprog-raw/xlsframe69');w=Path('/var/tmp/kprog-worktrees/kprog-xlsframe69');s=Path('/var/tmp/kprog-tmp/xlsframe69');s.mkdir(parents=True,exist_ok=True)
sys.path[:0]=[str(w/'kprog/x86'),str(w/'kprog')]
import verifier_shaping as v
from packed_tag_cells import retain_tag_discriminator
text=gzip.open('/workspaces/kprog-raw/xlsframe67/fixedframe.mir.gz','rt').read();docs=text.split('\n---\n');di=next(i for i,d in enumerate(docs) if 'body:             |' in d)
doc=docs[di];head,body=doc.split('body:             |',1);blocks=v.machine_blocks(body);parents={n:[] for n in blocks}
for n,b in blocks.items():
 for target in b['successors']:parents[target].append(n)
def effects(line):
 if line.strip().startswith(('liveins:','successors:','DBG_')):return set(),set()
 return v.register_effects(line)
def mapstores(lines):
 base={};out={}
 for i,line in enumerate(lines):
  m=re.match(r'\s*\$r(\d+) = LD_imm64 @__kprog_scalar_spills',line)
  if m:base[int(m[1])]=True;continue
  m=re.match(r'\s*STW32 (?:killed )?\$w(\d+), (?:killed )?\$r(\d+), 200(?:,|$)',line)
  if m and int(m[2]) in base:out[i]=int(m[1])
  for reg in effects(line)[1]:base.pop(reg,None)
 return out
writes={n:mapstores(b['lines']) for n,b in blocks.items()}
queue=[32216];seen=set();frontier=[];fail=[]
while queue:
 n=queue.pop()
 if n in seen:continue
 seen.add(n);ls=blocks[n]['lines'];hits=[i for i,l in enumerate(ls) if i in writes[n] or re.match(r'\s*STD(?:_imm)? .*%stack\.2311, 0',l)]
 if not hits:
  if not parents[n]:fail.append(dict(block=n,reason='entry without paired definition'))
  queue.extend(parents[n]);continue
 i=hits[-1];m=re.fullmatch(r'    STD \$r(\d+), %stack\.2311, 0',ls[i])
 paired=bool(m and i-1 in writes[n] and writes[n][i-1]==int(m[1]))
 frontier.append(dict(block=n,last_write=i,paired=paired))
 if not paired:fail.append(dict(block=n,reason='unpaired last write',instruction=ls[i]))

proof=dict(request='post-LSEu4v',map_offset=200,shadow=2311,frontier=frontier,visited=len(seen),failures=fail,proven=not fail)
(r/'reload-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
if fail:print('relation unproved',len(fail),flush=True);sys.exit(2)
old='    $r8 = LD_imm64 @__kprog_scalar_spills\n    $w8 = LDW32 killed $r8, 200'
start=doc.index('  bb.32216 (');end=doc.index('  bb.32217 (',start)
assert doc[start:end].count(old)==1
# Read the exact low 32 bits of the same stored value; retain all upper tag bits.
new='    $r8 = LDD %stack.2311, 0\n    $w8 = AND_ri_32 $w8, -1'
doc=doc[:start]+doc[start:end].replace(old,new)+doc[end:]
docs[di]=doc;out=s/'related.mir';out.write_text('\n---\n'.join(docs))
print('paired reaching definitions',len(frontier),'visited',len(seen),flush=True)
with (r/'compile.log').open('w') as log:
 rc=subprocess.run(['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-filetype=obj',str(out),'-o',str(r/'related.bpf.o')],stdin=subprocess.DEVNULL,stdout=log,stderr=log).returncode
(r/'compile.exit').write_text(str(rc)+'\n');print('compiler exit',rc,flush=True)
if rc==0:
 import shutil
 with out.open('rb') as f,gzip.open(r/'related.mir.gz','wb') as o:shutil.copyfileobj(f,o)
