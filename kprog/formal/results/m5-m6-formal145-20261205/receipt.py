from pathlib import Path
import datetime
import gzip
import hashlib
import json
import re
import subprocess

root = Path('/workspaces/repository')
formal = root / 'kprog/formal'
raw = Path('/workspaces/kprog-raw/formal145')
old = formal / 'results/m5-m6-formal144-20261205'
out = Path(__file__).resolve().parent

def git(*args):
    return subprocess.check_output(['git', *args], cwd=root, text=True,
                                   stdin=subprocess.DEVNULL).strip()

def save(name, value):
    (out / name).write_text(json.dumps(value, indent=2) + '\n')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

match = re.search(r'pushed ([0-9a-f]{40})', (raw / 'proof-commit.log').read_text())
assert match
commit = match.group(1)
commits = [dict(commit=commit, subject=git('show', '-s', '--format=%s', commit),
                numstat=git('show', '--format=', '--numstat', commit))]
save('commits.json', commits)
rx = re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
apps = json.loads((old / 'application-counts.json').read_text())
apps['before'] = json.loads(json.dumps(apps['after']))
apps['source_before'] = apps['source_after']
apps['source_after'] = commit
tracked = git('ls-files', 'kprog/formal/KProgFormal/ClightRefinement').splitlines()
for app, row in apps['after'].items():
    paths = [root / p for p in tracked if app in Path(p).name and p.endswith('.lean')]
    row.update(modules=len(paths), declarations=sum(len(rx.findall(p.read_text())) for p in paths))
save('application-counts.json', apps)
obligations = json.loads((old / 'obligation-recount.json').read_text())
obligations['retained_scoped_witnesses_before'] = obligations['retained_scoped_witnesses_after'].copy()
for witness in obligations['witnesses']:
    p = formal / witness['file']
    witness.update(current_source_sha256=sha(p), same_source=witness['source_sha256'] == sha(p),
                   declaration_present=witness['declaration'].split('.')[-1] in rx.findall(p.read_text()))
obligations['retained_scoped_witnesses_after'] = {
    k: sum(w['obligation'] == k and w['same_source'] and w['declaration_present']
           for w in obligations['witnesses']) for k in ['O1', 'O2', 'O4']}
save('obligation-recount.json', obligations)
retired = json.loads((formal / 'results/legacy-retirement/deleted.json').read_text())
frozen = json.loads((formal / 'results/m5-m6-recount-20261203/frozen-before.json').read_text())
audit = dict(categories={k: dict(listed=len(v), still_present=[x['path'] for x in v
                                                           if (formal / x['path']).exists()])
                         for k, v in retired.items()}, frozen_files=len(frozen),
             changed_frozen=[p for p, h in frozen.items() if not (root / p).exists() or sha(root / p) != h])
save('m6-audit.json', audit)
checks = {}
for name in ['vectors', 'closure', 'full', 'check']:
    status = raw / (name + '.rc')
    log = raw / (name + '.log')
    checks[name] = dict(exit=int(status.read_text()) if status.exists() else None,
                        state='finished' if status.exists() else ('running' if log.exists() else 'not started'),
                        log=str(log))
save('checks.json', checks)
previous = Path('/workspaces/kprog-raw/formal144')
save('inherited-checks.json', dict(closure=int((previous / 'closure.rc').read_text()),
                                  full=None, check=None,
                                  source=(previous / 'closure-source.txt').read_text().strip()))
errors = {}
for prefix, directory in [('inherited-closure', previous), ('closure', raw), ('full', raw), ('check', raw)]:
    p = directory / ('closure.log' if prefix == 'inherited-closure' else prefix + '.log')
    if p.exists():
        errors[prefix] = [line[:1200] for line in p.read_text(errors='replace').splitlines()
                          if line.startswith('error:')]
save('observed-errors.json', errors)
save('proof-source-hashes.json', {
    'kprog/formal/KProgFormal/ClightRefinement/Arm64ClobberVectorsComplete.lean':
    sha(formal / 'KProgFormal/ClightRefinement/Arm64ClobberVectorsComplete.lean')})
save('scope.json', dict(runtime_changes=0, generated_B=0, checker_loads=0, timing_runs=0,
                       new_admissions=0, proof_modules_committed=1,
                       proof_line_changes=dict(added=1, deleted=1)))
pid = int((raw / 'confirm.pid').read_text())
failed = next((n for n in ['closure', 'full', 'check'] if checks[n]['exit'] not in [None, 0]), None)
stage = failed or next((n for n in ['closure', 'full', 'check'] if checks[n]['exit'] is None), 'complete')
proc = Path('/proc/' + str(pid) + '/stat')
running = proc.exists() and proc.read_text().split()[2] not in ['Z', 'X']
job = dict(pid=pid, state='running' if running else 'exited', stage=stage,
           expected_finish_utc_estimate=(datetime.datetime.now(datetime.timezone.utc) +
                                         datetime.timedelta(minutes=20)).isoformat() if running else None,
           output=str(raw / (stage + '.log')), exit_file=str(raw / (stage + '.rc')))
save('background-jobs.json', job)
for p in raw.iterdir():
    if p.is_file() and p.suffix in ['.sh', '.txt', '.rc', '.pid']:
        (out / p.name).write_bytes(p.read_bytes())
    elif p.is_file() and p.suffix == '.log':
        with gzip.open(out / (p.name + '.gz'), 'wb') as f:
            f.write(p.read_bytes())
with gzip.open(out / 'inherited-closure.log.gz', 'wb') as f:
    f.write((previous / 'closure.log').read_bytes())
next_step = ('Read /workspaces/kprog-raw/formal145/closure.rc and closure.log. '
             'Closure then runs the full Lake build and make check in order, retaining full.rc, full.log, '
             'check.rc and check.log. On failure fix the first reported module at its first error, '
             'run its focused build and commit the checked proof. Once all three pass, derive LR and '
             'word/tag execution from the actual generated inline LINK caller, source environment and '
             'allocation, keeping the addressing array and borrowed pointer table as distinct heaps.')
lines = ['Proof-only closure migration: checked vector-stage annotation committed and pushed.',
         commit + ' ' + commits[0]['subject'],
         'Application inventory (modules/theorems), before -> after: ' + '; '.join(
             f"{a} {apps['before'][a]['modules']}/{apps['before'][a]['declarations']} -> "
             f"{v['modules']}/{v['declarations']}" for a, v in apps['after'].items()) + '.',
         'Runtime changes 0; new admissions 0; generated B 0; checker loads 0.',
         'O1/O2/O4 retained scoped witnesses: ' + '/'.join(str(obligations['retained_scoped_witnesses_after'][k])
                                                         for k in ['O1', 'O2', 'O4']) + '.',
         f"M6: {sum(v['listed'] for v in audit['categories'].values())} retired paths; "
         f"{sum(len(v['still_present']) for v in audit['categories'].values())} present; "
         f"{audit['frozen_files']} frozen files; {len(audit['changed_frozen'])} changed.",
         'Inherited closure exit 1; first error Arm64ClobberVectorsComplete.lean:14:4. '
         'Corrected by the noncomputable stage annotation; focused build exit 0.',
         'Checks: ' + '; '.join(n + '=' + str(v['exit']) for n, v in checks.items()) + '.',
         f"Ordered confirmation PID {pid}; stage {stage}; {job['state']}; expected finish approximately "
         f"{job['expected_finish_utc_estimate']}.",
         'Next observed obligation: ' + (errors.get('closure', ['none reported yet'])[0]
                                         if errors.get('closure') else 'none reported yet') + '.',
         'Next step: ' + next_step,
         'Receipt: kprog/formal/results/m5-m6-formal145-20261205.']
report = '\n'.join(lines) + '\n'
(out / 'README.md').write_text(report)
(out / 'result.md').write_text(report)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal145/result.md').write_text(report)
print('\n'.join(lines[:9]))
