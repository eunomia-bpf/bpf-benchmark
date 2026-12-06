import sys,json,hashlib,subprocess,os,gzip
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-copyhelper148');raw=Path('/workspaces/kprog-raw/copyhelper148/loads');raw.mkdir(exist_ok=True);gen=Path('/workspaces/kprog-raw/copyhelper148/gen');tools=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.path.insert(0,str(tools));from vindex import request_context
loader=Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b');loader_sha=hashlib.sha256(loader.read_bytes()).hexdigest()
rows=[l.split('\t') for l in (raw.parent/(sys.argv[1] if len(sys.argv)>1 else 'requests.tsv')).read_text().splitlines() if l]
os.chdir(root)
subprocess.run(['python3',str(root/'kprog/verify/inner_shapes.py'),str(raw.parent/'requests.tsv'),str(raw/'inner')],stdin=subprocess.DEVNULL,check=True,stdout=subprocess.DEVNULL)
oldgen=Path('/workspaces/kprog-raw/copyhelper115/gen');selected=[];claims=[];decisions=[]
for r in rows:
 key=r[0]+'-'+r[2];g=gen/key;p=g/'gen.json'
 if not p.exists():decisions.append(dict(request=r[2],status='generation-pending'));continue
 status=json.loads(p.read_text())
 if status.get('status')!='generated':decisions.append(dict(request=r[2],status=status));continue
 assert status['source_commit']==status['source_commit_end']=='8f0e336dc1b4ce5dcfe0c5648a85f19a59ef5484',status
 assert not status['source_diff'] and not status['source_diff_end'],status
 assert status['source_content']==status['source_content_end'],status
 art=json.loads((g/'artifacts.json').read_text());b=Path(art['simulator_object']);old=Path('/workspaces/kprog-raw/copyhelper147/gen')/key/b.name
 if not old.exists():old=Path('/workspaces/kprog-raw/copyhelper141/gen')/key/b.name
 if not old.exists():raise RuntimeError('missing retained B '+str(old))
 from elftools.elf.elffile import ELFFile
 import struct
 frames={}
 with b.open('rb') as f:
  for section in ELFFile(f).iter_sections():
   if not int(section['sh_flags']) & 4:continue
   data=section.data();offsets=[]
   for at in range(0,len(data),8):
    code,regs,offset,imm=struct.unpack_from('<BBhi',data,at)
    if (code & 7 in (2,3) and regs & 15==10 or code & 7==1 and regs >> 4==10) and offset<0:offsets.append(-offset)
   frames[section.name]=max(offsets,default=0)
 (raw/(key+'.frames.json')).write_text(json.dumps(frames,indent=2)+'\n')
 if max(frames.values(),default=0)>512:decisions.append(dict(request=r[2],status='frame-over-512',frames=frames));continue
 # The ordinary checker records any combined frame refusal.
 c=subprocess.run(['python3',str(tools/'bsame.py'),str(old),str(b)],capture_output=True,text=True,stdin=subprocess.DEVNULL);assert c.returncode==0,c.stderr
 (raw/(key+'.bsame.txt')).write_text(c.stdout)
 if c.stdout.startswith('same '):
  decisions.append(dict(request=r[2],status='same-retained',verdict='refused',retained_source='e337a62b8c (same B as 78d6eabeeb)',comparison=c.stdout.strip()));continue
 shapes=json.loads((raw/'inner'/(key+'.json')).read_text()) if (raw/'inner'/(key+'.json')).exists() else {}
 context=raw/(key+'.context.json');context.write_text(json.dumps(request_context(r,art,loader_sha,shapes),indent=2))
 lookup=subprocess.run(['python3',str(tools/'vindex.py'),'lookup',str(b),str(context)],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 (raw/(key+'.preclaim-lookup.txt')).write_text(lookup.stdout+lookup.stderr)
 if lookup.returncode==0:
  retained=json.loads(lookup.stdout)
  if retained.get('match'):
   decisions.append(dict(request=r[2],status='retained-index',record=lookup.stdout.strip()));continue
 claim=subprocess.run(['python3',str(tools/'vindex.py'),'claim',str(b),str(context),'copyhelper148'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 (raw/(key+'.claim.txt')).write_text(claim.stdout+claim.stderr)
 if claim.returncode==0:decisions.append(dict(request=r[2],status='retained-index',record=claim.stdout.strip()));continue
 if claim.returncode==3:decisions.append(dict(request=r[2],status='busy',record=claim.stdout.strip()));continue
 if claim.returncode!=1:raise RuntimeError('claim error '+claim.stdout+claim.stderr)
 selected.append(r);claims.append((key,b,context));decisions.append(dict(request=r[2],status='reserved'))
raw.joinpath('verify-source.txt').write_text(subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True))
raw.joinpath('load-decisions-'+rows[0][2]+'.json').write_text(json.dumps(decisions,indent=2))
if not selected:
 print(json.dumps([dict(request=d['request'],status=d['status']) for d in decisions]));sys.exit(0)
req=raw/('load-requests-'+rows[0][2]+'.tsv');req.write_text(''.join('\t'.join(r)+'\n' for r in selected));out=raw/('loads-'+selected[0][2]);assert not out.exists(),out
out.mkdir();env=dict(os.environ,REQ=str(req),INNER=str(raw/'inner'),CPUS='8-11',VCPUS='3')
with raw.joinpath(out.name+'.guest.log').open('w') as log:
 p=subprocess.run(['bash',str(root/'kprog/verify/run_guest.sh'),str(len(selected)),str(gen),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
results=[]
for key,b,context in claims:
 f=out/(key+'.json')
 if not f.exists():results.append(dict(request=key,status='no-verdict',guest_exit=p.returncode));continue
 r=json.loads(f.read_text());status=r.get('status')
 if status in ('accepted','refused'):
  add=subprocess.run(['python3',str(tools/'vindex.py'),'add',str(b),str(context),status,str(out/(key+'.log.gz')),'copyhelper148'],capture_output=True,text=True,stdin=subprocess.DEVNULL);raw.joinpath(key+'.add.txt').write_text(add.stdout+add.stderr);assert add.returncode==0,add.stderr
 results.append(r)
raw.joinpath(out.name+'.results.json').write_text(json.dumps(results,indent=2));print(json.dumps([dict(request=x.get('post',x.get('request')),status=x.get('status')) for x in results]),flush=True)

for decision in decisions:
 if decision['status']!='busy':continue
 request=decision['request'];key=rows[0][0]+'-'+request
 b=gen/key/'trusted_x86.bpf.o';context=raw/(key+'.context.json')
 lookup=subprocess.run(['python3',str(tools/'vindex.py'),'lookup',str(b),str(context)],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 raw.joinpath(key+'.lookup.txt').write_text(lookup.stdout+lookup.stderr)

 if lookup.returncode==0:
  retained=json.loads(lookup.stdout)
  if retained.get('match'):
   decision.update(status='retained-index-after-load',verdict=retained['verdict'],record=retained)
raw.joinpath('load-decisions-'+rows[0][2]+'.json').write_text(json.dumps(decisions,indent=2)+'\n')
