"""Run the existing linker test target while retaining the canonical executable."""
from pathlib import Path
import datetime
import fcntl
import json
import os
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent


def main():
    stage = sys.argv[1]
    if stage not in ('before', 'after'):
        raise ValueError(stage)
    os.sched_setaffinity(0, {16, 18})
    binary = ROOT / 'kprog/x86/native_lab/native_link/target/release/native-link'
    before = binary.read_bytes()
    command = ['prlimit', '--as=51539607552', '--', 'make', '-C',
               'kprog/results/arm64-common-flags-20261126', 'native-link-tests']
    report = dict(stage=stage, started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        command=command, pid=os.getpid(), scope='Existing Rust release test product; production linker executable and images retained.')
    (HERE / f'callee-{stage}.json').write_text(json.dumps(report, indent=2)+'\n')
    with open('/workspaces/.agent-state/kprog-lanes/locks/image', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        with (HERE / f'callee-{stage}.stdout').open('w') as stdout, (HERE / f'callee-{stage}.stderr').open('w') as stderr:
            started = time.monotonic()
            env = dict(os.environ, RUST_TEST_THREADS='1')
            result = subprocess.run(command, cwd=ROOT, stdout=stdout, stderr=stderr, env=env)
            report.update(returncode=result.returncode, seconds=time.monotonic()-started,
                          canonical_linker_byte_equal=binary.read_bytes() == before,
                          canonical_linker_bytes=len(before))
    report['finished_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    (HERE / f'callee-{stage}.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report), flush=True)


if __name__ == '__main__':
    main()
