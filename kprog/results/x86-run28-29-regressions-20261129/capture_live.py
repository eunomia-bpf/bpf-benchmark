"""Capture the installed Tetragon tracepoint during the existing frozen check."""
from pathlib import Path
import datetime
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
CHECK = ROOT/'kprog/results/core-header-route-20261128/x86-check-x86-regression-diagnostics-20261129-controller.json'
OUT = HERE/'live-tracepoint-518'
DUMP = ROOT/'kprog/results/native-ebpf-alignment-20261128/current-six-app-check/dump_all.py'


def stamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def guest():
    OUT.mkdir(exist_ok=False)
    state = dict(started_utc=stamp(), commands=[], cache=[])
    try:
        (OUT/'kallsyms.txt').write_text(Path('/proc/kallsyms').read_text())
        command = ['python3', str(DUMP), 'generic_tracepo', str(OUT/'progs')]
        with (OUT/'dump.log').open('wb') as stream:
            result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT)
        state['commands'].append(dict(command=command, returncode=result.returncode))
        result.check_returncode()
        ids = subprocess.check_output(['docker', 'ps', '-q'], text=True).split()
        for cid in ids:
            pid = int(subprocess.check_output(['docker','inspect','-f','{{.State.Pid}}',cid],text=True))
            cache = Path('/proc')/str(pid)/'root/tmp/native_kernel_link_cache'
            if not cache.exists():
                continue
            for proof in sorted(cache.glob('*.proof.o')):
                if not re.fullmatch(r'[0-9a-f]{16}\.proof\.o',proof.name):
                    continue
                result = subprocess.run(['nm','--defined-only',str(proof)],text=True,capture_output=True)
                if result.returncode:
                    raise RuntimeError((str(proof),result.returncode,result.stderr))
                if not any(line.split()[-1:] == ['generic_tracepoint_event'] for line in result.stdout.splitlines()):
                    continue
                key = proof.name.split('.')[0]
                dest = OUT/'cache'/cid/key
                dest.mkdir(parents=True)
                (dest/'symbols.txt').write_text(result.stdout)
                row = dict(container=cid,pid=pid,key=key,files=[])
                state['cache'].append(row)
                for src in sorted(cache.glob(key+'.*')):
                    if src.is_file():
                        shutil.copyfile(src,dest/src.name)
                        row['files'].append(dict(name=src.name,bytes=src.stat().st_size))
        state['status']='complete'
    except Exception:
        state.update(status='failed',exception=traceback.format_exc())
        raise
    finally:
        state['ended_utc']=stamp()
        (OUT/'guest.json').write_text(json.dumps(state,indent=2)+'\n')


def host():
    os.sched_setaffinity(0,{16,18})
    state = dict(pid=os.getpid(),started_utc=stamp(),status='observing',source_revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),image=subprocess.check_output(['docker','image','inspect','--format','{{.Id}}','bpf-benchmark/kprog:current'],text=True).strip(),scope='Read-only evidence from the already running six-app check; current image518, separate execution from old6b88/later4ac rotates. One capture after the first tracepoint replacement, with raw plans/relocations/installed code. Existing benchmark and observer remain in operation.')
    receipt=HERE/'live-tracepoint-controller.json'
    def save():
        receipt.write_text(json.dumps(state,indent=2)+'\n')
    save()
    try:
        while True:
            check=json.loads(CHECK.read_text())
            row=next((r for r in check['observers'] if r['app']=='tetragon/observer'),None)
            if row:
                run=Path(row['run'])
                log=run/'details/shim-logs/tetragon__observer.post_rejit.log'
                if log.exists():
                    matches=[line for line in log.read_text().splitlines() if 'native-loader replaced prog=generic_tracepo' in line]
                    if matches:
                        state.update(run=str(run),trigger=matches[0],capture_started_utc=stamp());save()
                        command=['vng','--console-client','65061','--remote-cmd',shlex.join(['python3',str(Path(__file__).resolve()),'--guest'])]
                        state['command']=command;save()
                        with (HERE/'live-tracepoint-console.log').open('wb') as stream:
                            client=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=stream,stderr=subprocess.STDOUT)
                            try:
                                returncode=client.wait()
                            finally:
                                client.stdin.close()
                        state['returncode']=returncode
                        if returncode:
                            raise subprocess.CalledProcessError(returncode,command)
                        state['guest']=json.loads((OUT/'guest.json').read_text())
                        if state['guest']['status']!='complete':
                            raise RuntimeError(state['guest'])
                        state['status']='complete'
                        break
            if check['status']!='running':
                raise RuntimeError('Existing check ended before the tracepoint replacement was captured')
            time.sleep(0.25)
    except Exception:
        state.update(status='failed',exception=traceback.format_exc())
        raise
    finally:
        state['ended_utc']=stamp();save()


if __name__=='__main__':
    if sys.argv[1:]==['--guest']:
        guest()
    elif not sys.argv[1:]:
        host()
    else:
        raise SystemExit('usage: capture_live.py [--guest]')
