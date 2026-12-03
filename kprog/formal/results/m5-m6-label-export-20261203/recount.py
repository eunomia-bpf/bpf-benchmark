"""Current formal inventory and M6 audit; no coverage inferred from declarations."""
from pathlib import Path
import hashlib,json,re
D=Path(__file__).resolve().parent;F=D.parents[1];R=F.parents[1]
def write(name,value):(D/name).write_text(json.dumps(value,indent=2)+'\n')
DECL=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
files=sorted((F/'KProgFormal').rglob('*.lean'));counts={}
for p in files:
 category='Clight' if 'Clight' in p.relative_to(F).parts else ('ClightRefinement' if 'ClightRefinement' in p.parts else 'other_active')
 c=counts.setdefault(category,dict(modules=0,declarations=0));c['modules']+=1
 if category!='Clight':c['declarations']+=len(DECL.findall(p.read_text()))
write('source-counts.json',dict(local_modules_including_root=len(files)+1,categories=counts,basis='Source theorem/lemma headers including private declarations; no coverage claim.'))
apps={a:dict(modules=len(ps:=list((F/'KProgFormal/ClightRefinement').glob('*'+a+'*.lean'))),declarations=sum(len(DECL.findall(p.read_text())) for p in ps)) for a in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']}
write('application-counts.json',dict(basis='Application-named ClightRefinement source inventory; proof sources unchanged this session.',before=apps,after=apps))
manifest=F/'results/legacy-retirement/deleted.json';retired=json.loads(manifest.read_text())
write('retirement.json',dict(manifest=str(manifest.relative_to(R)),manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest(),categories={k:dict(listed=len(v),still_present=[r['path'] for r in v if (F/r['path']).exists()]) for k,v in retired.items()},additional_removals=0,canonical_c_headers=len(list((F/'generated').glob('*.h')))))
manifest=F/'results/m5-m6-recount-20261203/frozen-before.json';frozen=json.loads(manifest.read_text())
changed=[n for n,h in frozen.items() if not (R/n).is_file() or hashlib.sha256((R/n).read_bytes()).hexdigest()!=h]
write('frozen.json',dict(manifest=str(manifest.relative_to(R)),manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest(),files=len(frozen),changed=changed))
witness=F/'results/m5-m6-recount-20261203/obligation-witnesses.json';ws=json.loads(witness.read_text())
for w in ws:w['current_source_matches_retained_witness']=hashlib.sha256((F/w['file']).read_bytes()).hexdigest()==w['source_sha256']
write('obligation-recount.json',dict(basis='Exact public theorem scopes, separately from current-source build closure.',witnesses=ws,source_witnesses_by_obligation={o:sum(w['obligation']==o for w in ws) for o in ['O1','O2','O4']},new_complete_obligations=dict(O1=0,O2=0,O4=0),current_source_operation_coverage='Blocked before Lean compilation by X86ContextSkb C export syntax error; retained scopes are not a completed-operation census.',historical_operation_denominators=dict(x86=75,arm64=74),closure_complete=False))
print(json.dumps(dict(counts=counts,applications=apps,retired_paths=sum(len(v) for v in retired.values()),frozen_files=len(frozen),frozen_changed=changed),indent=2))
