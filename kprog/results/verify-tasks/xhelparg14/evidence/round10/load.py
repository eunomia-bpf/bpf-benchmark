import sys,json,subprocess,os,hashlib,time,threading
from pathlib import Path
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools');import vindex
r=Path('/workspaces/kprog-raw/xhelparg14/round10');w=Path('/var/tmp/kprog-worktrees/kprog-xhelparg14');rows={x.split('\t')[2]:x for x in Path('/workspaces/kprog-raw/xhelparg14/all-requests.tsv').read_text().splitlines()};out=r/'verdicts';out.mkdir(exist_ok=True)
base={x['post']:x for x in json.load(open('/workspaces/repository/kprog/results/verify-tasks/xhelparg13/evidence/baselines.json'))};records=[];selected=[]
for v in json.load(open(r/'preflight.json')):
 if base[v['post']]['before'] != 'accepted' and v['post'] != 'post-ByqAD8':continue
 if not v['within_512'] or v['retained']:continue
 q=subprocess.run(['python3',vindex.__file__,'lookup',v['object'],v['context']],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 if q.returncode not in (0,1):raise RuntimeError(q.stderr)
 records.append(dict(post=v['post'],lookup=json.loads(q.stdout)))
 if q.returncode==1:selected.append(v)
(r/'load-lookups.json').write_text(json.dumps(records,indent=2)+'\n');(r/'first-load.tsv').write_text(''.join(rows[v['post']]+'\n' for v in selected))
sha=hashlib.sha256(Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b').read_bytes()).hexdigest();(r/'load-binary.sha256').write_text(sha+'\n');(r/'verify-commit.txt').write_text(subprocess.check_output(['git','-C',str(w),'log','-1','--format=%H','--','kprog/verify'],text=True))
stop=threading.Event();indexed=set();errors=[]
def index_completed():
 try:
  for v in selected:
   if v['post'] in indexed:continue
   key=Path(v['object']).parent.name;j=out/(key+'.json');log=out/(key+'.log.gz')
   if not j.exists():continue
   verdict=json.load(open(j))
   if verdict['status'] in ('accepted','refused'):
    context=json.load(open(v['context']));rec=vindex.add(v['object'],context,verdict['status'],log,'xhelparg16');(r/(v['post']+'-indexed.json')).write_text(json.dumps(rec,indent=2)+'\n')
   indexed.add(v['post']);print(v['post'],verdict['status'],flush=True)
 except Exception as e:errors.append(str(e));stop.set()
def watch():
 while not stop.wait(1):index_completed()
t=threading.Thread(target=watch);t.start()
try:
 if selected:
  env=dict(os.environ,REQ=str(r/'first-load.tsv'),INNER=str(r/'inner'),MEM='3G',VCPUS='2',CPUS='8-19')
  with (r/'guest.log').open('w') as f:subprocess.run(['bash',str(w/'kprog/verify/run_guest.sh'),'2',str(r/'gen'),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,check=True)
finally:stop.set();t.join();index_completed()
assert not errors,errors
assert len(indexed)==len(selected),(indexed,len(selected))
assert hashlib.sha256(Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b').read_bytes()).hexdigest()==sha
(r/'load.done').write_text(time.strftime('%Y-%m-%d %H:%M:%S UTC',time.gmtime())+'\n')
