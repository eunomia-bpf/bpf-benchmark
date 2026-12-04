from pathlib import Path
import sys,json,csv,hashlib,subprocess,os,fcntl
R=Path('/workspaces/kprog-raw/xframe33');W=Path('/var/tmp/kprog-worktrees/kprog-xframe33');M=Path('/workspaces/repository');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.path.insert(0,str(T));import vindex

def call(args,**kw):return subprocess.run(list(map(str,args)),stdin=subprocess.DEVNULL,**kw)
def save(p,data):p.write_text(json.dumps(data,indent=2))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
lock=(R/'load.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX)
for p in ['decisions','contexts','verdicts']:(R/p).mkdir(exist_ok=True)
verify_commit=call(['git','-C',W,'log','-1','--format=%H','--','kprog/verify'],capture_output=True,text=True,check=True).stdout.strip()
paths=[W/'kprog/verify/run_guest.sh',M/'kprog/verify/verify_guest.py',M/'kprog/verify/verify_b.cpp',Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b')]
fingerprints={str(p):sha(p) for p in paths};bh=sha(paths[-1]);save(R/'verify-source.json',dict(commit=verify_commit,sha256=fingerprints))
for post in ['post-6yvtCV','post-MtIuQx']:
 done=R/'decisions'/(post+'.json')
 if done.exists():continue
 row=(R/(post+'.tsv')).read_text().splitlines()[0].split('\t');key=row[0]+'-'+post;gen=R/'gen';dst=gen/key
 if not (dst/'gen.json').exists():
  print(post,'generation pending',flush=True);continue
 g=json.loads((dst/'gen.json').read_text());rec=dict(post=post,app=row[1],generation=g,verify_commit=verify_commit)
 if g['status']!='generated':
  rec.update(verdict='generation-error',mode='generation-error');save(done,rec);print(post,'generation-error',g['error'],flush=True);continue
 obj=dst/'trusted_x86.bpf.o';art=json.loads((dst/'artifacts.json').read_text())
 from elftools.elf.elffile import ELFFile
 import struct
 offsets=[]
 with obj.open('rb') as object_file:
  for section in ELFFile(object_file).iter_sections():
   if not section['sh_flags']&4:continue
   code=section.data()
   for index in range(0,len(code)-7,8):
    op,regs,offset,imm=struct.unpack_from('<BBhi',code,index)
    if op&7 in (1,2,3) and op&0xe0==0x60:
     base=(regs>>4) if op&7==1 else regs&15
     if base==10 and offset<0:offsets.append(dict(section=section.name,instruction=index//8,offset=offset))
 rec['frame']=dict(max_direct_frame_bytes=max((-x['offset'] for x in offsets),default=0),deepest_accesses=sorted(offsets,key=lambda x:x['offset'])[:4])
 save(R/(post+'-frame.json'),rec['frame'])
 print(post,'frame bytes',rec['frame']['max_direct_frame_bytes'],flush=True)
 index=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'))
 matches=[x for x in index if x['request'].endswith(post)]
 if not matches:raise RuntimeError('No retained object for '+post)
 accepted=[x for x in matches if x['verdict']=='accepted']
 if accepted:
  old=max(accepted,key=lambda x:x['time']);rec.update(retained=old,mode='retained-accepted',verdict='accepted',log=old['log'],object=old['object'])
  save(done,rec);print(post,'retained-accepted',flush=True);continue
 old=max(matches,key=lambda x:x['time']);rec['retained']=old
 q=call(['python3',T/'bsame.py',old['object'],obj],capture_output=True,text=True,check=True);rec['comparison']=q.stdout.strip()
 shape=Path('/workspaces/kprog-raw/verify-baseline-20261202/inner')/(key+'.json')
 shapes=json.loads(shape.read_text()) if shape.exists() else {}
 cp=R/'contexts'/(key+'.json');save(cp,vindex.request_context(row,art,bh,shapes))
 if rec['comparison'].startswith('same '):
  rec.update(object=str(obj),context=str(cp),mode='retained-same',verdict=old['verdict'],log=old['log'])
  save(done,rec);print(post,rec['comparison'],rec['mode'],rec['verdict'],flush=True);continue
 q=call(['python3',T/'vindex.py','claim',obj,cp,'xframe33'],capture_output=True,text=True)
 rec.update(object=str(obj),context=str(cp),claim_rc=q.returncode,claim=q.stdout+q.stderr)
 if q.returncode==0:
  retained=json.loads(q.stdout);rec.update(mode='retained-index',verdict=retained['verdict'],log=retained['log'])
 elif q.returncode==3:rec.update(mode='deferred',verdict='pending')
 elif q.returncode==1:
  save(R/(post+'-attempt.json'),rec)
  assert fingerprints=={str(p):sha(p) for p in paths}
  req=R/'current-load.tsv';req.write_text('\t'.join(row)+'\n')
  env=dict(os.environ,REQ=str(req),INNER='/workspaces/kprog-raw/verify-baseline-20261202/inner',MEM='3G',VCPUS='1',CPUS='8-19')
  with (R/(post+'-guest.log')).open('w') as f:q=call(['bash',W/'kprog/verify/run_guest.sh','1',gen,R/'verdicts'],env=env,stdout=f,stderr=subprocess.STDOUT)
  rec['guest_rc']=q.returncode
  assert fingerprints=={str(p):sha(p) for p in paths}
  vr=json.loads((R/'verdicts'/(key+'.json')).read_text());log=R/'verdicts'/(key+'.log.gz')
  rec.update(mode='first-load',verdict=vr['status'],load=vr,log=str(log))
  save(done,rec)
  if vr['status'] not in ['accepted','refused']:raise RuntimeError('Load infrastructure failed '+post)
  q=call(['python3',T/'vindex.py','add',obj,cp,vr['status'],log,'xframe33'],capture_output=True,text=True,check=True);rec['index_after']=q.stdout
 else:
  save(R/(post+'-claim-error.json'),rec);raise RuntimeError(rec['claim'])
 save(done,rec)
 if rec.get('log'):
  q=call(['python3',T/'vlog.py',rec['log']],capture_output=True,text=True,check=True)
  with (R/'vlog-summary.tsv').open('a') as f:f.write(q.stdout)
  print(q.stdout.strip(),flush=True)
 print(post,rec['comparison'],rec['mode'],rec['verdict'],flush=True)
if all((R/'decisions'/(p+'.json')).exists() for p in ['post-MtIuQx','post-6yvtCV']):
 (R/'load.exit').write_text('0\n')
