from pathlib import Path
import sys,json,subprocess,os,hashlib,datetime
R=Path('/workspaces/kprog-raw/xregress8');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');W=Path('/var/tmp/kprog-worktrees/kprog-xregress8')
phase=sys.argv[1];P=R/phase;out=R/(phase+'-verdicts');out.mkdir(exist_ok=True);ctxdir=R/(phase+'-contexts');ctxdir.mkdir(exist_ok=True)
rows=[l.split('\t') for l in (R/'requests.tsv').read_text().splitlines()];src=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],text=True).strip()
sys.path.insert(0,str(T));import vindex
binary=Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b');bh=hashlib.sha256(binary.read_bytes()).hexdigest()
records=[];selected=[]
def operation(op,d,*a):
 p=subprocess.run(['python3',str(T/'vindex.py'),op,d['object'],d['context'],*a],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 with (R/(phase+'-index.jsonl')).open('a') as f:f.write(json.dumps(dict(op=op,post=d['post'],rc=p.returncode,stdout=p.stdout,stderr=p.stderr))+'\n')
 if p.returncode not in (0,1,3):raise RuntimeError(p.stdout+p.stderr)
 return p.returncode,json.loads(p.stdout)
for row in rows:
 key=row[0]+'-'+row[2];g=P/key
 if not (g/'gen.json').exists():continue
 art=json.loads((g/'artifacts.json').read_text());ctx=vindex.request_context(row,art,bh,{})
 cp=ctxdir/(key+'.json');cp.write_text(json.dumps(ctx,indent=2))
 d=dict(post=row[2],key=key,object=str(g/'trusted_x86.bpf.o'),context=str(cp),source_commit=src,verify_commit=subprocess.check_output(['git','-C',str(W),'log','-1','--format=%H','--','kprog/verify'],text=True).strip())
 d['source_snapshot']=(R/'active-snapshot.txt').read_text().strip() if (R/'active-snapshot.txt').exists() else src
 comparisons=[]
 for oldphase in ('master','/workspaces/kprog-raw/xcensus18/gen','/workspaces/kprog-raw/xcensus10/gen'):
  old=(R/oldphase/key/'trusted_x86.bpf.o')
  if old.exists() or Path(str(old)+'.zst').exists():
   c=subprocess.run(['python3',str(T/'bsame.py'),str(old),d['object']],capture_output=True,text=True,check=True)
   comparisons.append(dict(old=str(old),comparison=c.stdout.strip()))
 d['comparisons']=comparisons
 rc,hit=operation('claim',d,'xregress8')
 if rc==0:d.update(status=hit['verdict'],mode='index',log=hit['log'])
 elif rc==1:d.update(status='claimed',mode='first-load');selected.append((row,d))
 else:d.update(status='deferred',claim=hit)
 records.append(d)
(R/(phase+'-results.json')).write_text(json.dumps(records,indent=2))
if selected:
 req=R/(phase+'-load.tsv');req.write_text(''.join('\t'.join(row)+'\n' for row,d in selected))
 env=dict(os.environ,REQ=str(req),MEM='4G',VCPUS='3',CPUS='8-19')
 with (R/(phase+'-guest.log')).open('w') as log:
  p=subprocess.run(['bash',str(W/'kprog/verify/run_guest.sh'),'3',str(P),str(out)],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,env=env)
 for row,d in selected:
  vp=out/(d['key']+'.json')
  if not vp.exists():d.update(status='unresolved');continue
  v=json.loads(vp.read_text());d['status']=v['status'];d['log']=str(out/(d['key']+'.log.gz'))
  if d['status'] in ('accepted','refused'):operation('add',d,d['status'],d['log'],'xregress8')
for d in records:
 if d['status']=='deferred':
  rc,hit=operation('lookup',d)
  if rc==0:d.update(status=hit['verdict'],mode='index',log=hit['log'])
(R/(phase+'-results.json')).write_text(json.dumps(records,indent=2))
for d in records:
 print(d['post'],d['status'],d['mode'],flush=True)
 if d.get('log'):subprocess.run(['python3',str(T/'vlog.py'),d['log']],stdin=subprocess.DEVNULL,check=True)
