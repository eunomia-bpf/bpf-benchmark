"""Retain closed same-image rotate receipts, placements and counted rows."""
from pathlib import Path
import importlib.util
import json
import os
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RAW = Path('/workspaces/kprog-raw/coordinator/x86-rotate-20261129-6e60')


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    os.sched_setaffinity(0, {16, 18})
    reader = module('placement_reader', HERE.parent / 'x86-run28-29-regressions-20261129/compare.py')
    placement = module('retained_address_reader', HERE.parent / 'x86-d295-tetragon-regression-20261129/placement.py')
    output = HERE / 'rotate-placements'
    output.mkdir(exist_ok=True)
    chain = (RAW / 'chain.done').read_text()
    progress = (RAW / 'progress.log').read_text()
    ended = re.findall(r'^(\S+) end (\S+) stats=(\d) rc=(\d+) run=(\S*)$', progress, re.M)
    for index, (utc, app, stats, rc, run) in enumerate(ended, 1):
        path = output / f'segment-{index:02d}.json'
        if path.exists():
            continue
        record = dict(order='Coordinator2026-11-29T22:29Z item3',
            chain_start_line=chain.splitlines()[0], progress_file=str(RAW / 'progress.log'),
            segment=index, ended_utc=utc, app=app, stats=int(stats), returncode=int(rc), run=run,
            limits=['Placement is the first JIT symbol from the installation receipt, not a sampled PC.',
                    'All counted and uncounted rows remain; >=100 follows the existing May29 aggregate convention.',
                    'Stats-off rows cannot establish measured BPF per-call cost.',
                    'Receipt placement and code length do not identify instructions, cache state or timing cause.'])
        if run:
            folder = Path(run)
            if not folder.is_absolute():
                folder = ROOT / folder
            source = folder / ('details/apps/' + app.replace('/', '__') + '.json')
            data = json.loads(source.read_text())
            log = folder / ('details/shim-logs/' + app.replace('/', '__') + '.post_rejit.log')
            lines = log.read_text().splitlines()
            loads = reader.reader.reader.loader.calls('\n'.join(lines))
            installs = {}
            for call in loads['completed'] + loads['unfinished']:
                if 'replacement_line' not in call:
                    continue
                sides = {}
                for side in ('original', 'native'):
                    info = reader.reader.reader.info(call[side + '_info'])
                    info['placement'] = placement.address(info, lines)
                    sides[side] = info
                installs[sides['native']['id']] = sides
            phases = {}
            for phase in ('baseline', 'post_rejit'):
                part = data[phase]
                if part is None:
                    phases[phase] = None
                    continue
                rows = [dict(r, existing_aggregate_included=int(stats) == 1 and r['run_cnt_delta'] >= 100)
                        for r in part['bpf'].values()]
                counted = [r for r in rows if r['existing_aggregate_included']]
                phases[phase] = dict(rows=rows, counted_calls=sum(r['run_cnt_delta'] for r in counted),
                    counted_time_ns=sum(r['run_time_ns_delta'] for r in counted))
            record.update(source=str(source.relative_to(ROOT)), shim_log=str(log.relative_to(ROOT)),
                status=data['status'], error=data['error'], installs=list(installs.values()), phases=phases,
                load_errors=loads['errors'], unfinished_loads=loads['unfinished'])
            native = phases['post_rejit']
            record['hot_counter'] = (max(native['rows'], key=lambda r: r['run_time_ns_delta'])
                                     if native and native['rows'] and int(stats) == 1 else None)
        with path.open('x') as stream:
            stream.write(json.dumps(record, indent=2) + '\n')
        print('retained', path.name, app, 'stats', stats, 'rc', rc)
    print('closed segments', len(ended))


if __name__ == '__main__':
    main()
