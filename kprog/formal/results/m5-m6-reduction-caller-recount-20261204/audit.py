from pathlib import Path
import hashlib,json,re,subprocess,datetime
r=Path('/workspaces/repository');f=r/'kprog/formal';d=Path('/workspaces/kprog-raw/formal79')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(d/n).write_text(json.dumps(v,indent=2)+'\n')
retired=json.loads((f/'results/legacy-retirement/deleted.json').read_text())
frozen=f/'results/m5-m6-recount-20261203/frozen-before.json';fr=json.loads(frozen.read_text())
save('m6-audit.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),manifest='kprog/formal/results/legacy-retirement/deleted.json',categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (f/x['path']).exists()]) for k,v in retired.items()},additional_removals=0,canonical_c_headers=len(list((f/'generated').glob('*.h'))),frozen_manifest=str(frozen.relative_to(r)),frozen_files=len(fr),changed_frozen=[n for n,h in fr.items() if not (r/n).is_file() or sha(r/n)!=h]))
decl=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
apps={}
for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
 ps=list((f/'KProgFormal/ClightRefinement').glob('*'+app+'*.lean'));apps[app]=dict(modules=len(ps),declarations=sum(len(decl.findall(p.read_text())) for p in ps))
save('application-before.json',apps)
save('export-inputs.json',{str(p.relative_to(r)):sha(p) for folder,pattern in [(f/'c','*.h'),(f/'c','*.c'),(f/'generated','*.h')] for p in folder.glob(pattern)})
print(json.dumps(json.loads((d/'m6-audit.json').read_text()),separators=(',',':')))
