from pathlib import Path
import datetime,hashlib,json,re,subprocess
R=Path('/workspaces/repository');F=R/'kprog/formal';D=Path(__file__).resolve().parent
OUT=F/'results/m5-m6-producer-writeback-recount-20261203';OUT.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,x):(OUT/n).write_text(json.dumps(x,indent=2)+'\n')
head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
base=(D/'start-head.txt').read_text().strip()
decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
before=json.loads((D/'proof-before.json').read_text())
rules=json.loads((D/'replacements.json').read_text())
prior=json.loads((F/'results/m5-m6-current-sites-recount-20261203/replacements.json').read_text())
rules['Arm64CiliumCallerConfigHalfDataRead']=prior['Arm64CiliumCallerConfigHalfDataSelect.lean']|prior['Arm64CiliumCallerConfigHalfDataPointer.lean']
rules['Arm64CiliumCallerLinkSite']={'s_trusted_arm64_arm64_sim_xdp_9291':'s_trusted_arm64_arm64_sim_xdp_9393'}
rules['Arm64ProducerInputs']=None;rules['Arm64MemcpyLinkCall']=None
changed=[]
for name,oldhash in before.items():
 p=R/name;old=subprocess.check_output(['git','show',base+':'+name],text=True)
 assert hashlib.sha256(old.encode()).hexdigest()==oldhash,name
 mapping=rules[p.stem]
 if mapping is None:
  at=old.index('namespace ');expected=old[:at]+'noncomputable section\n\n'+old[at:]+'\nend\n'
 else:
  pat=re.compile('|'.join(map(re.escape,sorted(mapping,key=len,reverse=True)))+r'(?![0-9])')
  expected=pat.sub(lambda m:mapping[m[0]],old)
 assert p.read_text()==expected,name
 assert decl.findall(old)==decl.findall(p.read_text()),name
 changed.append(dict(path=name,before_sha256=oldhash,after_sha256=sha(p),theorems=len(decl.findall(old)),replacements=mapping))
write('proof-preservation.json',dict(base=base,head=head,changed=changed,production_lines_added=0,production_lines_removed=0,theorem_declarations_added=0,theorem_declarations_removed=0,execution_proof_steps_changed=0))
sources=sorted((F/'KProgFormal').rglob('*.lean'));cats={}
for p in sources:
 cat='Clight' if 'Clight' in p.relative_to(F).parts else ('ClightRefinement' if 'ClightRefinement' in p.parts else 'other_active')
 row=cats.setdefault(cat,dict(modules=0,declarations=0));row['modules']+=1
 if cat!='Clight':row['declarations']+=len(decl.findall(p.read_text()))
write('source-counts.json',dict(head=head,categories=cats,basis='Current source inventory; declarations include private proofs, not completed operation counts.'))
apps={}
for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
 ps=list((F/'KProgFormal/ClightRefinement').glob('*'+app+'*.lean'))
 apps[app]=dict(modules=len(ps),declarations=sum(len(decl.findall(p.read_text())) for p in ps))
write('application-counts.json',dict(before=apps,after=apps,basis='Application-named proof source modules/declarations; the preservation audit establishes no declaration change.'))
manifestpath=F/'results/legacy-retirement/deleted.json';manifest=json.loads(manifestpath.read_text())
write('retirement.json',dict(manifest=str(manifestpath.relative_to(R)),manifest_sha256=sha(manifestpath),categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (F/x['path']).exists()]) for k,v in manifest.items()},additional_removals=0,canonical_c_headers=len(list((F/'generated').glob('*.h')))))
frpath=F/'results/m5-m6-recount-20261203/frozen-before.json';fr=json.loads(frpath.read_text())
write('frozen.json',dict(manifest=str(frpath.relative_to(R)),files=len(fr),changed=[n for n,h in fr.items() if not (R/n).is_file() or sha(R/n)!=h]))
witness=json.loads((F/'results/m5-m6-recount-20261203/obligation-witnesses.json').read_text())
for w in witness:
 w['current_source_sha256']=sha(F/w['file']);w['same_source']=w['current_source_sha256']==w['source_sha256']
 olean=F/'.lake/build/lib/lean'/Path(w['file']).with_suffix('.olean')
 w['olean_present']=olean.is_file();w['olean_sha256']=sha(olean) if olean.is_file() else None
write('obligation-recount.json',dict(head=head,retained_scoped_witnesses={o:sum(w['obligation']==o for w in witness) for o in ['O1','O2','O4']},witnesses=witness,new_complete_obligations=dict(O1=0,O2=0,O4=0),historical_operation_denominators=dict(x86=75,arm64=74),basis='Retained scopes are not all-operation counts. Source binding edits preserve the existing theorem statements and add no completed obligation.'))
checks={p.stem:json.loads(p.read_text()) for p in D.glob('*.json') if isinstance(json.loads(p.read_text()),dict) and 'command' in json.loads(p.read_text()) and 'exit' in json.loads(p.read_text())}
write('checks.json',checks)
write('snapshot.json',dict(head=head,base=base,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),commands=['python3 /workspaces/kprog-raw/formal76/recount.py'],verifier_loads=0,timing_runs=0))
print(json.dumps(dict(apps=apps,proof_modules=len(changed),proof_theorems=sum(c['theorems'] for c in changed),retired=sum(len(v) for v in manifest.values()),frozen=len(fr),frozen_changed=json.loads((OUT/'frozen.json').read_text())['changed'],checks={k:v['exit'] for k,v in checks.items()})))
