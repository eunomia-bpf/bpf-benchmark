from pathlib import Path
import collections,csv,datetime,hashlib,json,shutil,subprocess
R=Path('/workspaces/kprog-raw/xframe23');Q=Path('/workspaces/kprog-raw/xframe24');W=Path('/var/tmp/kprog-worktrees/kprog-xframe')
D=Q/'receipt25';D.mkdir(exist_ok=True)
def call(a):return subprocess.run([str(x) for x in a],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True).stdout
candidate=call(['git','-C',W,'rev-parse','HEAD']).strip();master=call(['git','-C','/workspaces/repository','rev-parse','HEAD']).strip();now=datetime.datetime.now(datetime.timezone.utc).isoformat()
rows=[x.split('\t') for x in (Q/'all-requests.tsv').read_text().splitlines()]
base=json.loads((R/'baseline-index.json').read_text());extra={x['post']:x for x in json.loads((Q/'extra-baseline.json').read_text())}
landed=json.loads(Path('/workspaces/kprog-raw/xregress5/landed-final/decisions.json').read_text())
accepted={x['post'] for x in landed if x['verdict']=='accepted'}
records=[];decisions=[];counts=collections.defaultdict(collections.Counter);logs=D/'verifier-logs';logs.mkdir(exist_ok=True)
for row in rows:
 run,app,post=row[:3];key=run+'-'+post
 before='accepted' if post in accepted or any(x['verdict']=='accepted' for x in base.get(post,{}).get('records',[])) else 'generation-error' if post=='post-JnVyYp' else 'refused'
 recpath=R/'decisions'/(post+'.json');rec=json.loads(recpath.read_text()) if recpath.exists() else {}
 cp=R/'accepted24/decisions'/(post+'.json')
 if cp.exists():rec=json.loads(cp.read_text())
 if rec:decisions.append(rec)
 g=rec.get('generation',{});start=g.get('source_commit',rec.get('source_commit',''));end=g.get('source_commit_end','')
 candidate_verdict=rec.get('verdict','pending') if ((start==candidate and end==candidate) or (cp.exists() and rec.get('source_commit')==candidate)) else 'pending'
 log=rec.get('log') or rec.get('retained',{}).get('log','');summary=''
 if log and Path(log).exists():
  summary=call(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',log]).strip()
  if rec.get('mode')=='first-load':shutil.copyfile(log,logs/(post+'.log.gz'))
 obj=R/'gen'/key/'trusted_x86.bpf.o';gf=obj.parent/'gen.json';generated=json.loads(gf.read_text()) if gf.exists() else {}
 record=dict(post=post,app=app,before=before,candidate_verdict=candidate_verdict,recorded_verdict=rec.get('verdict',before),recorded_mode=rec.get('mode','baseline'),record_source_start=start,record_source_end=end,generation_status=generated.get('status','pending'),generation_source_start=generated.get('source_commit',''),generation_source_end=generated.get('source_commit_end',''),object=str(obj),log=log,first_log_summary=summary,extra_baseline_error=extra.get(post,{}).get('first_error',''))
 records.append(record);counts[app]['before_'+before]+=1;counts[app]['candidate_'+candidate_verdict]+=1
with (D/'programs.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(records[0]),delimiter='\t');w.writeheader();w.writerows(records)
(D/'counts.json').write_text(json.dumps(dict(counts),indent=2));(D/'decisions.json').write_text(json.dumps(decisions,indent=2))
for p in [Q/'all-requests.tsv',Q/'extra-requests.tsv',Q/'extra-baseline.json',Q/'extra-source-inputs.json',R/'lifetimes24-source.json',R/'reuse24-source.json',R/'lifetimes24-tests.log',R/'precommit-candidate-comparisons24.json',R/'isolated-compiler.json',R/'generation-inputs.json']:
 if p.exists():shutil.copyfile(p,D/p.name)
for sub in ['source-witness24','accepted24/decisions']:
 p=R/sub
 if p.exists():shutil.copytree(p,D/sub,dirs_exist_ok=True)
for n in ['refresh.log','tracee-generation.log','accepted24.log','load-watch.log','generate.log']:
 (D/n).write_text('\n'.join((R/n).read_text().splitlines()[-20:])+'\n')
(D/'candidate.patch').write_text(call(['git','-C',W,'show','--format=','HEAD','--','kprog/verifier_range_shaping.h','kprog/verifier_shaping.py']))
(D/'candidate-commit.txt').write_text(call(['git','-C',W,'show','--no-patch','--format=fuller','HEAD']))
ps=[]
for n in ['refresh.pid','tracee-generation.pid','load-watch.pid','accepted24.pid','reuse24.pid','source-witness24.pid']:
 p=R/n
 if p.exists():
  pid=int(p.read_text());q=subprocess.run(['ps','-p',str(pid),'-o','pid=,sid=,stat=,rss=,etime=,args='],stdin=subprocess.DEVNULL,capture_output=True,text=True)
  ps.append(dict(file=n,pid=pid,process=q.stdout.strip(),running=q.returncode==0))
(D/'processes.json').write_text(json.dumps(ps,indent=2))
(D/'snapshot.json').write_text(json.dumps(dict(time=now,candidate=candidate,shared_master=master,verify_commit=call(['git','-C',W,'log','-1','--format=%H','--','kprog/verify']).strip(),worktree=str(W),raw=[str(R),str(Q)],cohort=66,candidate_completed=sum(x['candidate_verdict']!='pending' for x in records)),indent=2))
print(now,'candidate',candidate[:10],json.dumps(dict(counts),sort_keys=True))
