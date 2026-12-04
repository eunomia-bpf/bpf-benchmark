from pathlib import Path
import datetime,gzip,hashlib,json,re,shutil,subprocess
D=Path('/workspaces/kprog-raw/formal78');R=Path('/workspaces/repository');F=R/'kprog/formal';O=F/'results/m5-m6-clear-contract-recount-20261204';O.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,v):(O/n).write_text(json.dumps(v,indent=2)+'\n')
base=(D/'start-head.txt').read_text().strip();head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();before=json.loads((D/'proof-before.json').read_text())
decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
changed=[]
for name,digest in before.items():
 p=R/name
 if sha(p)==digest:continue
 old=subprocess.check_output(['git','show',base+':'+name],text=True);a=decl.findall(old);b=decl.findall(p.read_text())
 changed.append(dict(path=name,before_sha256=digest,after_sha256=sha(p),declarations_before=len(a),declarations_after=len(b),removed=[n for n in a if n not in b],added=[n for n in b if n not in a]))
write('proof-migration.json',dict(base=base,head=head,changed=changed,production_lines_added=0,production_lines_removed=0,source_semantics='Call-frame clearing now models the exported eight-command loop: ordinary ulong load and assignment, one volatile null-pointer store, and no separate copy temporary.'))
apps={}
for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
 ps=list((F/'KProgFormal/ClightRefinement').glob('*'+app+'*.lean'));apps[app]=dict(modules=len(ps),declarations=sum(len(decl.findall(p.read_text())) for p in ps))
apps_before=json.loads(json.dumps(apps))
for row in changed:
 for app in apps:
  if app in Path(row['path']).stem:apps_before[app]['declarations']+=row['declarations_before']-row['declarations_after']
write('application-counts.json',dict(before=apps_before,after=apps,basis='Application-named source modules and theorem/lemma declarations, including private declarations; these are proof-source counts, not per-program verifier counts.'))
counts={}
for p in (F/'KProgFormal').rglob('*.lean'):
 category='Clight' if 'Clight' in p.relative_to(F).parts else ('ClightRefinement' if 'ClightRefinement' in p.parts else 'other_active')
 row=counts.setdefault(category,dict(modules=0,declarations=0));row['modules']+=1
 if category!='Clight':row['declarations']+=len(decl.findall(p.read_text()))
write('source-counts.json',dict(head=head,categories=counts))
manifest=F/'results/legacy-retirement/deleted.json';retired=json.loads(manifest.read_text())
write('retirement.json',dict(manifest=str(manifest.relative_to(R)),manifest_sha256=sha(manifest),categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (F/x['path']).exists()]) for k,v in retired.items()},additional_removals=0,canonical_c_headers=len(list((F/'generated').glob('*.h')))))
frpath=F/'results/m5-m6-recount-20261203/frozen-before.json';fr=json.loads(frpath.read_text())
write('frozen.json',dict(manifest=str(frpath.relative_to(R)),files=len(fr),changed=[n for n,h in fr.items() if not (R/n).is_file() or sha(R/n)!=h]))
witnesses=json.loads((F/'results/m5-m6-recount-20261203/obligation-witnesses.json').read_text())
for w in witnesses:
 w['current_source_sha256']=sha(F/w['file']);w['same_source']=w['current_source_sha256']==w['source_sha256'];p=F/'.lake/build/lib/lean'/Path(w['file']).with_suffix('.olean');w['olean_present']=p.is_file();w['olean_sha256']=sha(p) if p.is_file() else None
checks={}
for p in D.glob('*.json'):
 v=json.loads(p.read_text())
 if isinstance(v,dict) and 'command' in v and 'exit' in v:
  checks[p.stem]=v;shutil.copy2(p,O/p.name);log=p.with_suffix('.log')
  if log.is_file():
   with gzip.open(O/(log.name+'.gz'),'wb') as f:f.write(log.read_bytes())
write('obligation-recount.json',dict(head=head,retained_scoped_witnesses={o:sum(w['obligation']==o for w in witnesses) for o in ['O1','O2','O4']},new_complete_obligations=dict(O1=0,O2=0,O4=0),historical_operation_denominators=dict(x86=75,arm64=74),witnesses=witnesses,public_query=checks.get('witnesses2',checks.get('witnesses',{})),basis='Six retained scoped statements. Full package compilation does not establish all 149 universal goals.'))
write('checks.json',checks)
statuses={}
for label in ['arm-initial','clear7','lake','lake2','lake3','lake4','check','final-focused','lake5','check2']:
 p=D/(label+'.log')
 if not p.exists():continue
 for line in p.read_text().splitlines():
  m=re.search(r'(Built|Building) (KProgFormal\.ClightRefinement\.\w+) ',line)
  if m:statuses[m[2]]=dict(label=label,success=m[1]=='Built')
for x in changed:
 name='KProgFormal.ClightRefinement.'+Path(x['path']).stem
 x['last_observed_build']=statuses.get(name)
 o=F/'.lake/build/lib/lean/KProgFormal/ClightRefinement'/(Path(x['path']).stem+'.olean')
 x['current_source_has_newer_olean']=o.exists() and o.stat().st_mtime >= (R/x['path']).stat().st_mtime
write('proof-migration.json',dict(base=base,head=head,changed=changed,production_lines_added=0,production_lines_removed=0))
working=subprocess.check_output(['git','diff','--name-only','--','kprog/formal/KProgFormal/ClightRefinement'],text=True).splitlines()
write('uncommitted-proofs.json',working)
(O/'current-proof-diff.patch').write_text(subprocess.check_output(['git','diff',base,'--','kprog/formal/KProgFormal/ClightRefinement'],text=True))
(O/'uncommitted-proof-diff.patch').write_text(subprocess.check_output(['git','diff','--','kprog/formal/KProgFormal/ClightRefinement'],text=True))

for n in ['recount.py','build.sh','monitor.py','Query.lean','InspectDefault.lean','migrate.py','ordinary.py','producer.py','fourth-checks.sh','start-head.txt']:
 if (D/n).is_file():shutil.copy2(D/n,O/n)
commits=[]
for p in sorted(D.glob('*-commit.log')):
 m=re.search(r'commit.sh: pushed ([0-9a-f]+)',p.read_text())
 if m:
  h=m[1];commits.append(dict(hash=h,subject=subprocess.check_output(['git','show','-s','--format=%s',h],text=True).strip(),stat=subprocess.check_output(['git','show','--format=','--numstat',h],text=True)))
write('commits.json',commits)
write('snapshot.json',dict(base=base,head=head,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),verifier_loads=0,timing_runs=0))
errors=[]
for name in ['lake','lake2','lake3','lake4','lake5','check']:
 p=D/(name+'.log')
 if p.exists():errors.append(dict(label=name,failures=[x for x in p.read_text().splitlines() if x.startswith('error: KProgFormal') or x.startswith('✖')]))
write('blockers.json',errors)
print(json.dumps(dict(modules=len(changed),declarations_before=sum(x['declarations_before'] for x in changed),declarations_after=sum(x['declarations_after'] for x in changed),apps_before=apps_before,apps_after=apps,retired=sum(len(v) for v in retired.values()),frozen=len(fr),checks={k:v['exit'] for k,v in checks.items()})))
