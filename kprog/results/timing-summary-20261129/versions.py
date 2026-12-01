#!/usr/bin/env python3
"""Every full timing run grouped by version (one timing batch on one image), with the 05-29 parser numbers of
tools/perf-track/perf_track.py. Writes runs.tsv (every full run) and versions.tsv (one row per version and app:
the last stats-on and stats-off run of that version, its defect label, and the version's per-call geometric mean
over the apps it measured).

    python3 kprog/results/timing-summary-20261129/versions.py
"""
import collections, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools', 'perf-track'))
import perf_track as pt

t = pt.Tracker(); t.scan()
open(os.path.join(HERE, 'runs.tsv'), 'w').write(t.tsv())
on, off = collections.defaultdict(dict), collections.defaultdict(dict)
for r in t.rows:
    (on if r['stats'] == 'on' else off)[(r['arch'], r['batch'])][r['app']] = r
rows = []
for key in sorted(set(on) | set(off), key=lambda k: (k[0], min(x['end'] for x in list(on.get(k, {}).values()) + list(off.get(k, {}).values())))):
    a, b = on.get(key, {}), off.get(key, {})
    vals = [a[x]['per_call'] for x in a if a[x]['per_call']]
    gm = math.exp(sum(map(math.log, vals)) / len(vals)) if vals else None
    clean = vals and all(not r['defect'] for r in list(a.values()) + list(b.values()))
    for app in pt.APP_ORDER:
        r, s = a.get(app), b.get(app)
        if not r and not s:
            continue
        rows.append([key[0], key[1], (r or s)['end'][:16], app,
                     '%.3f' % r['per_call'] if r and r['per_call'] else '', '%.1f' % r['ebpf_ns'] if r and r['ebpf_ns'] else '',
                     '%.1f' % r['native_ns'] if r and r['native_ns'] else '', '%.3f' % s['throughput'] if s and s['throughput'] else '',
                     (r or {}).get('defect', '') or (s or {}).get('defect', ''), '%d' % len(a), '%.3f' % gm if gm else '', 'yes' if clean else 'no'])
with open(os.path.join(HERE, 'versions.tsv'), 'w') as f:
    f.write('\t'.join(['arch', 'version', 'end', 'app', 'per_call', 'ebpf_ns', 'native_ns', 'throughput', 'defect',
                       'apps_with_stats_on', 'per_call_geomean', 'defect_free']) + '\n')
    for x in rows:
        f.write('\t'.join(x) + '\n')
print(len(t.rows), 'runs;', len(rows), 'version rows')
