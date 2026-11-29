"""Read the installed root/arg code in the existing six-app guest after both loads."""
from pathlib import Path
import datetime
import fcntl
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = HERE / 'map-ops-installed'
CHECK = ROOT / 'kprog/results/core-header-route-20261128/x86-check-map-ops-20261129-controller.json'
TARGETS = {('d9601a7cf35a5c65', '5', 'generic_tracepo'): 'root',
           ('4251bef566d8ab30', '5', 'generic_tracepo'): 'arg'}


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def installed(log):
    pending, found = {}, {}
    for line in log.read_text().split('\n')[:-1]:
        stamp = re.match(r'^\[([\d.]+) pid=(\d+) tid=(\d+)\] (.*)$', line)
        if not stamp:
            continue
        seconds, pid, tid, message = stamp.groups()
        thread = (pid, tid)
        fields = dict(re.findall(r'(\w+)=(\S*)', message))
        event = dict(seconds=float(seconds), pid=int(pid), tid=int(tid), fields=fields, text=line)
        if message.startswith('native-loader jit-info original '):
            pending[thread] = dict(original=event)
        elif message.startswith('native-loader jit-info native ') and thread in pending:
            pending[thread]['native'] = event
        elif message.startswith('native-loader replaced prog=') and thread in pending:
            row = pending.pop(thread)
            original = row['original']['fields']
            identity = (original['tag'], original['type'], original['name'])
            if 'native' not in row or identity not in TARGETS:
                continue
            if fields['native_fd'] != row['native']['fields']['fd'] or fields['original_fd'] != row['original']['fields']['fd']:
                raise ValueError(('load identity mismatch', row, event))
            row['installed'] = event
            found[TARGETS[identity]] = row
    return found


def guest():
    output = OUT / 'capture'
    output.mkdir()
    state = dict(started_utc=now(), commands=[], caches=[],
                 scope='Read-only code first, then completed-cache metadata; no guest/app mutation.')
    try:
        command = ['python3', str(ROOT / 'kprog/results/native-ebpf-alignment-20261128/current-six-app-check/dump_all.py'),
                   'generic_tracepo', str(output / 'progs')]
        with (output / 'progs.log').open('xb') as stream:
            proc = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        state['commands'].append(dict(command=command, returncode=proc.returncode))
        proc.check_returncode()
        (output / 'kallsyms.txt').write_text(Path('/proc/kallsyms').read_text())
        for cid in subprocess.check_output(['docker', 'ps', '-q'], text=True).split():
            pid = int(subprocess.check_output(['docker', 'inspect', '-f', '{{.State.Pid}}', cid], text=True))
            source = Path('/proc') / str(pid) / 'root/tmp/native_kernel_link_cache'
            row = dict(container=cid, pid=pid, source_exists=source.exists(), files=[])
            state['caches'].append(row)
            if not source.exists():
                continue
            destination = output / 'cache' / cid
            destination.mkdir(parents=True)
            for blob in sorted(source.glob('*.blob.bin')):
                if not re.fullmatch(r'[0-9a-f]{16}\.blob.bin', blob.name):
                    continue
                key = blob.name.split('.')[0]
                for path in sorted(source.glob(key + '.*')):
                    if path.name.endswith(('.blob.bin', '.relocs.bin', '.map-patches.tsv', '.abi.tsv', '.link-plan.json')):
                        before = path.stat()
                        shutil.copyfile(path, destination / path.name)
                        after = path.stat()
                        row['files'].append(dict(name=path.name, bytes=after.st_size,
                            source_stable=(before.st_size, before.st_mtime_ns) == (after.st_size, after.st_mtime_ns)))
        state['status'] = 'complete'
    except Exception:
        state.update(status='failed', exception=traceback.format_exc())
        raise
    finally:
        state['ended_utc'] = now()
        (output / 'guest.json').write_text(json.dumps(state, indent=2) + '\n')


def host():
    os.sched_setaffinity(0, {16, 18})
    OUT.mkdir()
    state = dict(pid=os.getpid(), started_utc=now(), status='observing',
        scope='Same frozen six-app guest/check2785855; diagnostic trigger by original tags and actual replacements, not fixed installed length or warmup/worker guesses. No app failure gate or second guest.')
    def save():
        (OUT / 'controller.json').write_text(json.dumps(state, indent=2) + '\n')
    try:
        save()
        with open('/workspaces/.agent-state/kprog-lanes/locks/image', 'a') as lock:
            fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
            while True:
                check = json.loads(CHECK.read_text())
                observer = next((row for row in check['observers'] if row['app'] == 'tetragon/observer'), None)
                if observer:
                    log = Path(observer['run']) / 'details/shim-logs/tetragon__observer.post_rejit.log'
                    state['run'] = observer['run']
                    if log.exists():
                        state['loads'] = installed(log)
                        save()
                        if set(state['loads']) == {'root', 'arg'}:
                            break
                if check['status'] != 'running':
                    raise RuntimeError('existing check ended before both requested installations were recorded')
                time.sleep(0.5)
            command = ['vng', '--console-client', '65061', '--remote-cmd',
                       shlex.join(['python3', str(Path(__file__).resolve()), '--guest'])]
            state.update(status='capturing', command=command)
            save()
            with (OUT / 'console.log').open('xb') as stream:
                client = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.PIPE, stdout=stream, stderr=subprocess.STDOUT)
                state['client_pid'] = client.pid
                save()
                state['returncode'] = client.wait()
                client.stdin.close()
            state['guest'] = json.loads((OUT / 'capture/guest.json').read_text())
            if state['returncode'] or state['guest']['status'] != 'complete':
                raise RuntimeError('read-only installed-code capture failed; existing check is unaffected')
            state['status'] = 'complete'
    except Exception:
        state.update(status='failed', exception=traceback.format_exc())
        raise
    finally:
        state['ended_utc'] = now()
        save()


if __name__ == '__main__':
    if sys.argv[1:] == ['--guest']:
        guest()
    elif not sys.argv[1:]:
        host()
    else:
        raise ValueError(sys.argv[1:])
