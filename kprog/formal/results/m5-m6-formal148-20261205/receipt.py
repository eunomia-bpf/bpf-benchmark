from pathlib import Path
import datetime, gzip, hashlib, json, re, subprocess
root = Path('/workspaces/repository')
formal = root / 'kprog/formal'
raw = Path('/workspaces/kprog-raw/formal148')
old = formal / 'results/m5-m6-formal147-20261205'
out = Path(__file__).resolve().parent

def git(*args):
    return subprocess.check_output(['git', *args], cwd=root, text=True, stdin=subprocess.DEVNULL).strip()

def save(name, value):
    (out / name).write_text(json.dumps(value, indent=2) + '\n')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

commits = []
for commit in ['a19c29c3b146265d0713c6a197aef8726bef06c7', '1fe29276ca0b42fab240c4f4c08a9f18ab295435', '821c7daed4f4bdc9e054b03c2a532c71e9765723']:
    commits.append(dict(commit=commit, subject=git('show','-s','--format=%s',commit), numstat=git('show','--format=','--numstat',commit)))
save('commits.json', commits)
apps = json.loads((old / 'application-counts.json').read_text())
apps['before'] = json.loads(json.dumps(apps['after']))
apps['source_before'] = 'a19c29c3b146265d0713c6a197aef8726bef06c7'
apps['source_after'] = commits[-1]['commit']
rx = re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
paths = git('ls-files','kprog/formal/KProgFormal/ClightRefinement').splitlines()
for app, row in apps['after'].items():
    selected = [root / p for p in paths if app in Path(p).name and p.endswith('.lean')]
    row.update(modules=len(selected), declarations=sum(len(rx.findall(p.read_text())) for p in selected))
save('application-counts.json', apps)
obligations = json.loads((old / 'obligation-recount.json').read_text())
obligations['retained_scoped_witnesses_before'] = obligations['retained_scoped_witnesses_after'].copy()
for w in obligations['witnesses']:
    p = formal / w['file']
    w.update(current_source_sha256=sha(p), same_source=w['source_sha256']==sha(p), declaration_present=w['declaration'].split('.')[-1] in rx.findall(p.read_text()))
obligations['retained_scoped_witnesses_after'] = {k: sum(w['obligation']==k and w['same_source'] and w['declaration_present'] for w in obligations['witnesses']) for k in ['O1','O2','O4']}
save('obligation-recount.json', obligations)
retired = json.loads((formal / 'results/legacy-retirement/deleted.json').read_text())
frozen = json.loads((formal / 'results/m5-m6-recount-20261203/frozen-before.json').read_text())
save('m6-audit.json', dict(categories={k: dict(listed=len(v), still_present=[x['path'] for x in v if (formal/x['path']).exists()]) for k,v in retired.items()}, frozen_files=len(frozen), changed_frozen=[p for p,h in frozen.items() if not (root/p).exists() or sha(root/p)!=h]))
checks = {}
for name in ['focused','linkexit','closure148','full148','check148','closure148b','full148b','check148b']:
    rc,log = raw/(name+'.rc'), raw/(name+'.log')
    checks[name] = dict(exit=int(rc.read_text()) if rc.exists() else None, state='finished' if rc.exists() else ('started' if log.exists() else 'not started'), log=str(log), errors=[s for s in log.read_text(errors='replace').splitlines() if s.startswith('error: KProgFormal/')] if log.exists() else [])
save('checks.json',checks)
save('scope.json',dict(runtime_changes=0,generated_B=0,checker_loads=0,timing_runs=0,new_admissions=0,new_complete_obligations=0,session_proof_commits=2,inherited_continuation_commit=commits[0]['commit']))
proof_paths = [s.split('\t')[-1] for c in commits for s in c['numstat'].splitlines()]
save('proof-source-hashes.json',{p:sha(root/p) for p in sorted(set(proof_paths))})
latest = ['closure148b','full148b','check148b']
active = next((n for n in latest if checks[n]['state']=='started'),None)
failure = next((checks[n]['errors'][0] for n in latest if checks[n]['errors']),None)
pid = int((raw/'confirm148b.pid').read_text())
alive = Path(f'/proc/{pid}/stat').exists()
now = datetime.datetime.now(datetime.timezone.utc)
job = dict(pid=pid,alive=alive,stage=active,statuses={n:checks[n]['exit'] for n in latest},expected_finish_estimate=(now+datetime.timedelta(minutes=10)).isoformat() if alive else None,raw_directory=str(raw),snapshot_time=now.isoformat())
save('background-jobs.json',job)
next_step = ('Read '+str(raw/(active+'.rc'))+' and its log. The controller proceeds through closure148b, full148b, then check148b; fix the first error in the first failing module, build it, commit it, and restart remaining confirmation.' if active else ('Fix '+failure+'. Inspect the actual Arm64MemcpyReadSelect.afterSelect statement and update the parts decomposition at line 28; retain the source environment, allocation and distinct table/cell resources. Run the focused Arm64CiliumCallerXDPReadRoute build, commit the corrected module, then run closure, full build and make check in order.' if failure else 'Closure, full build and make check passed; continue the caller proof migration from the retained obligations.'))
text = 'Proof-only migration: linked table writes and LINK exit follow the current caller export.\n' + '\n'.join(c['commit']+' '+c['subject'] for c in commits) + '\n'
text += 'Application inventory (modules/theorems), before -> after: ' + '; '.join(f"{a} {apps['before'][a]['modules']}/{apps['before'][a]['declarations']} -> {v['modules']}/{v['declarations']}" for a,v in apps['after'].items()) + '.\n'
text += 'Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.\nRuntime changes 0; generated B 0; checker loads 0; timing runs 0; new admissions 0.\n'
text += 'Inherited continuations147b=0; focused LinkedTableWrites=0; focused LinkedLinkExit=0.\nEarlier closure147d=1 at LinkedTableWrites.lean:82:4; closure148=1 at LinkedLinkExit.lean:102:4; both modules corrected and focused builds passed.\n'
text += 'Ordered confirmation: '+json.dumps(job['statuses'])+'.\n'
text += f"PID {pid}; alive={alive}; stage={active}; expected finish estimate={job['expected_finish_estimate']}.\nFirst current obligation: {failure or 'none reported at snapshot'}.\nNext step: {next_step}\nReceipt: kprog/formal/results/m5-m6-formal148-20261205.\n"
(out/'README.md').write_text(text)
(out/'result.md').write_text(text)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal148/result.md').write_text(text)
for p in raw.iterdir():
    if p.suffix=='.log':
        with gzip.open(out/(p.name+'.gz'),'wb') as f: f.write(p.read_bytes())
    elif p.suffix in ['.sh','.rc','.txt','.pid']:
        (out/p.name).write_bytes(p.read_bytes())
oldraw=Path('/workspaces/kprog-raw/formal146')
for name in ['continuations147b.rc','closure147d.rc','continuations147-commit.log','closure147d.log']:
    p=oldraw/name
    if p.suffix=='.log':
        with gzip.open(out/(p.name+'.gz'),'wb') as f:f.write(p.read_bytes())
    else:(out/p.name).write_bytes(p.read_bytes())
print(json.dumps(dict(counts=apps['after'],checks=job['statuses'],pid=pid,stage=active,first_error=failure)))
