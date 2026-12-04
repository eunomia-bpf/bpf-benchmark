from pathlib import Path
import datetime,gzip,hashlib,json,re,shutil,subprocess
R=Path('/workspaces/repository');F=R/'kprog/formal';D=Path('/workspaces/kprog-raw/formal79');O=F/'results/m5-m6-reduction-caller-recount-20261204'
O.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,v):(O/n).write_text(json.dumps(v,indent=2)+'\n')
base=(D/'start-head.txt').read_text().strip();head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
commits=[];paths=set()
for p in D.glob('*-commit.log'):
 m=re.search(r'commit.sh: pushed ([0-9a-f]+)',p.read_text())
 if not m:continue
 h=m[1]
 files=subprocess.check_output(['git','diff-tree','--no-commit-id','--name-only','-r',h],text=True).splitlines()
 paths.update(x for x in files if x.startswith('kprog/formal/KProgFormal/ClightRefinement/'))
 commits.append(dict(hash=h,subject=subprocess.check_output(['git','show','-s','--format=%s',h],text=True).strip(),files=files))
working=subprocess.check_output(['git','diff','--name-only','--','kprog/formal/KProgFormal/ClightRefinement'],text=True).splitlines();paths.update(working)
changed=[]
for name in sorted(paths):
 p=R/name;old=subprocess.check_output(['git','show',base+':'+name],text=True);a=decl.findall(old);b=decl.findall(p.read_text())
 ol=F/'.lake/build/lib/lean/KProgFormal/ClightRefinement'/(p.stem+'.olean')
 changed.append(dict(path=name,before_sha256=hashlib.sha256(old.encode()).hexdigest(),after_sha256=sha(p),declarations_before=len(a),declarations_after=len(b),removed=[n for n in a if n not in b],added=[n for n in b if n not in a],committed=name not in working,olean_newer_than_proof_source=ol.is_file() and ol.stat().st_mtime>=p.stat().st_mtime))
write('proof-migration.json',dict(base=base,head=head,changed=changed,production_lines_added=0,production_lines_removed=0))
apps={}
for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
 ps=list((F/'KProgFormal/ClightRefinement').glob('*'+app+'*.lean'));apps[app]=dict(modules=len(ps),declarations=sum(len(decl.findall(p.read_text())) for p in ps))
before=json.loads(json.dumps(apps))
for row in changed:
 for app in before:
  if app in Path(row['path']).stem:before[app]['declarations']+=row['declarations_before']-row['declarations_after']
write('application-counts.json',dict(before=before,after=apps,basis='Application-named source modules and theorem/lemma declarations including private declarations; these are proof counts, not verifier counts.'))
w=json.loads((F/'results/m5-m6-recount-20261203/obligation-witnesses.json').read_text())
for x in w:
 x['current_source_sha256']=sha(F/x['file']);x['same_source']=x['source_sha256']==x['current_source_sha256']
 p=F/'.lake/build/lib/lean'/Path(x['file']).with_suffix('.olean');x['olean_present']=p.is_file();x['olean_sha256']=sha(p) if p.is_file() else None
checks={}
for p in D.glob('*.json'):
 v=json.loads(p.read_text())
 if isinstance(v,dict) and 'command' in v and 'exit' in v:
  checks[p.stem]=v;shutil.copy2(p,O/p.name)
  log=p.with_suffix('.log')
  if log.is_file():
   with gzip.open(O/(log.name+'.gz'),'wb') as z:z.write(log.read_bytes())
predecessor={}
for label in ['lake5','witnesses2','check2']:
 p=Path('/workspaces/kprog-raw/formal78')/(label+'.json')
 if p.is_file():
  predecessor[label]=json.loads(p.read_text())
  log=p.with_suffix('.log')
  if log.is_file():
   with gzip.open(O/('predecessor-'+log.name+'.gz'),'wb') as z:z.write(log.read_bytes())
write('predecessor-checks.json',predecessor)
write('checks.json',checks)
write('obligation-recount.json',dict(head=head,retained_scoped_witnesses={o:sum(x['obligation']==o for x in w) for o in ['O1','O2','O4']},new_complete_obligations=dict(O1=0,O2=0,O4=0),historical_operation_denominators=dict(x86=75,arm64=74),witnesses=w,public_query=checks.get('witnesses2',checks.get('witnesses')),basis='Six retained scoped statements; compilation does not establish all 149 universal operation goals.'))
write('commits.json',commits);write('uncommitted-proofs.json',working)
(O/'current-proof-diff.patch').write_text(subprocess.check_output(['git','diff',base,'--',*sorted(paths)],text=True))
(O/'uncommitted-proof-diff.patch').write_text(subprocess.check_output(['git','diff','--',*working],text=True) if working else '')
for n in ['m6-audit.json','self-review.json','input-drift.json','export-inputs.json','write_report.py','full-checks.sh','focused.sh','export-comparison.json','export-hashes.json','WitnessesCore.lean','WitnessSub.lean','next-checks.sh','audit.py','recount.py','build.sh','monitor.py','Query.lean','start-head.txt','inherited.patch','migrate-push.py']:
 if (D/n).is_file():shutil.copy2(D/n,O/n)
errors=[]
for label in checks:
 p=D/(label+'.log')
 if p.exists():errors.append(dict(label=label,failures=[l for l in p.read_text().splitlines() if l.startswith('error: KProgFormal') or l.startswith('✖')]))
write('blockers.json',errors)
write('snapshot.json',dict(base=base,head=head,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),verifier_loads=0,timing_runs=0))
print(json.dumps(dict(modules=len(changed),committed=sum(x['committed'] for x in changed),declarations_before=sum(x['declarations_before'] for x in changed),declarations_after=sum(x['declarations_after'] for x in changed),applications=apps,checks={k:v['exit'] for k,v in checks.items()})))
