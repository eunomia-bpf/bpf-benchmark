from pathlib import Path
import json,subprocess,os,hashlib
b=Path('/workspaces/kprog-raw/xtetfilter17');prior=Path('/workspaces/kprog-raw/xtetfilter16');w=Path('/var/tmp/kprog-worktrees/kprog-xtetfilter17');t=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
def run(args,**kw):return subprocess.run(args,stdin=subprocess.DEVNULL,**kw)
def ix(op,o,c,*args):
 p=run(['python3',str(t/'vindex.py'),op,str(o),str(c),*args],capture_output=True,text=True)
 return p.returncode,json.loads(p.stdout) if p.stdout.strip() else {'stderr':p.stderr}
def save(n,x):(b/n).write_text(json.dumps(x,indent=2))
old=json.loads((prior/'validation.json').read_text());rows=[l.split('\t') for l in (b/'requests.tsv').read_text().splitlines()];recs=[];selected=[]
source=json.loads(Path('/workspaces/repository/kprog/results/verify-tasks/xtetfilter16/source.json').read_text());source['source_commit']=run(['git','-C',str(w),'rev-parse','HEAD'],capture_output=True,text=True).stdout.strip();assert run(['git','-C',str(w),'rev-parse','HEAD'],capture_output=True,text=True).stdout.strip()==source['source_commit']
assert hashlib.sha256(Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b').read_bytes()).hexdigest()==source['verify_b_sha256']
assert hashlib.sha256(Path('/workspaces/repository/kprog/verify/verify_guest.py').read_bytes()).hexdigest()==source['verify_files']['kprog/verify/verify_guest.py']
source['verify_commit']=source['source_commit'];source['verify_files']={p:hashlib.sha256((w/p).read_bytes()).hexdigest() for p in source['verify_files']};save('source.json',source)
for row,prev in zip(rows,old):
 key=row[0]+'-'+row[2];d=b/'gen'/key;o=d/'trusted_x86.bpf.o';c=d/'context.json';g=json.loads((d/'gen.json').read_text())
 rec=dict(request=row[2],object=str(o),context=str(c),key=key,previous_object=prev['object'],source_commit=source['source_commit'],verify_commit=source['verify_commit'],generation=g['status']);recs.append(rec)
 if g['status']!='generated':rec['error']=g.get('error');continue
 c.write_text(Path(prev['context']).read_text())
 p=run(['python3',str(t/'bsame.py'),prev['object'],str(o)],capture_output=True,text=True);assert p.returncode in (0,1);rec['comparison']=p.stdout.strip()
 if p.stdout.startswith('same'):
  rc,hit=ix('lookup',o,c);assert rc==0,(rc,hit);rec['verdict']=hit['verdict'];rec['lookup']=hit
 else:
  rc,hit=ix('claim',o,c,'xtetfilter17');rec.update(claim_rc=rc,claim=hit)
  if rc==1:selected.append((row,rec))
  elif rc==0:rec['verdict']=hit['verdict'];rec['lookup']=hit
  elif rc!=3:raise RuntimeError((rc,hit))
 save('validation.json',recs)
print('comparisons complete; first loads',len(selected),flush=True)
assert len(selected)<=1,'unexpected context separation; retain claims for continuation'
for row,rec in selected:
 out=b/'verdicts';out.mkdir(exist_ok=True);req=b/'load.tsv';req.write_text('\t'.join(row)+'\n')
 env=dict(os.environ,REQ=str(req),INNER='/workspaces/kprog-raw/xtetfilter11/round-iterator/inner',CPUS='8-13',VCPUS='2',MEM='2G')
 with (b/'guest.log').open('w') as f:p=run(['bash',str(w/'kprog/verify/run_guest.sh'),'1',str(b/'gen'),str(out)],env=env,stdout=f,stderr=subprocess.STDOUT)
 (b/'guest.exit').write_text(str(p.returncode)+'\n')
 vp=out/(rec['key']+'.json')
 if not vp.exists():raise RuntimeError('guest did not return a verdict; preserve reservation')
 v=json.loads(vp.read_text());assert v['status'] in ('accepted','refused'),v
 rc,hit=ix('add',rec['object'],rec['context'],v['status'],str(out/(rec['key']+'.log.gz')),'xtetfilter17');assert rc==0,(rc,hit)
 save('load.json',dict(verdict=v,index=hit))
for rec in recs:
 if rec['generation']!='generated':continue
 rc,hit=ix('lookup',rec['object'],rec['context']);rec.update(lookup_rc=rc,lookup=hit)
 if rc==0:rec['verdict']=hit['verdict']
save('validation.json',recs)
print(json.dumps(dict(generated=sum(r['generation']=='generated' for r in recs),different=sum(r.get('comparison','').startswith('different') for r in recs),verdicts={v:sum(r.get('verdict')==v for r in recs) for v in ('accepted','refused')},source=source['source_commit'])),flush=True)
(b/'done').write_text('done\n')
