#!/usr/bin/env python3
"""Pool every timing run of one code version (image + source commit), per app and stats setting.

    python3 -I kprog/results/pooled-timing-20261201/pool.py kprog/results/pooled-timing-20261201

Run list: /workspaces/.agent-state/kprog-lanes/dashboard/runs.tsv (arch, batch, run, app, stats).
Image/source per batch: tools/perf-track/batches.tsv. A batch with no row there is its own group
(image and source empty). Raw numbers are read again from each run's details/apps/*.json.

stats on : per call = sum(run_time_ns_delta) / sum(run_cnt_delta) over the programs with at least
           100 runs in the phase (the 05-29 parser's bpf_aggregate), summed over every run of the
           group; baseline = eBPF, post_rejit = native; ratio = eBPF per call / native per call.
stats off: throughput = median(post_rejit workload samples) / median(baseline workload samples),
           over every sample of every run of the group (also the ratio of the sample means).
"""
import csv, glob, json, os, statistics, sys

ROOT = '/workspaces/repository'
RAW = '/workspaces/kprog-raw'
RUNS = '/workspaces/.agent-state/kprog-lanes/dashboard/runs.tsv'
APPFILE = {'OTel': 'otelcol-ebpf-profiler__profiling', 'BCC': 'bcc__set', 'Cilium': 'cilium__agent',
           'Tetragon': 'tetragon__observer', 'Tracee': 'tracee__monitor', 'Katran': 'katran'}


def run_dir(arch, batch, run):
    if arch == 'x86':
        return os.path.join(ROOT, 'corpus/results', run)
    b, host, name = run.split('/')
    hits = glob.glob(os.path.join(RAW, 'arm64-spark-' + b, host, '**', 'corpus/results', name), recursive=True)
    return hits[0] if len(hits) == 1 else None


def agg(app, phase):
    recs = list((((app.get(phase) or {}).get('bpf')) or {}).values())
    keep = [r for r in recs if (r.get('run_cnt_delta') or 0) >= 100]
    return sum(r.get('run_time_ns_delta') or 0 for r in keep), sum(r.get('run_cnt_delta') or 0 for r in keep)


def main(out):
    import importlib.util, types
    m = types.ModuleType('matplotlib'); m.use = lambda *a, **k: None
    p = types.ModuleType('matplotlib.pyplot'); m.pyplot = p
    sys.modules.setdefault('matplotlib', m); sys.modules.setdefault('matplotlib.pyplot', p)
    spec = importlib.util.spec_from_file_location('ne0529', ROOT + '/kprog/docs/archive/native_eval_20260529.py')
    ne = importlib.util.module_from_spec(spec); sys.modules['ne0529'] = ne; spec.loader.exec_module(ne)

    bt = {}
    for l in open(ROOT + '/tools/perf-track/batches.tsv', encoding='utf-8'):
        if l.strip() and not l.startswith('#') and not l.startswith('arch\t'):
            a, b, img, src, _ = (l.rstrip('\n').split('\t') + [''] * 5)[:5]
            bt[(a, b)] = (img, src)
    groups = {}
    for r in csv.DictReader(open(RUNS), delimiter='\t'):
        img, src = bt.get((r['arch'], r['batch']), ('', ''))
        key = (r['arch'], img, src, r['batch'] if not img else '', r['app'], r['stats'])
        groups.setdefault(key, []).append(r)

    pooled, members = [], []
    for key in sorted(groups):
        arch, img, src, ungrouped, app, stats = key
        et = ec = nt = nc = 0
        es, ns = [], []
        used = 0
        for r in sorted(groups[key], key=lambda r: (r['start'], r['run'])):
            d = run_dir(arch, r['batch'], r['run'])
            row = {'arch': arch, 'image': img, 'source': src, 'batch': r['batch'], 'app': app, 'stats': stats,
                   'run': r['run'], 'start': r['start'], 'end': r['end'], 'per_call': r['per_call'],
                   'throughput': r['throughput'], 'ebpf_ns_sum': '', 'ebpf_cnt_sum': '', 'native_ns_sum': '', 'native_cnt_sum': ''}
            if d is None or not glob.glob(os.path.join(d, 'details/apps/*.json')):
                raise SystemExit('missing run dir: %s' % r['run'])
            j = json.load(open(glob.glob(os.path.join(d, 'details/apps/*.json'))[0]))
            e = [s_[0] for s_ in ne.phase_samples(j, 'baseline')]
            n = [s_[0] for s_ in ne.phase_samples(j, 'post_rejit')]
            es += e; ns += n
            if stats == 'on':
                a, b = agg(j, 'baseline'), agg(j, 'post_rejit')
                et += a[0]; ec += a[1]; nt += b[0]; nc += b[1]
                row.update(ebpf_ns_sum=a[0], ebpf_cnt_sum=a[1], native_ns_sum=b[0], native_cnt_sum=b[1])
            members.append(row); used += 1
        rec = {'arch': arch, 'image': img, 'source': src, 'batch': ungrouped or ','.join(sorted({r['batch'] for r in groups[key]})),
               'app': app, 'stats': stats, 'runs': used, 'ebpf_ns_sum': '', 'ebpf_cnt_sum': '', 'native_ns_sum': '',
               'native_cnt_sum': '', 'ebpf_per_call': '', 'native_per_call': '', 'per_call_ratio': '',
               'tp_median_ratio': '', 'tp_mean_ratio': '', 'samples': len(es)}
        if stats == 'on' and ec and nc and nt:
            rec.update(ebpf_ns_sum=et, ebpf_cnt_sum=ec, native_ns_sum=nt, native_cnt_sum=nc,
                       ebpf_per_call='%.1f' % (et / ec), native_per_call='%.1f' % (nt / nc), per_call_ratio='%.3f' % ((et / ec) / (nt / nc)))
        if es and ns and statistics.median(es) and statistics.mean(es):
            rec.update(tp_median_ratio='%.3f' % (statistics.median(ns) / statistics.median(es)),
                       tp_mean_ratio='%.3f' % (statistics.mean(ns) / statistics.mean(es)))
        pooled.append(rec)

    def write(name, rows):
        with open(os.path.join(out, name), 'w') as f:
            cols = list(rows[0])
            f.write('\t'.join(cols) + '\n')
            for r in rows:
                f.write('\t'.join(str(r[c]) for c in cols) + '\n')
    write('pooled.tsv', pooled)
    write('members.tsv', members)
    print(len(pooled), 'groups,', len(members), 'runs')


main(sys.argv[1])
