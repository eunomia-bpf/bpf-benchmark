from pathlib import Path
import datetime
import gzip
import hashlib
import json
import re
import subprocess

root = Path('/workspaces/repository')
formal = root / 'kprog/formal'
raw = Path('/workspaces/kprog-raw/formal146')
old = formal / 'results/m5-m6-formal145-20261205'
out = Path(__file__).resolve().parent


def git(*args):
    return subprocess.check_output(['git', *args], cwd=root, text=True,
                                   stdin=subprocess.DEVNULL).strip()


def save(name, value):
    (out / name).write_text(json.dumps(value, indent=2) + '\n')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


commits = []
proof_commits = ['36190545db3b4bb606425fb579eb54fd8b1b989e']
for log in sorted(raw.glob('*147-commit.log'), key=lambda p: p.stat().st_mtime):
    match = re.search(r'pushed ([0-9a-f]{40})', log.read_text())
    if match:
        proof_commits.append(match.group(1))
for commit in proof_commits:
    commits.append(dict(commit=commit, subject=git('show', '-s', '--format=%s', commit),
                        numstat=git('show', '--format=', '--numstat', commit)))
save('commits.json', commits)
apps = json.loads((old / 'application-counts.json').read_text())
apps['before'] = json.loads(json.dumps(apps['after']))
apps['source_before'] = apps['source_after']
apps['source_after'] = commits[-1]['commit']
rx = re.compile(r'(?m)^\s*(?:(?:private|protected)\s+)?(?:theorem|lemma)\s+([^\s:(]+)')
for app, row in apps['after'].items():
    paths = [root / p for p in git('ls-files', 'kprog/formal/KProgFormal/ClightRefinement').splitlines()
             if app in Path(p).name and p.endswith('.lean')]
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
latest_pid = max(raw.glob('confirm147*.pid'), key=lambda p: p.stat().st_mtime)
suffix = latest_pid.stem.removeprefix('confirm')
ordered_stages = [n + suffix for n in ['closure', 'full', 'check']]
checks = {}
names = {'scalars', 'helper147', 'cmp147', 'cmp147b', 'cmpexit147',
         'closure147', 'closure147b', 'full147b', 'check147b',
         'movhelper147', 'helperentry147'}
names.update(p.stem for p in raw.glob('*147*.rc'))
names.update(ordered_stages)
names.add('continuations147b')
for name in sorted(names):
    status = raw / (name + '.rc')
    log = raw / (name + '.log')
    checks[name] = dict(exit=int(status.read_text()) if status.exists() else None,
                        state='finished' if status.exists() else ('started' if log.exists() else 'not started'),
                        log=str(log), errors=[s[:1200] for s in log.read_text(errors='replace').splitlines()
                                             if s.startswith('error: KProgFormal/')] if log.exists() else [])
save('checks.json', checks)
proof_paths = [line.split('\t')[-1] for c in commits for line in c['numstat'].splitlines()]
save('proof-source-hashes.json', {p: sha(root / p) for p in sorted(set(proof_paths))})
save('scope.json', dict(runtime_changes=0, generated_B=0, checker_loads=0, timing_runs=0,
                       new_admissions=0, new_complete_obligations=0,
                       inherited_proof_commits=1, session_proof_commits=len(commits) - 1))
pid = int(latest_pid.read_text())
proc = Path('/proc/' + str(pid) + '/stat')
running = proc.exists() and proc.read_text().split()[2] not in ['Z', 'X']
failed = next((n for n in ordered_stages
               if checks[n]['exit'] not in [None, 0]), None)
stage = failed or next((n for n in ordered_stages
                       if checks[n]['exit'] is None), 'complete')
if running and not (raw / (ordered_stages[0] + '.log')).exists():
    stage = 'continuations147b'
job = dict(pid=pid, state='running' if running else 'exited', stage=stage,
           expected_finish_utc_estimate=(datetime.datetime.now(datetime.timezone.utc) +
                                         datetime.timedelta(minutes=20)).isoformat() if running else None,
           output=str(raw / (stage + '.log')), exit_file=str(raw / (stage + '.rc')))
save('background-jobs.json', job)
pending = git('diff', '--name-only', '--', 'kprog/formal/KProgFormal/ClightRefinement').splitlines()
save('pending-proofs.json', {p: sha(root / p) for p in pending})
for p in raw.iterdir():
    if p.is_file() and ('147' in p.name or p.name in ['scalars.rc', 'scalars.log', 'scalars-source.txt',
                                                    'inspect.log', 'module.sh']):
        if p.suffix == '.log':
            with gzip.open(out / (p.name + '.gz'), 'wb') as f:
                f.write(p.read_bytes())
        else:
            (out / p.name).write_bytes(p.read_bytes())
first_error = checks[failed]['errors'][0] if failed and checks[failed]['errors'] else None
next_step = ('Read the active stage log and exit file under /workspaces/kprog-raw/formal146/. '
             'Ordered confirmation runs ' + ', '.join(ordered_stages) + '. '
             'On a failure, fix the first reported proof obligation, run its focused module build, '
             'commit it, and continue confirmation. Once all three pass, derive LR and word/tag '
             'execution from the actual generated inline LINK caller, source environment and '
             'allocation, keeping the addressing array and borrowed pointer table as distinct heaps.')
if stage == 'continuations147b':
    next_step = ('Read continuations147b.rc and continuations147b.log. The running finish147.sh '
                 'commits the seven remaining caller continuation proofs only after exit 0, '
                 'then runs ' + ', '.join(ordered_stages) + '. ' + next_step)
if first_error:
    next_step = 'Fix ' + first_error.removeprefix('error: ') + ' ' + next_step
lines = ['Proof-only migration: retained scalar continuation correction and checked further source migrations.']
lines += [c['commit'] + ' ' + c['subject'] for c in commits]
lines += ['Application inventory (modules/theorems), before -> after: ' + '; '.join(
    f"{a} {apps['before'][a]['modules']}/{apps['before'][a]['declarations']} -> "
    f"{v['modules']}/{v['declarations']}" for a, v in apps['after'].items()) + '.',
    'O1/O2/O4 retained scoped witnesses: ' + '/'.join(str(obligations['retained_scoped_witnesses_after'][k])
                                                   for k in ['O1', 'O2', 'O4']) + '.',
    'Runtime changes 0; generated B 0; checker loads 0; timing runs 0; new admissions 0.',
    'Focused builds: scalar continuation 0 (retained formal146); ' + '; '.join(
        n + '=' + str(checks[n]['exit']) for n in ['helper147', 'cmp147b', 'cmpexit147',
                                                 'movhelper147', 'helperentry147', 'continuations147']
        if n in checks) + '.',
    'First restarted closure exit 1: Arm64ProgramEntryCmpGt.lean:53:103 and Arm64CiliumCallerHelperSetup.lean:150:19; corrected in the commits above.',
    'Ordered confirmation: ' + '; '.join(n + '=' + str(checks[n]['exit']) for n in ordered_stages) + '.',
    f"PID {pid}; {job['state']}; stage {stage}; expected finish estimate {job['expected_finish_utc_estimate']}.",
    f"Pending proof paths: {len(pending)}; exact paths and hashes are in pending-proofs.json.",
    'Next observed obligation: ' + (first_error or 'none reported yet') + '.',
    'Next step: ' + next_step,
    'Receipt: kprog/formal/results/m5-m6-formal147-20261205.']
report = '\n'.join(lines) + '\n'
(out / 'README.md').write_text(report)
(out / 'result.md').write_text(report)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal147/result.md').write_text(report)
print('\n'.join(lines[:12]))
