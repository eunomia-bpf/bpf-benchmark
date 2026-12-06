from pathlib import Path
import json
import subprocess

raw = Path('/workspaces/kprog-raw/formal156')
repo = Path('/workspaces/repository')
out = repo / 'kprog/formal/results/m5-m6-formal156-20261206'
subprocess.run(['python3', str(raw / 'receipt.py')], check=True)
commits = json.loads((out / 'commits.json').read_text())
counts = json.loads((out / 'application-counts.json').read_text())
checks = json.loads((out / 'checks.json').read_text())
stages = ['closure156j', 'full156', 'check156']
statuses = {s: checks.get(s, {}).get('exit_status') for s in stages}
first_error = next((checks.get(s, {}).get('first_error') for s in stages
    if checks.get(s, {}).get('first_error')), None)
pid = int((raw / 'confirm156j.pid').read_text())
running = subprocess.run(['kill', '-0', str(pid)], stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL).returncode == 0
add = remove = 0
for c in commits:
    for line in c['numstat'].splitlines():
        a, d, _ = line.split('\t')
        add += int(a)
        remove += int(d)
next_step = ('Migrate Arm64CiliumCallerMOVSTPWriterSuffix19.source_values at line 37: '
    'supply the current three guard frame exclusions and four prefix exclusions; '
    'update its scalar frame calls to three exclusions, derive the normalized stw_tag__4 '
    'observation for the tag-store/tail composition, and update composed step counts. '
    'Focused-build and commit that proof, then restart closure, full lake build and make check in order.') if first_error else (
    'Read the active ordered stage status and log. Fix its first failing obligation if it exits nonzero; '
    'otherwise let the existing driver advance from closure to full lake build and make check. '
    'Record their completed statuses without repeating a passing stage.')
ordered = dict(statuses=statuses, first_failing_obligation=first_error,
    driver_pid=pid, running=running, expected_finish='Within several minutes for closure; full build and make check follow only after success.' if running else None,
    next_step=next_step, logs=str(raw))
(out / 'ordered-confirmation.json').write_text(json.dumps(ordered, indent=2) + '\n')
lines = ['Proof-only migration follows the current caller export.']
lines += [c['commit'] + ' ' + c['subject'] for c in commits]
lines += [f'Proof changes: {add} additions / {remove} deletions; production changes: 0. {len(commits)} proof commits pushed.']
lines += ['Application inventory (modules/theorems), before -> after: ' + '; '.join(
    f"{app} {counts['before'][app]['modules']}/{counts['before'][app]['declarations']} -> "
    f"{counts['after'][app]['modules']}/{counts['after'][app]['declarations']}" for app in counts['after']) + '.']
lines += ['Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.',
    'Generated B 0; checker loads 0; timing runs 0; new admissions 0.',
    'Ten focused builds pass: scalar materialization 953 jobs; writer tag reader 954; prefix 955; guard 956; SP reader 957; mask 960; scalar writer 961; tag index 962; tag store 963; tail 964.',
    'Scalar materialization takes 15 steps (66 from readers); the writer prefix/guard/SP composition takes 44. Normalized scalar writer takes 17 steps (51 from mask); tag index takes 7 (24 from scalar).',
    'Ordered stage statuses (0 pass, 1 fail, null no completed status): ' + json.dumps(statuses) + '.',
    'First failing obligation: ' + (first_error or 'none recorded for the latest ordered stage.'),
    ('Background ordered driver PID ' + str(pid) + '; expected closure completion within several minutes. Outputs: ' + str(raw / '{closure156j,full156,check156}.{log,rc}') + '.') if running else ('No background jobs remain; ordered driver PID ' + str(pid) + ' exited.'),
    'Next step: ' + next_step,
    'Receipt: kprog/formal/results/m5-m6-formal156-20261206. No task worktree created for this proof-only task.']
result = '\n'.join(lines) + '\n'
(out / 'result.md').write_text(result)
destination = Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal156/result.md')
destination.write_text(result)
print('statuses', statuses)
print('first error', first_error)
print('running', running, 'driver', pid)
