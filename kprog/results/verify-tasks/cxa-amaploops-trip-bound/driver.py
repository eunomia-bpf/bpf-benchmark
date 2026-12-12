"""Generate the bounded-copy B and record its first serial load."""
import datetime,hashlib,json,os,re,signal,subprocess,sys,time
from pathlib import Path
raw=Path('/workspaces/kprog-raw/cxa-amaploops/trip-bound');parent=raw.parent;scratch=Path('/var/tmp/kprog-tmp/cxa-amaploops/trip-bound');work=Path('/var/tmp/kprog-worktrees/kprog-cxa-amaploops')
index='/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py';sys.path.insert(0,str(Path(index).parent));from vindex import request_context
row=(raw/'requests.tsv').read_text().splitlines()[0].split('\t');key=row[0]+'-'+row[2];state=raw/'result.json'
def record(**values):state.write_text(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),workers=1,kernel_release=Path('/workspaces/.agent-state/kprog-ck/build-arm64/include/config/kernel.release').read_text().strip(),requested_kernel_check='Linux 6.19.6 unperformed',**values),indent=2)+'\n')
def active(pid,text):
 try:return text.encode()in Path('/proc',str(pid),'cmdline').read_bytes()
 except FileNotFoundError:return False
paused=False
if active(150974,'cxa-arg34/generate.py'):
 # This continuation owns the earlier argument-family generation.
 state_text=Path('/proc/150974/status').read_text()
 if not any(line.startswith('State:') and 'T' in line for line in state_text.splitlines()):
  os.killpg(150974,signal.SIGSTOP);paused=True
  (raw/'generation-slot.json').write_text(json.dumps(dict(paused_pid=150974,reason='first-family copy bound generation',workers=1))+'\n')
record(status='generating',source_commit=subprocess.check_output(['git','-C',str(work),'rev-parse','HEAD'],text=True).strip())
try:
 with(raw/'generation.log').open('w')as out:
  env=dict(os.environ,ARCH='arm64',KERNEL_BTF='/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux')
  generated=subprocess.run(['bash','-c','ulimit -v 6291456; exec taskset -c 12-13 python3 -I "$1"','generation',str(raw/'generate.py')],env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT)
 g=raw/'gen'/key
 if generated.returncode or not(g/'gen.json').exists()or json.loads((g/'gen.json').read_text()).get('status')!='generated':record(status='generation error',exit=generated.returncode);raise SystemExit(1)
 art=json.loads((g/'artifacts.json').read_text());gen=json.loads((g/'gen.json').read_text());candidate=gen.get('source_commit_end',gen['source_commit'])
 ordered=scratch/'cache'/key/'trusted_arm64.bpf.ordered.mir';frame=scratch/'measured-frame.mir'
 command=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295','-start-before=prologepilog','-stop-after=prologepilog',str(ordered),'-o',str(frame)]
 with(raw/'frame.log').open('w')as out:measured=subprocess.run(['bash','-c','ulimit -v 6291456; exec taskset -c 12-13 "$@"','frame',*command],stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT)
 if measured.returncode or not frame.exists():record(status='frame measurement error',source_commit=candidate,exit=measured.returncode);raise SystemExit(1)
 functions={}
 for doc in frame.read_text().split('\n---\n'):
  size=re.search(r'^  stackSize: +(\d+)$',doc,re.M);name=re.search(r'^name: +(\S+)',doc,re.M)
  if size and name:functions[name[1].strip('\"\'')]=(int(size[1]),set(re.findall(r'\b(?:JAL|CALL) +@([A-Za-z0-9_$.-]+)',doc.split('body:             |',1)[-1])))
 def depth(name,seen=frozenset()):
  if name in seen:raise ValueError('recursive frame graph')
  size,calls=functions[name];return ((size+31)//32)*32+max((depth(c,seen|{name})for c in calls if c in functions),default=0)
 if art['simulator_program']not in functions:record(status='entry frame absent',source_commit=candidate);raise SystemExit(1)
 combined=depth(art['simulator_program']);frames=dict(sizes=[v[0]for v in functions.values()],combined_bytes=combined)
 (raw/'frames.json').write_text(json.dumps(frames,indent=2)+'\n')
finally:
 if paused and active(150974,'cxa-arg34/generate.py'):
  os.killpg(150974,signal.SIGCONT)
  (raw/'resumed-argument-generation.json').write_text(json.dumps(dict(pid=150974,time=datetime.datetime.now(datetime.timezone.utc).isoformat()))+'\n')
# The retained MIR captures and B are on persistent storage.
import shutil
removed=[]
if scratch.exists():
 removed=[dict(path=str(q),bytes=q.stat().st_size)for q in scratch.rglob('*')if q.is_file()]
 shutil.rmtree(scratch)
(raw/'cleanup.json').write_text(json.dumps(removed,indent=2)+'\n')
if combined>512:record(status='frame above 512 bytes',source_commit=candidate,frames=frames);raise SystemExit(0)
record(status='serial load queued',source_commit=candidate,frames=frames)
while active(148477,'cxa-amaploops/continue.py')or subprocess.check_output(['ps','-eo','comm='],text=True).count('qemu-system-aar'):time.sleep(10)
reference=json.loads((parent/(key+'.context.json')).read_text());context=request_context(row,art,hashlib.sha256(Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest(),reference['inner_shapes'],reference['globals']);ctx=raw/(key+'.context.json');ctx.write_text(json.dumps(context,indent=2)+'\n')
claim=subprocess.run(['python3',index,'claim',str(g/'trusted_arm64.bpf.o'),str(ctx),'cxa-amaploops'],capture_output=True,text=True);(raw/'claim.log').write_text(claim.stdout+claim.stderr)
if claim.returncode==0:observed=json.loads(claim.stdout);verdict=observed['verdict'];log=observed['log']
elif claim.returncode==1:
 env=dict(os.environ,REQ=str(raw/'requests.tsv'),INNER=str(parent/'inner'),CPUS='8-11',VCPUS='2')
 with(raw/'guest.log').open('w')as out:subprocess.run(['/workspaces/repository/kprog/verify/run_guest_arm64.sh','1',str(raw/'gen'),str(raw/'verdicts')],env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT)
 result=raw/'verdicts'/(key+'.json');log=str(raw/'verdicts'/(key+'.log.gz'))
 if not result.exists():record(status='guest result absent',source_commit=candidate,frames=frames);raise SystemExit(1)
 observed=json.loads(result.read_text());verdict=observed['status']
 if verdict in('accepted','refused','load-error')and Path(log).exists():
  with(raw/'index-add.log').open('w')as out:subprocess.run(['python3',index,'add',str(g/'trusted_arm64.bpf.o'),str(ctx),verdict,log,'cxa-amaploops'],stdout=out,stderr=subprocess.STDOUT,check=True)
else:record(status='claim deferred'if claim.returncode==3 else'claim error',source_commit=candidate,frames=frames,detail=claim.stdout+claim.stderr);raise SystemExit(0)
record(status='observed',source_commit=candidate,frames=frames,verdict=verdict,log=log)
if verdict=='accepted'and work.exists():
 with(raw/'land.log').open('w')as out:land=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','land','cxa-amaploops'],stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT)
 if land.returncode:record(status='accepted; landing needs continuation',source_commit=candidate,frames=frames,log=log,landing_exit=land.returncode);raise SystemExit(0)
 with(raw/'harvest.log').open('w')as out:subprocess.run(['python3','-I','/workspaces/kprog-raw/cxa-arg34/harvest.py',str(raw),'cxa-amaploops'],stdout=out,stderr=subprocess.STDOUT,check=True)
 record(status='landed and harvested',source_commit=candidate,landed_commit=subprocess.check_output(['git','-C','/workspaces/repository','rev-parse','HEAD'],text=True).strip(),frames=frames,log=log)
