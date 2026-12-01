#!/usr/bin/env python3
"""arm64 per-call statistics per source and app (operator 2026-12-01 18:2xZ: "你统计 arm 的就好").
Sources: kprog/results/timing-history-20261127/all-runs.tsv (arm64_qemu, aws_arm64) and
kprog/results/pooled-timing-20261201/members.tsv (Spark runs). Ratio = eBPF ns per call / native ns per call.
Pooled = (sum eBPF ns / sum eBPF calls) / (sum native ns / sum native calls) over every run of the group."""
import csv, re, statistics, collections, sys
rows = collections.defaultdict(list)   # (source, app) -> list of (run, ratio, ens_sum, ecnt, nns_sum, ncnt)
for r in csv.DictReader(open('kprog/results/timing-history-20261127/all-runs.tsv'), delimiter='\t'):
    k = r['kind']
    if k not in ('arm64_qemu', 'aws_arm64'): continue
    run = r['run']
    if k == 'arm64_qemu':
        m = re.search(r'recorded_(\d{8})', run); src = 'qemu-' + (m.group(1) if m else 'other')
    else:
        m = re.search(r'corpus_(\d{6})', run); src = 'aws-' + (m.group(1) if m else 'other')
    try:
        en, nn, ec, nc = float(r['ebpf_ns']), float(r['native_ns']), float(r['ebpf_calls']), float(r['native_calls'])
    except ValueError:
        continue
    rows[(src, r['app'])].append((run, en / nn, en * ec, ec, nn * nc, nc))
for r in csv.DictReader(open('kprog/results/pooled-timing-20261201/members.tsv'), delimiter='\t'):
    if r['arch'] != 'arm64' or r['stats'] != 'on' or not r['per_call']: continue
    try:
        es, ec, ns, nc = (float(r[x]) for x in ('ebpf_ns_sum', 'ebpf_cnt_sum', 'native_ns_sum', 'native_cnt_sum'))
    except ValueError:
        continue
    rows[('spark-' + r['batch'], r['app'])].append((r['run'], float(r['per_call']), es, ec, ns, nc))
w = csv.writer(open(sys.argv[1], 'w', newline=''), delimiter='\t')
w.writerow(['source', 'app', 'runs', 'min', 'median', 'max', 'pooled_per_call', 'run_ids'])
out = []
for (src, app), v in sorted(rows.items()):
    rs = [x[1] for x in v]
    es, ec, ns, nc = (sum(x[i] for x in v) for i in (2, 3, 4, 5))
    pooled = (es / ec) / (ns / nc) if ec and nc and ns else float('nan')
    out.append((src, app, len(v), min(rs), statistics.median(rs), max(rs), pooled))
    w.writerow([src, app, len(v), f'{min(rs):.3f}', f'{statistics.median(rs):.3f}', f'{max(rs):.3f}', f'{pooled:.3f}', ' '.join(x[0] for x in v)])
for o in out: print('\t'.join([o[0], o[1], str(o[2])] + [f'{x:.3f}' for x in o[3:]]))

# Families: qemu-0529/30, aws-2026-06, spark runs 5-14 together, other qemu runs.
fam = collections.defaultdict(list)
for (src, app), v in rows.items():
    f = ('qemu-20260529/30' if src in ('qemu-20260529', 'qemu-20260530') else 'aws-202606' if src.startswith('aws-') else
         'spark-runs' if src.startswith('spark-') else src)
    fam[(f, app)].extend(v)
apps = ['BCC', 'Cilium', 'Katran', 'OTel', 'Tetragon', 'Tracee']
w2 = csv.writer(open(sys.argv[1].replace('stats.tsv', 'summary.tsv'), 'w', newline=''), delimiter='\t')
w2.writerow(['family'] + [a + ' pooled (runs)' for a in apps] + ['geomean of pooled'])
import math
for f in sorted({k[0] for k in fam}):
    cells, logs = [], []
    for a in apps:
        v = fam.get((f, a))
        if not v: cells.append('-'); continue
        es, ec, ns, nc = (sum(x[i] for x in v) for i in (2, 3, 4, 5))
        p = (es / ec) / (ns / nc); cells.append(f'{p:.3f} ({len(v)})'); logs.append(math.log(p))
    g = math.exp(sum(logs) / len(logs)) if len(logs) == 6 else float('nan')
    w2.writerow([f] + cells + [f'{g:.3f}' if len(logs) == 6 else '-'])
    print('\t'.join([f] + cells + [f'{g:.3f}' if len(logs) == 6 else '-']))
