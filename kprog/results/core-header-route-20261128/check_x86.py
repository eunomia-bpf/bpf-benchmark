"""Frozen make check with host CPU placement and read-only guest-console evidence."""
from pathlib import Path
import datetime,fcntl,json,os,re,resource,shlex,subprocess,sys,time,traceback
ROOT=Path('/workspaces/repository');OUT=Path(__file__).resolve().parent
ENTRY=ROOT/'kprog/perf/one-image/Makefile';OBSERVER=ROOT/'kprog/results/native-ebpf-alignment-20261128/current-six-app-check/observe_phases.py'
LOCKS=Path('/workspaces/.agent-state/kprog-lanes/locks');CORPUS=ROOT/'corpus/results';PORT='65061'
NAME=sys.argv[1] if len(sys.argv)>1 else 'x86-check';D=OUT/NAME;D.mkdir(exist_ok=False);(D/'observations').mkdir()
assert len(sys.argv)<=4 and (len(sys.argv)<3 or sys.argv[2]=='--verbose')
verbose=len(sys.argv)>=3
image_review=Path(sys.argv[3]) if len(sys.argv)==4 else OUT/'image-refresh-review.json'
os.sched_setaffinity(0,{19});now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def current():return subprocess.check_output(['docker','image','inspect','--format','{{.Id}}','bpf-benchmark/kprog:current'],text=True).strip()
r=dict(pid=os.getpid(),started_utc=now(),status='running',checks=[],observers=[],parent_address_space_limit=list(resource.getrlimit(resource.RLIMIT_AS)),scope='15:52Z item3 frozen make check/default six apps/1x10s/stats on/8vCPU/64G. Host placement16-19 follows the functional-test CPU allocation; existing VNG diagnostic console retained. No workload/sample/pass/app/guest-command changes. No full timing or same-work acceptance from exit status alone.')
r['diagnostic_verbose']=verbose
def save():(OUT/(NAME+'-controller.json')).write_text(json.dumps(r,indent=2)+'\n')
def native_events(path):
 failures=[];installed=[];active=None
 for number,line in enumerate(path.read_text().splitlines(),1):
  head=re.match(r'^\[[^]]+\] (.*)',line)
  if not head:
   if active is not None:active['text']+='\n'+line
   continue
  active=None;message=head[1]
  if message.startswith('native-loader replaced prog='):installed.append(dict(line=number,text=line))
  elif message.startswith('native-loader failed prog='):
   program=re.search(r'\bprog=(\S*)',message);source=re.search(r'\bsource=(\S*)',message)
   active=dict(line=number,program=program[1],source=source[1] if source else None,text=line,original_kernel_load_succeeded=True);failures.append(active)
 for failure in failures:failure['poison_marker']='__kprog_core_poisoned' in failure['text']
 return dict(log=str(path),installed_events=installed,failed_events=failures,installed_count=len(installed),failed_count=len(failures),poison_failure_count=sum(x['poison_marker'] for x in failures),scope='Terminal native load events, not distinct program names; each failed load already has an original kernel program fd. Marker failure is never accepted as native execution.')
clients=[];job=None;lock_files=[]
try:
 save();image=json.loads(image_review.read_text());assert image['all_commands_passed'] and image['all_payload_bytes_equal'];r['image']=image['image']
 assert current()==r['image']
 apps=re.search(r'^ORDER \?= (.*)$',ENTRY.read_text(),re.M)[1].split();names={a.replace('/','__'):a for a in apps};r['apps']=apps
 lock_files.append(open(LOCKS/'image','a'));lock_files.append(open(LOCKS/'batch','a'))
 image_lock,batch=lock_files
 fcntl.flock(image_lock,fcntl.LOCK_SH);fcntl.flock(batch,fcntl.LOCK_EX)
 assert current()==r['image'];previous={p.name for p in CORPUS.iterdir()};started=set();heartbeat=time.monotonic()
 cmd=['make','-f',str(ENTRY),'check','CPUS=16-19','LOGS='+str(D/'logs'),'VNG_FLAGS=--console '+PORT+(' --verbose' if verbose else '')]
 r.update(command=cmd,source_revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip());save()
 with (D/'check.log').open('wb') as log:
  job=subprocess.Popen(cmd,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
  while job.poll() is None:
   for run in CORPUS.iterdir():
    if run.name in previous or run.name in started or not (run/'details/shim-logs').is_dir():continue
    logs=list((run/'details/shim-logs').glob('*.baseline.log'))
    if not logs:continue
    if len(logs)!=1:raise RuntimeError(('ambiguous phase logs',str(run)))
    app=names[logs[0].name[:-len('.baseline.log')]];dest=D/'observations'/run.name
    remote=shlex.join(['python3',str(OBSERVER),app,str(dest),str(run)])
    command=['vng','--console-client',PORT,'--remote-cmd',remote]
    stdout=(D/('observer-'+run.name+'.log')).open('wb')
    client=subprocess.Popen(command,cwd=ROOT,stdin=subprocess.PIPE,stdout=stdout,stderr=subprocess.STDOUT)
    row=dict(app=app,run=str(run),pid=client.pid,command=command,output=str(dest),started_utc=now());r['observers'].append(row);clients.append((client,stdout,row));started.add(run.name);save()
   changed=False
   for client,stream,row in clients:
    if 'returncode' not in row and client.poll() is not None:
     row.update(returncode=client.returncode,ended_utc=now());client.stdin.close();stream.close();changed=True
   if changed:save()
   if time.monotonic()-heartbeat>=15:
    r['heartbeat_utc']=now();save();heartbeat=time.monotonic()
   time.sleep(0.25)
  r['make_returncode']=job.returncode
 for line in (D/'logs/check.log').read_text().splitlines():
  match=re.fullmatch(r'(\S+) check (\S+) rc=(-?\d+) run=(.*)',line);assert match,line
  row=dict(ended_utc=match[1],app=match[2],returncode=int(match[3]),run=match[4]);r['checks'].append(row)
  if row['run']:
   app_json=Path(row['run'])/'details/apps'/(row['app'].replace('/','__')+'.json')
   row['app_json']=str(app_json);row['app_status']=json.loads(app_json.read_text()).get('status')
   native_log=Path(row['run'])/'details/shim-logs'/(row['app'].replace('/','__')+'.post_rejit.log')
   if native_log.exists():row['native_events']=native_events(native_log)
   else:row['native_log_absent']=True
 r['functional_pass']=len(r['checks'])==len(apps) and all(c['returncode']==0 and c.get('app_status')=='ok' and c.get('native_events',{}).get('failed_count')==0 for c in r['checks'])
 r['image_unchanged']=current()==r['image'];r['status']='complete'
except Exception:r.update(status='failed',exception=traceback.format_exc());save()
finally:
 if job is not None and job.poll() is None:
  # An observer error must not stop the authorized frozen check.
  r['make_returncode']=job.wait()
 for client,stream,row in clients:
  if client.poll() is None:client.terminate();row['terminated_after_check']=True
  row.update(returncode=client.wait(),ended_utc=now());client.stdin.close();stream.close()
 for lock in reversed(lock_files):lock.close()
 r['ended_utc']=now();save();print(json.dumps(r),flush=True)
raise SystemExit(0 if r.get('functional_pass') and r.get('image_unchanged') else 1)
