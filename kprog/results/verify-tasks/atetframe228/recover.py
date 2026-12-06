"""Collect the existing reserved attempt; never claim or load a program."""
from pathlib import Path
import datetime
import gzip
import json
import subprocess
import tarfile
import time
import traceback

R = Path('/workspaces/kprog-raw/atetframe228')
P = Path('/workspaces/kprog-raw/atetframe226')
RELAY = Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay')


def state(name, **details):
    data = dict(state=name, time=datetime.datetime.now(datetime.timezone.utc).isoformat(), **details)
    (R / 'state.json').write_text(json.dumps(data, indent=2) + '\n')


def await_file(path, deadline, relay_name):
    while not path.exists():
        rc = RELAY / 'res' / (relay_name + '.rc')
        if rc.exists() and rc.read_text().strip() != '0':
            raise RuntimeError('relay failed: ' + str(rc))
        if time.time() >= deadline:
            raise TimeoutError('collection deadline: ' + str(path))
        time.sleep(5)


try:
    state('ordinary-recovery-queued', relay_request='atetframe228-1.sh')
    await_file(P / 'atetframe226-001-result.tar.gz', time.time() + 1200, 'atetframe228-1')
    if not (P / 'load-results.json').exists():
        with (R / 'collect.log').open('x') as log:
            subprocess.run(['python3', str(P / 'collect.py')], stdin=subprocess.DEVNULL,
                           stdout=log, stderr=subprocess.STDOUT, check=True)
    records = json.loads((P / 'load-results.json').read_text())
    assert len(records) == 1
    record = records[0]
    (R / 'load-results.json').write_text(json.dumps(records, indent=2) + '\n')
    (R / 'vlog.txt').write_text((P / 'vlog.txt').read_text())
    with gzip.open(record['log'], 'rt', errors='replace') as stream:
        log_text = stream.read()
    processing_limit = record['status'] == 'refused' and (
        'processed 16777217 insns' in log_text or 'too many states' in log_text)
    if processing_limit:
        request = RELAY / 'req/atetframe228-2.sh'
        assert not request.exists() and not (RELAY / 'done' / request.name).exists()
        request.write_text(
            '# host: spark1\nset -eu\nD=/home/yunwei37/kprog-verify/atetframe226\n'
            'test ! -e "$D/diagnostic-worker.pid"\n'
            'curl -fsS http://10.42.1.20:47226/diagnose.py -o "$D/diagnose.py" < /dev/null\n'
            'setsid nohup python3 "$D/diagnose.py" > "$D/diagnostic-worker.log" 2>&1 < /dev/null &\n'
            'echo $! > "$D/diagnostic-worker.pid"\ncat "$D/diagnostic-worker.pid" < /dev/null\n')
        state('diagnostic-queued', verdict=record['status'], relay_request=request.name)
        archive = P / 'atetframe226-diagnostic-result.tar.gz'
        await_file(archive, time.time() + 1200, 'atetframe228-2')
        out = R / 'diagnostic'
        out.mkdir(exist_ok=True)
        with tarfile.open(archive) as bundle:
            for member in bundle:
                assert member.isfile() and not member.name.startswith('/')
                assert '..' not in Path(member.name).parts
                target = out / member.name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(bundle.extractfile(member).read())
        identity = json.loads((out / 'identity.json').read_text())
        assert identity['B_sha256'] == json.loads((P / 'diagnostic-scope.json').read_text())['B_sha256']
        state('diagnostic-collected', verdict=record['status'], coverage_ok=identity['coverage_ok'],
              next_step='Read counters and map the leading instruction group before editing lowering.')
    else:
        state('ordinary-collected', verdict=record['status'],
              next_step='Land candidate on acceptance; otherwise record the first refusal instruction.')
    (R / 'done').write_text(record['status'] + '\n')
except BaseException as error:
    state('error', detail=str(error))
    (R / 'error.txt').write_text(traceback.format_exc())
    raise
