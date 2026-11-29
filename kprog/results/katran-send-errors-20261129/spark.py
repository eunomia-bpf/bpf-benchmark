"""Extend transmitter attribution to retained Spark hardware runs."""
from pathlib import Path
import datetime
import importlib.util
import json
import os
import subprocess

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('katran_retained_counters', HERE / 'review.py')
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


def main():
    os.sched_setaffinity(0, {16, 18})
    cases = []
    for run in (8, 9):
        raw = Path(f'/workspaces/kprog-raw/arm64-spark-run{run}/spark-d5fe/root/workspaces/repository/corpus/results')
        paths = sorted(raw.glob('*/details/apps/katran.json'))
        if len(paths) != 2:
            raise ValueError(('Expected both stats segments', run, paths))
        for path in paths:
            app = json.loads(path.read_text())
            folder = path.parents[2]
            suite = json.loads((folder / 'details/result.json').read_text())
            phases = {name: reader.phase(app[name], 'bpf') for name in ('baseline', 'post_rejit')}
            if not suite['bpf_stats']:
                for phase in phases.values():
                    phase['xdp_minus_successful_packets'] = None
            log = folder / 'details/shim-logs/katran.post_rejit.log'
            text = log.read_text()
            cases.append(dict(run=run, source=str(path), native_log=str(log),
                app_status=app['status'], app_error=app['error'], stats=suite['bpf_stats'],
                samples=suite['samples'], workload_seconds=suite['workload_seconds'], warmups=suite['warmups'],
                native_replacements=text.count('native-loader replaced prog='),
                native_failures=[line for line in text.splitlines() if 'native-loader failed ' in line],
                same_worker_configurations=(
                    [w['config'] for w in phases['baseline']['workers']] ==
                    [w['config'] for w in phases['post_rejit']['workers']]),
                phases=phases))
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                  scope='Retained hardware cases, all three samples/four workers per phase. Frozen source/settings and image stay as recorded.',
                  cases=cases,
                  interpretation='Both implementations encounter transmitter errors under the same frozen four-thread offered load; stats-on XDP invocations track successful pktgen packets.',
                  limits=[
                      'Stats-off raw run counters remain zero and provide no XDP execution-count comparison.',
                      'Per-drop-site traces remain separate; native execution time can affect receive queue pressure.',
                      'These totals belong to the named hardware runs; earlier quoted27.9M/27.6M case provenance remains separate.'])
    (HERE / 'spark-run8-9.json').write_text(json.dumps(report, indent=2)+'\n')
    for c in cases:
        print(c['run'], c['stats'], c['app_status'], c['same_worker_configurations'],
              {name: {k:p[k] for k in ('successful_packets', 'transmit_errors',
                                       'xdp_invocations', 'xdp_minus_successful_packets')}
               for name,p in c['phases'].items()})


if __name__ == '__main__':
    main()
