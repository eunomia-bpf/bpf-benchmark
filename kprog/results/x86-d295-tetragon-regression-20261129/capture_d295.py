"""Frozen Tetragon functional subset with a late, read-only native capture."""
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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE/'late-d295'
PORT = '65062'
IMAGE = 'sha256:d295375384910f503169365c437ed045f2bd2dd7503d681090b233ff304b4c30'
ENTRY = ROOT/'kprog/perf/one-image/Makefile'
EVIDENCE = ROOT/'kprog/results/native-ebpf-alignment-20261128/current-six-app-check'


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def guest():
    out = OUT/'capture'
    out.mkdir()
    state = dict(started_utc=now(), commands=[], caches=[])
    try:
        (out/'kallsyms.txt').write_text(Path('/proc/kallsyms').read_text())
        commands = [(['python3', str(EVIDENCE/'dump_all.py'), '', str(out/'progs')], 'progs.log'),
            (['python3', str(ROOT/'kprog/results/x86-otel-perf-20261127/observe_otel_maps.py'),
              str(out/'maps'), 'all-maps'], 'maps.log')]
        for command, log in commands:
            with (out/log).open('xb') as stream:
                result = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT)
            state['commands'].append(dict(command=command, returncode=result.returncode))
            result.check_returncode()
        ids = subprocess.check_output(['docker', 'ps', '-q'], text=True).split()
        for cid in ids:
            pid = int(subprocess.check_output(['docker', 'inspect', '-f', '{{.State.Pid}}', cid], text=True))
            src = Path('/proc')/str(pid)/'root/tmp/native_kernel_link_cache'
            if not src.exists():
                continue
            dest = out/'cache'/cid
            dest.mkdir(parents=True)
            files = []
            for proof in sorted(src.glob('*.proof.o')):
                if not re.fullmatch(r'[0-9a-f]{16}\.proof\.o', proof.name):
                    continue
                key = proof.name.split('.')[0]
                for path in sorted(src.glob(key+'.*')):
                    if path.name == key+'.proof.o' or path.name.endswith(('.blob.bin', '.relocs.bin', '.map-patches.tsv', '.abi.tsv', '.link-plan.json')):
                        shutil.copyfile(path, dest/path.name)
                        files.append(dict(name=path.name, bytes=path.stat().st_size))
            state['caches'].append(dict(container=cid, pid=pid, files=files))
        state['status'] = 'complete'
    except Exception:
        state.update(status='failed', exception=traceback.format_exc())
        raise
    finally:
        state['ended_utc'] = now()
        (out/'guest.json').write_text(json.dumps(state, indent=2)+'\n')


def host(dry):
    os.sched_setaffinity(0, {16, 18})
    command = ['make', '-f', str(ENTRY), 'check', 'ORDER=tetragon/observer',
        'CPUS=16-19', 'LOGS='+str(OUT/'logs'), 'VNG_FLAGS=--console '+PORT+' --verbose']
    if dry:
        # Check's shell loop embeds recursive make; dry-run the underlying
        # corpus recipe without creating spurious check.log case receipts.
        dry_command = command.copy()
        dry_command[3:5] = ['corpus', 'APPS=tetragon/observer']
        with (HERE/'capture-dry-run.stdout').open('xb') as stdout, (HERE/'capture-dry-run.stderr').open('xb') as stderr:
            result = subprocess.run(dry_command[:1]+['-n']+dry_command[1:], cwd=ROOT, stdout=stdout, stderr=stderr)
        result.check_returncode()
        return
    OUT.mkdir()
    state = dict(pid=os.getpid(), started_utc=now(), command=command, image=IMAGE,
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        scope='Frozen make check defaults, Tetragon subset, CPUs16-19/imageSH. Late read-only capture after hot tracepoint installation; diagnostic counters only, no image rebuild or timing run.')
    def save():
        (HERE/'late-d295-controller.json').write_text(json.dumps(state, indent=2)+'\n')
    clients = []
    job = None
    try:
        with open('/workspaces/.agent-state/kprog-lanes/locks/image', 'a') as image_lock, open('/workspaces/.agent-state/kprog-lanes/locks/batch', 'a') as batch:
            fcntl.flock(image_lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
            fcntl.flock(batch, fcntl.LOCK_EX | fcntl.LOCK_NB)
            actual = subprocess.check_output(['docker', 'image', 'inspect', '--format', '{{.Id}}', 'bpf-benchmark/kprog:current'], text=True).strip()
            if actual != IMAGE:
                raise RuntimeError(('image changed', actual))
            previous = {p.name for p in (ROOT/'corpus/results').iterdir()}
            with (OUT/'check.log').open('xb') as stream:
                job = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT)
                state.update(status='running', make_pid=job.pid); save()
                while job.poll() is None:
                    for run in (ROOT/'corpus/results').iterdir():
                        log = run/'details/shim-logs/tetragon__observer.post_rejit.log'
                        if run.name in previous or not log.exists() or clients:
                            continue
                        lines = log.read_text().splitlines()
                        trigger = next((x for x in lines if 'native-loader replaced prog=generic_tracepo' in x), None)
                        if trigger:
                            remote = ['vng', '--console-client', PORT, '--remote-cmd',
                                      shlex.join(['python3', str(Path(__file__).resolve()), '--guest'])]
                            output = (OUT/'capture-console.log').open('xb')
                            client = subprocess.Popen(remote, cwd=ROOT, stdin=subprocess.PIPE, stdout=output, stderr=subprocess.STDOUT)
                            clients.append((client, output))
                            state.update(run=str(run), trigger=trigger, capture_command=remote, capture_pid=client.pid); save()
                    time.sleep(0.25)
                state['make_returncode'] = job.returncode
            for client, stream in clients:
                state['capture_returncode'] = client.wait()
                client.stdin.close(); stream.close()
            state['check_log'] = (OUT/'logs/check.log').read_text()
            if not clients:
                raise RuntimeError('check ended without captured hot tracepoint installation')
            state['guest'] = json.loads((OUT/'capture/guest.json').read_text())
            if state['capture_returncode'] or state['guest']['status'] != 'complete':
                raise RuntimeError('late capture failed; raw check and guest error retained')
            state['status'] = 'complete'
    except Exception:
        state.update(status='failed', exception=traceback.format_exc())
        raise
    finally:
        if job is not None and job.poll() is None:
            state['make_returncode'] = job.wait()
        state['ended_utc'] = now(); save()
        print(json.dumps(state), flush=True)


if __name__ == '__main__':
    if sys.argv[1:] == ['--guest']:
        guest()
    elif sys.argv[1:] in [[], ['--dry-run']]:
        host(bool(sys.argv[1:]))
    else:
        raise SystemExit('usage: capture_d295.py [--guest|--dry-run]')
