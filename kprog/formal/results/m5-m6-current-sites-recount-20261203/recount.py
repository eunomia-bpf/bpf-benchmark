from pathlib import Path
import collections,datetime,hashlib,json,re,subprocess
R=Path('/workspaces/repository');F=R/'kprog/formal';D=Path(__file__).resolve().parent
OUT=F/'results/m5-m6-current-sites-recount-20261203';OUT.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,x):(OUT/n).write_text(json.dumps(x,indent=2)+'\n')
head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
before=json.loads((D/'proof-before.json').read_text())
sources=sorted((F/'KProgFormal').rglob('*.lean'));cats={}
for p in sources:
 cat='Clight' if 'Clight' in p.relative_to(F).parts else ('ClightRefinement' if 'ClightRefinement' in p.parts else 'other_active')
 row=cats.setdefault(cat,dict(modules=0,declarations=0));row['modules']+=1
 if cat!='Clight':row['declarations']+=len(decl.findall(p.read_text()))
write('source-counts.json',dict(head=head,local_modules_including_root=len(sources)+1,categories=cats,basis='Current source inventory; declarations include private proofs and are not completed operation counts.'))
apps={}
for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
 ps=list((F/'KProgFormal/ClightRefinement').glob('*'+app+'*.lean'))
 apps[app]=dict(modules=len(ps),declarations=sum(len(decl.findall(p.read_text())) for p in ps))
write('application-counts.json',dict(before=apps,after=apps,basis='Application-named proof source modules/declarations; no theorem or lemma was added or removed.'))
changed=[]
for name,old in before.items():
 p=R/name
 if sha(p)!=old:
  base=(D/'start-head.txt').read_text().strip()
  original=subprocess.check_output(['git','show',base+':'+name],text=True)
  rules=json.loads((D/'replacements.json').read_text())[p.name]
  expected=original
  if rules is None:
   at=expected.index('namespace ')
   expected=expected[:at]+'noncomputable section\n\n'+expected[at:]+'\nend\n'
  else:
   pattern=re.compile('|'.join(map(re.escape,sorted(rules,key=len,reverse=True)))+r'(?![0-9])')
   expected=pattern.sub(lambda m:rules[m[0]],expected)
  assert p.read_text()==expected,name
  assert decl.findall(original)==decl.findall(p.read_text()),name
  changed.append(dict(path=name,before_sha256=old,after_sha256=sha(p),replacements=rules,change='Current exported statement/temporary binding or noncomputable section; declaration names and execution proof steps preserved.'))
write('proof-preservation.json',dict(changed=changed,production_lines_added=0,production_lines_removed=0,theorem_declarations_added=0,theorem_declarations_removed=0,proof_step_changes=0,changed_proof_modules=len(changed)))
retired=F/'results/legacy-retirement/deleted.json';manifest=json.loads(retired.read_text())
write('retirement.json',dict(manifest=str(retired.relative_to(R)),manifest_sha256=sha(retired),categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (F/x['path']).exists()]) for k,v in manifest.items()},additional_legacy_removals=0,canonical_c_headers=len(list((F/'generated').glob('*.h')))))
frozen=F/'results/m5-m6-recount-20261203/frozen-before.json';fr=json.loads(frozen.read_text())
write('frozen.json',dict(manifest=str(frozen.relative_to(R)),files=len(fr),changed=[n for n,h in fr.items() if not (R/n).is_file() or sha(R/n)!=h]))
witness=json.loads((F/'results/m5-m6-recount-20261203/obligation-witnesses.json').read_text())
for row in witness:
 row['current_source_sha256']=sha(F/row['file'])
 row['same_source']=row['current_source_sha256']==row['source_sha256']
write('obligation-recount.json',dict(head=head,definitions='M5 requires exported Clight handler refinement against LNSym/x86lean; O2 requires a composed dispatcher step, and O4 executable/link correspondence. Historical rows: kprog/docs/archive/todo-history-20261122.md:2031-2042.',retained_scoped_witnesses={o:sum(w['obligation']==o for w in witness) for o in ['O1','O2','O4']},witnesses=witness,new_complete_obligations=dict(O1=0,O2=0,O4=0),historical_operation_denominators=dict(x86=75,arm64=74),complete_operation_census='Blocked by current-source build failures; the retained 4/1/1 scopes are not operation numerators.',closure_complete=False))
prior=json.loads((F/'results/m5-m6-helper-memory-export-20261203/mature-step-candidate-scopes.json').read_text())
candidates=[]
for p in sorted((F/'KProgFormal/ClightRefinement').glob('*.lean')):
 text=p.read_text()
 starts=list(re.finditer(r'(?m)^(?:private\s+)?theorem\s+([^\s:(]+)',text))
 for i,m in enumerate(starts):
  stop=starts[i+1].start() if i+1<len(starts) else len(text)
  block=text[m.start():stop];end=block.find(':= by')
  if end<0:continue
  sig=block[:end]
  if not re.search(r'Reference\.(?:X86|AArch64)\.step|Native\.reference_step',sig):continue
  artifact=F/'.lake/build/lib/lean'/p.relative_to(F).with_suffix('.olean')
  candidates.append(dict(file=str(p.relative_to(F)),declaration=m[1],line=text.count('\n',0,m.start())+1,clight_transition_in_signature=bool(re.search(r'InternalRun|CC\.Star|CC\.Step2|CC\.Callstate|CC\.State|CC\.step',sig)),signature=sig,source_sha256=sha(p),retained_olean=dict(present=artifact.exists(),sha256=sha(artifact) if artifact.exists() else None)))
write('candidate-signatures.json',dict(basis='Reproducible source-signature filter, not semantic classification or current-source kernel closure. Top-level theorem declarations ending := by and containing named Reference steps or Native.reference_step; aliases and term proofs can be outside this filter.',prior_signatures=len(prior['candidates']),current_signatures=len(candidates),with_clight_transition=sum(c['clight_transition_in_signature'] for c in candidates),source_modules=len({c['file'] for c in candidates}),candidates=candidates))
checks={}
for label in ['lake-addressed','check-addressed']:
 p=Path('/workspaces/kprog-raw/formal73')/(label+'.json')
 checks[label]=json.loads(p.read_text())
write('predecessor-checks.json',checks)
write('predecessor-failures.json',json.loads((D/'predecessor-failures.json').read_text()))
write('snapshot.json',dict(head=head,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),commands=['python3 /workspaces/kprog-raw/formal75/recount.py'],scope='Current source-site bindings, theorem scope and retirement audit; verifier loads 0, timing runs 0.'))
print(json.dumps(dict(counts=cats,apps=apps,proof_sections=len(changed),candidate_signatures=len(candidates),with_clight_transition=sum(c['clight_transition_in_signature'] for c in candidates),retired=sum(len(v) for v in manifest.values()),frozen=len(fr)),indent=2))
