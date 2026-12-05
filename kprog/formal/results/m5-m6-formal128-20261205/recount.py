from pathlib import Path
import subprocess,json,re,hashlib,gzip,datetime,shutil
root=Path('/workspaces/repository');f=root/'kprog/formal';r=Path('/workspaces/kprog-raw/formal128');o=f/'results/m5-m6-formal128-20261205';old=f/'results/m5-m6-formal127-20261205'
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True,stdin=subprocess.DEVNULL).strip()
def save(n,v):(o/n).write_text(json.dumps(v,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
base=(r/'base.txt').read_text().strip();commits=(r/'commits.txt').read_text().split();head=commits[-1]
paths=sorted(set(p for c in commits for p in git('show','--format=','--name-only',c).splitlines() if p.endswith('.lean')))
save('commits.json',[dict(commit=c,subject=git('show','-s','--format=%s',c),numstat=git('show','--format=','--numstat',c)) for c in commits]);save('proof-source-hashes.json',{p:sha(root/p) for p in paths})
rx=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)');tracked=git('ls-files','kprog/formal/KProgFormal/ClightRefinement').splitlines()
apps=json.loads((old/'application-counts.json').read_text());apps['before']=json.loads(json.dumps(apps['after']))
for app,row in apps['after'].items():
 ps=[root/p for p in tracked if app in Path(p).name and p.endswith('.lean')];row.update(modules=len(ps),declarations=sum(len(rx.findall(p.read_text())) for p in ps))
apps.update(source_before=base,source_after=head);save('application-counts.json',apps)
a=json.loads((old/'obligation-recount.json').read_text());a['retained_scoped_witnesses_before']=a['retained_scoped_witnesses_after'].copy()
for w in a['witnesses']:
 p=f/w['file'];w.update(current_source_sha256=sha(p),same_source=w['source_sha256']==sha(p),declaration_present=w['declaration'].split('.')[-1] in rx.findall(p.read_text()))
a['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in a['witnesses']) for k in ['O1','O2','O4']};save('obligation-recount.json',a)
retired=json.loads((f/'results/legacy-retirement/deleted.json').read_text());frozen=json.loads((f/'results/m5-m6-recount-20261203/frozen-before.json').read_text());m=dict(categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (f/x['path']).exists()]) for k,v in retired.items()},frozen_files=len(frozen),changed_frozen=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h],canonical_c_headers=len(list((f/'generated').glob('*.h'))),additional_removals=0,cleanup_log='kprog/docs/cleanup-log.md:393; prior retirement entries apply');save('m6-audit.json',m)

print("Cilium",apps["before"]["Cilium"],"->",apps["after"]["Cilium"])
print("O1/O2/O4",a["retained_scoped_witnesses_after"],"M6",sum(len(v) for v in retired.values()),"absent; frozen changes",len(m["changed_frozen"]))
