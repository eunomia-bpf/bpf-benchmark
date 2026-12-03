from pathlib import Path
import hashlib,json,re,subprocess
R=Path('/workspaces/repository');F=R/'kprog/formal';D=Path('/workspaces/kprog-raw/formal72')
def write(n,x):(D/n).write_text(json.dumps(x,indent=2)+'\n')
DECL=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
files=sorted((F/'KProgFormal').rglob('*.lean'));counts={}
for p in files:
 cat='Clight' if 'Clight' in p.relative_to(F).parts else ('ClightRefinement' if 'ClightRefinement' in p.parts else 'other_active')
 c=counts.setdefault(cat,dict(modules=0,declarations=0));c['modules']+=1
 if cat!='Clight':c['declarations']+=len(DECL.findall(p.read_text()))
write('source-counts.json',dict(head=subprocess.check_output(['git','-C',str(R),'rev-parse','HEAD'],text=True).strip(),local_modules_including_root=len(files)+1,categories=counts,basis='Current source theorem/lemma declarations; complete-operation coverage counted separately.'))
apps={a:dict(modules=len(ps:=list((F/'KProgFormal/ClightRefinement').glob('*'+a+'*.lean'))),declarations=sum(len(DECL.findall(p.read_text())) for p in ps)) for a in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']}
write('application-counts.json',dict(basis='Application-named proof source modules and declarations.',before=apps,after=apps))
m=F/'results/legacy-retirement/deleted.json';retired=json.loads(m.read_text());write('retirement.json',dict(manifest=str(m.relative_to(R)),manifest_sha256=hashlib.sha256(m.read_bytes()).hexdigest(),categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (F/x['path']).exists()]) for k,v in retired.items()},additional_removals=0,canonical_c_headers=len(list((F/'generated').glob('*.h')))))
m=F/'results/m5-m6-recount-20261203/frozen-before.json';fr=json.loads(m.read_text());changed=[n for n,h in fr.items() if not (R/n).is_file() or hashlib.sha256((R/n).read_bytes()).hexdigest()!=h];write('frozen.json',dict(manifest=str(m.relative_to(R)),files=len(fr),changed=changed))
m=F/'results/m5-m6-recount-20261203/obligation-witnesses.json';ws=json.loads(m.read_text())
for w in ws:w['current_source_matches_retained_witness']=hashlib.sha256((F/w['file']).read_bytes()).hexdigest()==w['source_sha256']
write('obligation-recount.json',dict(basis='Exact retained public theorem scopes, checked against current source hashes.',witnesses=ws,source_witnesses_by_obligation={o:sum(w['obligation']==o for w in ws) for o in ['O1','O2','O4']},new_complete_obligations=dict(O1=0,O2=0,O4=0),historical_operation_denominators=dict(x86=75,arm64=74),closure_complete=False))
write('changed-modules.json',[str(p.relative_to(R)) for p in files if json.loads((D/'formal-before.json').read_text()).get(str(p.relative_to(R)))!=hashlib.sha256(p.read_bytes()).hexdigest()])
print(json.dumps(dict(counts=counts,applications=apps,retired=sum(len(v) for v in retired.values()),frozen=len(fr),frozen_changed=changed),indent=2))
