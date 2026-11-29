"""Separate pktgen transmitter errors from Katran invocation counters."""
from pathlib import Path
import datetime
import json
import os
import re
import subprocess

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
DATA = ROOT / 'kprog/results/native-local-data-20261128'


def phase(data, bpf_key):
    workers = []
    for workload in data['workloads']:
        for component in workload['components']:
            text = component['stdout']
            current = re.search(r'pkts-sofar:\s*(\d+)\s+errors:\s*(\d+)', text)
            result = re.search(r'Result: OK: .*? usec, (\d+) \(', text)
            errors = re.findall(r'errors:\s*(\d+)', text)
            if not current or not result or not errors:
                raise ValueError(('Incomplete pktgen counters', component))
            packets, transmit_errors = map(int, current.groups())
            if packets != int(result[1]) or any(int(e) != transmit_errors for e in errors):
                raise ValueError(('Current/Result counters disagree', text))
            workers.append(dict(config=component['config'], returncode=component['returncode'],
                                duration_s=component['duration_s'], packets=packets,
                                transmit_errors=transmit_errors, stdout=text,
                                stderr=component['stderr']))
    programs = data[bpf_key]
    if len(programs) != 1:
        raise ValueError(('Expected captured Katran entry program', programs))
    successful = sum(w['packets'] for w in workers)
    errors = sum(w['transmit_errors'] for w in workers)
    invocations = sum(p['run_cnt_delta'] for p in programs.values())
    return dict(workers=workers, successful_packets=successful, transmit_errors=errors,
                successful_plus_error_attempts=successful+errors,
                xdp_invocations=invocations,
                xdp_minus_successful_packets=invocations-successful,
                programs=programs)


def main():
    os.sched_setaffinity(0, {16, 18})
    cases = []
    for name in ('usage-completed-work-20261128T2229Z.json', 'retry-final-20261128T2245Z.json'):
        path = DATA / name
        source = json.loads(path.read_text())
        app = next(a for a in source['applications'] if a['app'] == 'katran')
        cases.append(dict(source=str(path.relative_to(ROOT)), image=source['image'],
                          run=app['run'], app_status=app['app_status'],
                          native_replacements=app['native_replacements'],
                          native_load_failures=app['native_load_failures'],
                          phases={k: phase(v, 'programs') for k, v in app['phases'].items()}))
    path = DATA / 'arm-katran-result.json'
    source = json.loads(path.read_text())
    cases.append(dict(source=str(path.relative_to(ROOT)), image=source['image'],
                      run=source['case']['run'], app_status=source['case']['app_status'],
                      native_replacements=source['case']['native']['installed'],
                      native_load_failures=source['case']['native']['failed'],
                      phases={k: phase(v, 'bpf') for k, v in source['phases'].items()}))
    for case in cases:
        case['same_worker_configurations'] = (
            [w['config'] for w in case['phases']['baseline']['workers']] ==
            [w['config'] for w in case['phases']['post_rejit']['workers']])
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'],
                                                    cwd=ROOT, text=True).strip(),
                  scope='Retained functional checks, both phases and all four workers; no new guest or benchmark change.',
                  cases=cases,
                  counter_meaning='pktgen errors in start_xmit mode count NET_XMIT_DROP/NET_XMIT_CN and unexpected transmit returns; they do not count Katran BPF load/execution errors.',
                  source_chain=[
                      'runner/libs/app_runners/katran.py:743: four pktgen threads, burst1/count0/delay0/!SHARED/clone_skb0/start_xmit; unchanged frozen offered load.',
                      'vendor/linux-framework/net/core/pktgen.c:3648: direct netdev_start_xmit; OK increments sofar, DROP/CN increments errors. BUSY only retries and does not increment errors.',
                      'vendor/linux-framework/drivers/net/veth.c:312: peer XDP ring producer can return BUSY before peer program execution.',
                      'vendor/linux-framework/drivers/net/veth.c:387: BUSY with a no-queue transmit qdisc frees skb and returns NET_XMIT_DROP; ordinary forward/backlog drop also returns DROP.',
                      'vendor/linux-framework/drivers/net/veth.c:901: queued skbs are processed later by receiver NAPI; veth_xdp_rcv_skb invokes bpf_prog_run_xdp at line820. Receiver XDP action/exception is not returned as the original producer xmit status.'],
                  limits=[
                      'Retained runs have no per-return-code or per-drop-site trace. Ring-full/noqueue versus other pre-XDP forward/backlog drops cannot be individually counted here.',
                      'Native processing speed can affect receiver queue pressure. These records do not establish identical drop rates or prove all native behavior correct.',
                      'Reported 27.9M/27.6M pair is not substituted for the distinct observed totals in these three named checks.',
                      'Invocation differences of zero/one are retained as observed; no zero-error or equal-count admission gate is added.'])
    (HERE / 'review.json').write_text(json.dumps(report, indent=2)+'\n')
    for case in cases:
        print(case['run'], case['same_worker_configurations'],
              {k: {n: p[n] for n in ('successful_packets', 'transmit_errors',
                                      'xdp_invocations', 'xdp_minus_successful_packets')}
               for k, p in case['phases'].items()})


if __name__ == '__main__':
    main()
