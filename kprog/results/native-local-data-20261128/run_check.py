"""Replace the current image once and exercise the frozen six-app check."""
from pathlib import Path
import datetime, json, os, subprocess, sys, traceback

ROOT = Path(__file__).resolve().parents[3]
BASE = Path(__file__).resolve().parent
NAME = sys.argv[1] if len(sys.argv) > 1 else 'local-data'
OUT = BASE / NAME if len(sys.argv) > 1 else BASE
if OUT != BASE:
    OUT.mkdir(exist_ok=False)
RECIPES = ROOT / 'kprog/results/core-header-route-20261128'
state = dict(pid=os.getpid(), started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
             status='running', commands=[])

def save():
    (OUT / 'check-controller.json').write_text(json.dumps(state, indent=2) + '\n')

def run(command, log):
    state['commands'].append(dict(command=list(map(str, command)), log=str(log)))
    save()
    with log.open('wb') as stream:
        result = subprocess.run(list(map(str, command)), cwd=ROOT, stdin=subprocess.DEVNULL,
                                stdout=stream, stderr=subprocess.STDOUT)
    state['commands'][-1]['returncode'] = result.returncode
    save()
    if result.returncode:
        raise RuntimeError((command, result.returncode))

try:
    regression = json.loads((BASE / (sys.argv[2] if len(sys.argv) > 2 else 'after-bound') / 'result.json').read_text())
    assert regression['status'] == 'pass'
    state['source_revision'] = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    save()
    name = 'image-' + NAME
    state['phase'] = 'image'
    run([sys.executable, RECIPES / 'refresh_x86.py', name], OUT / 'image-job.log')
    image = json.loads((RECIPES / (name + '-controller.json')).read_text())
    assert image['status'] == 'complete'
    review = dict(image=image['new_image'], all_commands_passed=all(
        row['returncode'] == 0 for row in image['commands']), all_payload_bytes_equal=all(
        row['all_payload_bytes_equal'] for row in image['payload']),
        controller=str(RECIPES / (name + '-controller.json')))
    receipt = OUT / 'image-review.json'
    receipt.write_text(json.dumps(review, indent=2) + '\n')
    state.update(image=image['new_image'], phase='functional-check')
    run([sys.executable, RECIPES / 'check_x86.py', 'x86-check-' + NAME, '--verbose', receipt],
        OUT / 'check-job.log')
    state.update(status='complete', phase='finished')
except Exception:
    state.update(status='failed', exception=traceback.format_exc())
finally:
    state['ended_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    save()
raise SystemExit(0 if state['status'] == 'complete' else 1)
