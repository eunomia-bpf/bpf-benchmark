from pathlib import Path
import gzip
import hashlib
import json
import re
import subprocess

repo = Path('/workspaces/repository')
raw = Path('/workspaces/kprog-raw/formal156')
out = repo / 'kprog/formal/results/m5-m6-formal156-20261206'
prior = repo / 'kprog/formal/results/m5-m6-formal155-20261205'
out.mkdir(parents=True, exist_ok=True)

def write(name, value):
    (out / name).write_text(json.dumps(value, indent=2) + '\n')

checks = {}
for p in sorted(raw.glob('*.rc')):
    log = p.with_suffix('.log')
    lines = log.read_text(errors='replace').splitlines() if log.exists() else []
    checks[p.stem] = dict(exit_status=int(p.read_text()),
        first_error=next((x for x in lines if x.startswith('error:')), None),
        last_line=lines[-1] if lines else None,
        log=str(log) if log.exists() else None)
write('checks.json', checks)

commits = []
for p in sorted(raw.glob('*-commit.log')):
    for commit in re.findall(r'commit.sh: pushed ([0-9a-f]{40})', p.read_text()):
        subject = subprocess.check_output(['git', 'show', '-s', '--format=%s', commit], cwd=repo, text=True).strip()
        stat = subprocess.check_output(['git', 'show', '--format=', '--numstat', commit], cwd=repo, text=True).strip()
        commits.append(dict(commit=commit, subject=subject, numstat=stat))
write('commits.json', commits)

counts = json.loads((prior / 'application-counts.json').read_text())
root = repo / 'kprog/formal/KProgFormal/ClightRefinement'
for app in counts['after']:
    files = list(root.glob('*' + app + '*.lean'))
    counts['after'][app] = dict(modules=len(files), declarations=sum(
        len(re.findall(r'^(?:private\s+)?theorem\s', p.read_text(), re.M)) for p in files))
counts['before'] = json.loads((prior / 'application-counts.json').read_text())['after']
counts['source_before'] = (raw / 'focus-source.txt').read_text().strip()
counts['source_after'] = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo, text=True).strip()
counts['basis'] = 'Application-named proof modules and theorem declarations; package closure is recorded separately.'
write('application-counts.json', counts)

witnesses = json.loads((prior / 'obligation-recount.json').read_text())
for witness in witnesses['witnesses']:
    p = repo / 'kprog/formal' / witness['file']
    witness['current_source_sha256'] = hashlib.sha256(p.read_bytes()).hexdigest()
    witness['same_source'] = witness['current_source_sha256'] == witness['source_sha256']
write('obligation-recount.json', witnesses)
write('scope.json', dict(runtime_changes=0, generated_B=0, checker_loads=0,
    timing_runs=0, new_admissions=0, new_complete_obligations=0, proof_commits=len(commits)))
hashes = {}
for c in commits:
    for line in c['numstat'].splitlines():
        path = line.split('\t')[-1]
        if (repo / path).is_file():
            hashes[path] = hashlib.sha256((repo / path).read_bytes()).hexdigest()
write('proof-source-hashes.json', hashes)

for p in raw.iterdir():
    if p.suffix == '.log':
        with gzip.open(out / (p.name + '.gz'), 'wb') as f:
            f.write(p.read_bytes())
    elif p.suffix in ['.sh', '.rc', '.lean', '.txt', '.py', '.json']:
        (out / p.name).write_bytes(p.read_bytes())
print('receipt', out)
print('proof commits', len(commits), 'application counts', counts['after'])
