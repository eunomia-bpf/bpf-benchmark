from pathlib import Path
import gzip, hashlib, json, re, subprocess, datetime, os
root = Path('/workspaces/repository')
formal = root / 'kprog/formal'
raw = Path('/workspaces/kprog-raw/formal154')
out = Path(__file__).resolve().parent
old = formal / 'results/m5-m6-formal153-20261205'
def save(name, value):
    (out/name).write_text(json.dumps(value, indent=2) + '\n')
def git(*args):
    return subprocess.check_output(['git',*args], cwd=root, text=True, stdin=subprocess.DEVNULL).strip()
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
commits = []
for log in sorted(raw.glob('*-commit.log')):
    match = re.search(r'commit.sh: (?:pushed|committed) ([0-9a-f]{40})',log.read_text())
    if match:
        c = match[1]
        if c not in [x['commit'] for x in commits]:
            commits.append(dict(commit=c,subject=git('show','-s','--format=%s',c),numstat=git('show','--format=','--numstat',c)))
save('commits.json',commits)
apps=json.loads((old/'application-counts.json').read_text())
apps['before']=json.loads(json.dumps(apps['after']))
apps['source_before']=json.loads((old/'commits.json').read_text())[-1]['commit']
apps['source_after']=git('rev-parse','HEAD')
rx=re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
paths=git('ls-files','kprog/formal/KProgFormal/ClightRefinement').splitlines()
for app,row in apps['after'].items():
    selected=[root/p for p in paths if app in Path(p).name and p.endswith('.lean')]
    row.update(modules=len(selected),declarations=sum(len(rx.findall(p.read_text())) for p in selected))
save('application-counts.json',apps)
ob=json.loads((old/'obligation-recount.json').read_text())
ob['retained_scoped_witnesses_before']=ob['retained_scoped_witnesses_after'].copy()
for w in ob['witnesses']:
    p=formal/w['file']
    w.update(current_source_sha256=sha(p),same_source=w['source_sha256']==sha(p),declaration_present=w['declaration'].split('.')[-1] in rx.findall(p.read_text()))
ob['retained_scoped_witnesses_after']={k:sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in ob['witnesses']) for k in ['O1','O2','O4']}
save('obligation-recount.json',ob)
checks={}
for rc in sorted(raw.glob('*.rc')):
    name=rc.stem;log=raw/(name+'.log')
    errors=[x[:500] for x in log.read_text(errors='replace').splitlines() if x.startswith('error:')] if log.exists() else []
    checks[name]=dict(exit_status=int(rc.read_text().strip()),first_error=next((x for x in errors if '.lean:' in x),None),log=str(log) if log.exists() else None)
for name in ['closure154','closure154b','closure154c','closure154d','closure154e','closure154f','closure154g','closure154h','full154','check154']:
    checks.setdefault(name,dict(exit_status=None,first_error=None))
save('checks.json',checks)
retired=json.loads((formal/'results/legacy-retirement/deleted.json').read_text())
frozen=json.loads((formal/'results/m5-m6-recount-20261203/frozen-before.json').read_text())
save('m6-audit.json',dict(categories={k:dict(listed=len(v),still_present=[x['path'] for x in v if (formal/x['path']).exists()]) for k,v in retired.items()},frozen_files=len(frozen),changed_frozen=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h]))
save('scope.json',dict(runtime_changes=0,generated_B=0,checker_loads=0,timing_runs=0,new_admissions=0,new_complete_obligations=0,proof_commits=len(commits)))
changed=git('diff','--name-only',apps['source_before'],'--','kprog/formal/KProgFormal').splitlines()
save('proof-source-hashes.json',{p:sha(root/p) for p in changed if (root/p).is_file()})
for p in raw.iterdir():
    if p.name == 'task.txt': continue
    if p.is_file() and p.suffix in ['.sh','.txt','.rc','.pid','.lean']:
        (out/p.name).write_bytes(p.read_bytes())
    elif p.is_file() and p.suffix=='.log':
        with gzip.open(out/(p.name+'.gz'),'wb') as f: f.write(p.read_bytes())
print(json.dumps(dict(counts=apps['after'],checks={k:v['exit_status'] for k,v in checks.items()}),separators=(',',':')))
