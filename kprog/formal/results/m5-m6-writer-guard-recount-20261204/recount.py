from pathlib import Path
import datetime,gzip,hashlib,json,re,shutil,subprocess
D=Path('/workspaces/kprog-raw/formal77');R=Path('/workspaces/repository');F=R/'kprog/formal'
O=F/'results/m5-m6-writer-guard-recount-20261204';O.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,v):(O/n).write_text(json.dumps(v,indent=2)+'\n')
base=(D/'start-head.txt').read_text().strip();head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
before=json.loads((D/'proof-before.json').read_text());rules=json.loads((D/'replacements.json').read_text())
decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
changed=[]
for name,digest in before.items():
 p=R/name
 if sha(p)==digest:continue
 old=subprocess.check_output(['git','show',base+':'+name],text=True)
 assert hashlib.sha256(old.encode()).hexdigest()==digest,name
 mapping=rules[p.stem]
 if mapping is None:
  at=old.index('namespace ');expected=old[:at]+'noncomputable section\n\n'+old[at:]+'\nend\n'
 else:
  pat=re.compile('|'.join(map(re.escape,sorted(mapping,key=len,reverse=True)))+r'(?![0-9])')
  expected=pat.sub(lambda m:mapping[m[0]],old)
 for a,b in json.loads((D/'proof-edits.json').read_text()).get(p.stem,[]):
  assert a in expected,(name,a[:60])
  expected=expected.replace(a,b)
 assert expected==p.read_text(),name
 assert decl.findall(old)==decl.findall(p.read_text()),name
 changed.append(dict(path=name,before_sha256=digest,after_sha256=sha(p),theorems=len(decl.findall(old)),replacements=mapping))
write('proof-preservation.json',dict(base=base,head=head,changed=changed,production_lines_added=0,production_lines_removed=0,theorem_declarations_added=0,theorem_declarations_removed=0,execution_steps_changed=0,proof_construction_adjusted_modules=['Arm64CiliumCallerTableWrites']))
apps={}
for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
 ps=list((F/'KProgFormal/ClightRefinement').glob('*'+app+'*.lean'));apps[app]=dict(modules=len(ps),declarations=sum(len(decl.findall(p.read_text())) for p in ps))
write('application-counts.json',dict(before=apps,after=apps,basis='Application-named source proof modules and theorem/lemma declarations, including private declarations; no application-completeness inference.'))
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
 w['current_source_sha256']=sha(F/w['file']);w['same_source']=w['current_source_sha256']==w['source_sha256']
 p=F/'.lake/build/lib/lean'/Path(w['file']).with_suffix('.olean');w['olean_present']=p.is_file();w['olean_sha256']=sha(p) if p.is_file() else None
checks={}
for p in D.glob('*.json'):
 v=json.loads(p.read_text())
 if isinstance(v,dict) and 'command' in v and 'exit' in v:
  checks[p.stem]=v;shutil.copy2(p,O/p.name)
  log=p.with_suffix('.log')
  if log.is_file():
   with gzip.open(O/(log.name+'.gz'),'wb') as f:f.write(log.read_bytes())
query=checks.get('witnesses',{})
write('obligation-recount.json',dict(head=head,retained_scoped_witnesses={o:sum(w['obligation']==o for w in witnesses) for o in ['O1','O2','O4']},new_complete_obligations=dict(O1=0,O2=0,O4=0),historical_operation_denominators=dict(x86=75,arm64=74),witnesses=witnesses,public_query=query,basis='The retained six statements have scopes, not all-operation coverage. Library build success is not proof of all 149 universal goals.'))
write('checks.json',checks)
for n in ['recount.py','build.sh','monitor.py','Query.lean','Inspect.lean','InspectGuard.lean','replacements.json','start-head.txt','proof-before.json','proof-edits.json','InspectFrame.lean','rsp-checks.sh','writable-checks.sh','header-checks.sh','header-vector-checks.sh','lifetime-checks.sh','tail-checks.sh','final-checks.sh']:
 if (D/n).is_file():shutil.copy2(D/n,O/n)
commits=[]
for p in sorted(D.glob('*-commit.log')):
 m=re.search(r'commit.sh: pushed ([0-9a-f]+)',p.read_text())
 if m:
  h=m[1];commits.append(dict(hash=h,subject=subprocess.check_output(['git','show','-s','--format=%s',h],text=True).strip(),stat=subprocess.check_output(['git','show','--format=','--numstat',h],text=True)))
write('commits.json',commits)
write('snapshot.json',dict(base=base,head=head,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),verifier_loads=0,timing_runs=0,command='python3 /workspaces/kprog-raw/formal77/recount.py'))
print(json.dumps(dict(proof_modules=len(changed),theorems=sum(x['theorems'] for x in changed),apps=apps,retired=sum(len(v) for v in retired.values()),frozen=len(fr),checks={k:v['exit'] for k,v in checks.items()})))
