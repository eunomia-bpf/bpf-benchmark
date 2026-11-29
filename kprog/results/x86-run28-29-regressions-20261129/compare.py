"""Use the ARM comparison's original-tag grouping on the two x86 rotates."""
from pathlib import Path
import csv
import datetime
import importlib.util
import json
import os
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
spec = importlib.util.spec_from_file_location('arm_comparison',
    HERE.parent / 'arm64-run8-9-regressions-20261129/compare.py')
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


def case(date, app, run=None):
    if run is None:
        summary = ROOT / f'kprog/results/x86-rotate-{date}/summary.tsv'
        rows = [r for r in csv.DictReader(summary.open(), delimiter='\t')
                if r['app'] == app and r['stats'] == '1']
    else:
        rows = [dict(run=run, provenance='explicit recorded case')]
    if len(rows) != 1:
        raise ValueError(('Stats-on case count', date, app, rows))
    folder = ROOT / rows[0]['run'] / 'details'
    path = folder / 'apps' / (app.replace('/', '__')+'.json')
    data = json.loads(path.read_text())
    log = folder / 'shim-logs' / (app.replace('/', '__')+'.post_rejit.log')
    loads = reader.reader.loader.calls(log.read_text())
    installs = {}
    for call in loads['completed'] + loads['unfinished']:
        if 'replacement_line' not in call:
            continue
        original, native = reader.reader.info(call['original_info']), reader.reader.info(call['native_info'])
        if native['id'] in installs:
            raise ValueError(('Repeated installation ID', app, native['id']))
        installs[native['id']] = dict(original=original, native=native,
            load_start_line=call['start_line'], pid=call['pid'])
    phases = {}
    for phase in ('baseline', 'post_rejit'):
        counters = [dict(r) for r in data[phase]['bpf'].values()]
        if phase == 'post_rejit':
            for counter in counters:
                counter['installation'] = installs.get(counter['id'])
        calls = sum(r['run_cnt_delta'] for r in counters)
        elapsed = sum(r['run_time_ns_delta'] for r in counters)
        named = reader.groups(counters, lambda r: (r['type'], r['name']))
        tagged = reader.groups([r for r in counters if r.get('installation')], lambda r: (
            r['installation']['original']['type'], r['installation']['original']['name'],
            r['installation']['original']['tag'], r['installation']['original']['xlated_bytes']))
        phases[phase] = dict(rows=counters, named_groups=list(named.values()),
            tagged_groups=list(tagged.values()), calls=calls, time_ns=elapsed,
            ns_per_call=elapsed/calls if calls else None)
    return dict(date=date, source=str(path), log=str(log), summary_row=rows[0],
        status=data['status'], error=data['error'], phases=phases,
        replacements=loads['replacements'], installs=list(installs.values()),
        load_errors=loads['errors'], unfinished_loads=loads['unfinished'],
        native_rows_without_install_receipt=[r for r in phases['post_rejit']['rows']
                                              if r['installation'] is None])


def main():
    os.sched_setaffinity(0, {16, 18})
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        order='Coordinator2026-11-29T05:17Z, x86 Tetragon/OTel diagnosis before next image.',
        group_labels=dict(run8='x86 rotate20261128/image6b88c0ba4c22',
                          run9='x86 rotate20261129/image4ac11a36f634'),
        limits=['ARM comparison field labels run8/run9 denote earlier/later x86 rotates here.',
            'All raw counters/zero-count groups retained; original tag matches bytecode groups, not map contents or attachment identity.',
            'Contribution changes include invocation mix. Baseline name groups can combine truncated names.',
            'Installed code lengths are receipts, not captured instructions. Source causality remains separate.'], apps={})
    for app in ['tetragon/observer', 'otelcol-ebpf-profiler/profiling']:
        old, new = (case(date, app) for date in ('20261128', '20261129'))
        tagged = reader.comparisons(old, new, 'tagged_groups')
        report['apps'][app] = dict(run8=old, run9=new, native_tag_comparison=tagged,
            native_name_comparison=reader.comparisons(old, new, 'named_groups'))
        print(app, 'native', old['phases']['post_rejit']['ns_per_call'],
              new['phases']['post_rejit']['ns_per_call'], 'unmatched',
              len(old['native_rows_without_install_receipt']), len(new['native_rows_without_install_receipt']))
        for g in tagged[:10]:
            a, b = g['run8'], g['run9']
            print(g['key'], 'ns', a['ns_per_call'] if a else None, b['ns_per_call'] if b else None,
                'contribution', g['contribution_change_ns'],
                'calls', a['calls'] if a else None, b['calls'] if b else None,
                'bytes', sorted({r['bytes_jited'] for r in a['rows']}) if a else None,
                sorted({r['bytes_jited'] for r in b['rows']}) if b else None)
    (HERE / 'comparison.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
