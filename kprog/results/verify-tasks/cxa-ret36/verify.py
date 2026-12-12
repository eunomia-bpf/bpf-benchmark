"""Measure named frames and record one first load per new B/context."""
import csv,datetime,hashlib,json,os,re,subprocess,sys,time
from pathlib import Path
raw=Path('/workspaces/kprog-raw/cxa-ret36');work=Path('/var/tmp/kprog-worktrees/kprog-cxa-ret36');scratch=Path('/var/tmp/kprog-tmp/cxa-ret36')
index='/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py'
sys.path.insert(0,str(Path(index).parent));from vindex import request_context
state=raw/'verification.json'
def record(**values):
 state.write_text(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),workers=1,kernel_release=Path('/workspaces/.agent-state/kprog-ck/build-arm64/include/config/kernel.release').read_text().strip(),requested_kernel_check='Linux 6.19.6 unperformed',**values),indent=2)+'\n')
def active(pid, text):
 try:return text.encode()in Path('/proc',str(pid),'cmdline').read_bytes()
 except FileNotFoundError:return False
rows=list(csv.reader((raw/'requests.tsv').open(),delimiter='\t'))
record(status='generation complete; measuring frames')
rows=list(csv.reader((raw/'requests.tsv').open(),delimiter='\t'))
ready=[];frames=[]
for row in rows:
 key=row[0]+'-'+row[2];g=raw/'gen'/key
 if not(g/'gen.json').exists():frames.append(dict(request=key,status='generation record absent'));continue
 gen=json.loads((g/'gen.json').read_text())
 if gen['status']!='generated':frames.append(dict(request=key,status='generation error',generation=gen));continue
 ordered=scratch/'cache'/key/'trusted_arm64.bpf.ordered.mir';measured=scratch/(row[2]+'.frame.mir')
 command=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-stop-after=prologepilog',str(ordered),'-o',str(measured)]
 with(raw/(row[2]+'.frame.log')).open('w')as out:
  result=subprocess.run(['bash','-c','ulimit -v 6291456; exec taskset -c 12-13 "$@"','frame',*command],stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT)
 if result.returncode or not measured.exists():frames.append(dict(request=key,status='frame measurement error',exit=result.returncode));continue
 functions={}
 for document in measured.read_text().split('\n---\n'):
  size=re.search(r'^  stackSize: +(\d+)$',document,re.M);name=re.search(r'^name: +(\S+)',document,re.M)
  if size and name:functions[name[1].strip('\"\'')]=(int(size[1]),set(re.findall(r'\b(?:JAL|CALL) +@([A-Za-z0-9_$.-]+)',document.split('body:             |',1)[-1])))
 art=json.loads((g/'artifacts.json').read_text());entry=art['simulator_program']
 def depth(name,seen=frozenset()):
  if name in seen:raise ValueError('recursive frame graph')
  size,calls=functions[name];return ((size+31)//32)*32+max((depth(c,seen|{name})for c in calls if c in functions),default=0)
 if entry not in functions:frames.append(dict(request=key,status='entry frame absent'));continue
 combined=depth(entry);frames.append(dict(request=key,status='measured',source_commit=gen['source_commit'],sizes=[v[0]for v in functions.values()],combined_bytes=combined))
 if combined<=512:ready.append((row,raw/'gen'))
record(status='frames measured',frames=frames)
(raw/'frames.json').write_text(json.dumps(frames,indent=2)+'\n')
# Keep all guest loads serial with the active first-family continuation.
while active(148477,'cxa-amaploops/continue.py') or subprocess.check_output(['ps','-eo','comm='],text=True).count('qemu-system-aar'):time.sleep(10)
inner=raw/'inner';inner.mkdir(exist_ok=True);binary_hash=hashlib.sha256(Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest()
observations=[]
for number,(row,gen_dir)in enumerate(ready):
 key=row[0]+'-'+row[2];g=gen_dir/key;art=json.loads((g/'artifacts.json').read_text());shape_file=inner/(key+'.json')
 shapes=json.loads(shape_file.read_text())
 md=json.loads(Path(row[5]).read_text());resolved={}
 if 'LINUX_KERNEL_VERSION'not in md.get('globals',{})and any(m['name']=='LINUX_KERNEL_VERSION'for m in md['maps']):
  matches=[r for r in csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t')if r['request']==key]
  for retained in reversed(matches):
   prior=json.loads(retained['context'])
   if 'LINUX_KERNEL_VERSION'in prior['globals']:resolved['LINUX_KERNEL_VERSION']=prior['globals']['LINUX_KERNEL_VERSION'];break
 context=request_context(row,art,binary_hash,shapes,resolved);ctx=raw/(key+'.context.json');ctx.write_text(json.dumps(context,indent=2)+'\n')
 claim=subprocess.run(['python3',index,'claim',str(g/'trusted_arm64.bpf.o'),str(ctx),'cxa-ret36'],capture_output=True,text=True)
 (raw/(row[2]+'.claim.log')).write_text(claim.stdout+claim.stderr)
 if claim.returncode==0:observations.append(json.loads(claim.stdout));continue
 if claim.returncode!=1:observations.append(dict(request=key,status='claim deferred'if claim.returncode==3 else'claim error',detail=claim.stdout+claim.stderr));continue
 while subprocess.check_output(['ps','-eo','comm='],text=True).count('qemu-system-aar'):time.sleep(10)
 request=raw/(row[2]+'.load.tsv');request.write_text('\t'.join(row)+'\n');out=raw/('verdicts-'+row[2]);env=dict(os.environ,REQ=str(request),INNER=str(inner),CPUS='8-11',VCPUS='2',MEM='16G')
 record(status='loading',request=key,frames=frames,observations=observations)
 with(raw/(row[2]+'.guest.log')).open('w')as log:
  subprocess.run(['/workspaces/repository/kprog/verify/run_guest_arm64.sh','1',str(gen_dir),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 result_file=out/(key+'.json');log_file=out/(key+'.log.gz')
 if not result_file.exists():observations.append(dict(request=key,status='guest result absent'));continue
 rec=json.loads(result_file.read_text());observations.append(dict(rec,source_commit=json.loads((g/'gen.json').read_text())['source_commit'],log=str(log_file)))
 if rec['status']in('accepted','refused','load-error')and log_file.exists():
  subprocess.run(['python3',index,'add',str(g/'trusted_arm64.bpf.o'),str(ctx),rec['status'],str(log_file),'cxa-ret36'],check=True)
record(status='observed',frames=frames,observations=observations)
(raw/'loads-complete.json').write_text(json.dumps(dict(status='complete',observations=observations),indent=2)+'\n')
