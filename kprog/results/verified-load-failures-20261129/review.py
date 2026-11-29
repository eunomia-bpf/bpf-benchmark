"""Read the published ARM request failures and service lifecycle in memory."""
from pathlib import Path
import datetime
import io
import json
import os
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
DATA = ROOT / 'kprog/results/arm64-checked-corpus-20261127'


def outer_files(folder):
    parts = sorted(folder.glob('evidence.tar.zst.part-*'))
    cat = subprocess.Popen(['cat', *map(str, parts)], stdout=subprocess.PIPE)
    decoder = subprocess.Popen(['zstd', '-dc'], stdin=cat.stdout, stdout=subprocess.PIPE)
    cat.stdout.close()
    selected = {}
    with tarfile.open(fileobj=decoder.stdout, mode='r|') as archive:
        for member in archive:
            if member.isfile() and (member.name.endswith('/service.tar.gz') or
                                    member.name.endswith('/corpus.tar.gz') or
                                    member.name.endswith('/guest.log')):
                selected[member.name] = archive.extractfile(member).read()
    while decoder.stdout.read(1 << 20):
        pass
    decoder.stdout.close()
    statuses = [decoder.wait(), cat.wait()]
    if any(statuses):
        raise RuntimeError(('Archive decoder failure', folder, statuses))
    return selected


def case(token, app, symbol):
    folder = DATA / ('guest-' + token)
    controller = json.loads((folder / 'controller.json').read_text())
    outcome = json.loads((folder / (app + '-outcome.json')).read_text())
    target = next(r for r in outcome['requests'] if r['symbol'] == symbol)
    raw = outer_files(folder)
    services = [(k, v) for k, v in raw.items() if k.endswith('/service.tar.gz')]
    if len(services) != 1:
        raise ValueError(('Service archive count', services))
    member, service_bytes = services[0]
    result = dict(folder=str(folder.relative_to(ROOT)),
                  guest_started_utc=controller['guest_started_utc'],
                  ended_utc=controller['ended_utc'],
                  guest_start_revision=controller['guest_start_revision'],
                  app_status=outcome['app_status'], app_error=outcome['app_error'],
                  measured_phases={k: None if v is None else dict(
                      installed_programs=v['installed_programs'],
                      programs_with_calls=v['programs_with_calls'])
                      for k, v in outcome['phases'].items()},
                  target={k: target.get(k) for k in (
                      'request_id', 'symbol', 'source_prog_id', 'prog_id', 'status',
                      'execution_path', 'b_generated', 'b_stock_passed',
                      'load-direct.stderr', 'post_prog_id', 'post_counters', 'post_uses_original')},
                  verifier_tail=target['verifier_log'].splitlines()[-12:],
                  outer_service_member=member,
                  guest_logs={k: v.decode() for k, v in raw.items() if k.endswith('/guest.log')})
    with tarfile.open(fileobj=io.BytesIO(service_bytes), mode='r:gz') as service:
        log = service.extractfile('service/service.log').read().decode()
        receipts = [json.loads(line) for line in log.splitlines() if '"request_id"' in line]
        result['receipts'] = [{k: r.get(k) for k in (
            'request_id', 'source_prog_id', 'prog_id', 'status', 'started', 'finished',
            'phase', 'execution_path', 'error')} for r in receipts]
        result['service_text_tail'] = '\n'.join(
            line for line in log.splitlines() if '"request_id"' not in line)[-4000:]
        result['service_control_records'] = {}
        for m in service.getmembers():
            if m.isfile() and m.size < 100000 and Path(m.name).name in (
                    'summary.json', 'run.json', 'run-summary.json', 'session.json'):
                result['service_control_records'][m.name] = service.extractfile(m).read().decode()
        failure = next(m for m in service.getmembers() if m.name.endswith(
            '/' + str(target['request_id']) + '.failure.tar.gz'))
        result['failure_member'] = failure.name
        with tarfile.open(fileobj=io.BytesIO(service.extractfile(failure).read()), mode='r:gz') as request:
            result['request_inventory'] = [dict(member=m.name, bytes=m.size, mtime=m.mtime)
                                           for m in request.getmembers() if m.isfile()]
            result['request_records'] = {}
            wanted = {'error.json', 'artifacts.json', 'kernel.metadata.json', 'kernel.facts.json',
                      'generation.metadata.json', 'simulator-failure.json',
                      'load-direct.stderr', 'load-direct.stdout', 'kernel.entry',
                      'commands.jsonl', 'native-commands.jsonl'}
            for m in request.getmembers():
                if m.isfile() and (Path(m.name).name in wanted or
                                   m.name.endswith(('.map-patches.tsv', '.link-plan.json'))):
                    result['request_records'][m.name] = request.extractfile(m).read().decode()
            result['linker_relocations'] = []
            import struct
            for m in request.getmembers():
                if m.isfile() and m.name.endswith('.relocs.bin'):
                    data = request.extractfile(m).read()
                    if len(data) % 16:
                        raise ValueError(('Relocation wire size', m.name, len(data)))
                    result['linker_relocations'].append(dict(member=m.name, bytes=len(data),
                        records=[dict(offset=o, kind=k, target=t)
                                 for o, k, t in struct.iter_unpack('<IIQ', data)]))
    result['corpus_records'], result['shim_events'] = {}, {}
    import re
    for name, data in raw.items():
        if not name.endswith('/corpus.tar.gz'):
            continue
        with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as corpus:
            for m in corpus.getmembers():
                if not m.isfile():
                    continue
                if Path(m.name).name in ('metadata.json', 'result.json', 'progress.json'):
                    result['corpus_records'][m.name] = json.load(corpus.extractfile(m))
                if '/shim-logs/' in m.name and m.name.endswith('.log'):
                    events = []
                    for line_number, line in enumerate(corpus.extractfile(m).read().decode().splitlines(), 1):
                        if any(x in line for x in ('shim_init', 'cmd=measure_', 'BPF_PROG_LOAD ',
                                'PROG_LOAD ->', 'native-loader ', 'BPF_RAW_TRACEPOINT_OPEN ')):
                            stamp = re.match(r'^\[([\d.]+) pid=(\d+) tid=(\d+)\] (.*)$', line)
                            if not stamp:
                                raise ValueError(('Unrecognized shim event', m.name, line_number, line))
                            events.append(dict(line=line_number, seconds=float(stamp[1]),
                                               pid=int(stamp[2]), tid=int(stamp[3]), message=stamp[4]))
                    result['shim_events'][m.name] = events
    return result


def main():
    os.sched_setaffinity(0, {16, 18})
    cases = [case('20261127T120527Z', 'cilium', 'tail_ipv4_ct_ingress'),
             case('20261127T140827Z', 'tracee', 'trace_ptrace')]
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'],
                                                    cwd=ROOT, text=True).strip(),
                  scope='Existing ARM checked archives; all source bytes remain in published archives; memory-only decoding.',
                  cases=cases)
    (HERE / 'review.json').write_text(json.dumps(report, indent=2)+'\n')
    for c in cases:
        print(c['target']['symbol'], 'target', c['target'],
              'last receipts', c['receipts'][-2:],
              'service controls', c['service_control_records'],
              'request members', len(c['request_inventory']))


if __name__ == '__main__':
    main()
