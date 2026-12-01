"""Read-only: per-app, per-run numbers for every arm64 timing run (5-11, 13, 14) with the 05-29 evaluator.
Prints one TSV row per (run, app, stats): per-call ns (eBPF, native, ratio), counted programs, throughput median ratio and each sample ratio."""
import sys, json, glob, statistics, types, importlib.util, pathlib
_m = types.ModuleType('matplotlib'); _m.use = lambda *a, **k: None
_p = types.ModuleType('matplotlib.pyplot'); _m.pyplot = _p
sys.modules['matplotlib'] = _m; sys.modules['matplotlib.pyplot'] = _p
spec = importlib.util.spec_from_file_location('ne', '/workspaces/repository/kprog/docs/archive/native_eval_20260529.py')
ne = importlib.util.module_from_spec(spec); sys.modules['ne'] = ne; spec.loader.exec_module(ne)
print('\t'.join(['run','host','app','stats','status','ebpf_ns','native_ns','per_call','thr_median','thr_samples','run_dir']))
for n in sys.argv[1:]:
    RAW = pathlib.Path('/workspaces/kprog-raw/arm64-spark-run' + n)
    for host in ('spark-9773', 'spark-d5fe'):
        root = RAW / host / 'root/workspaces/repository'
        if not root.exists():
            root = RAW / host / 'workspaces/repository'
        ne.ROOT = root
        for r in sorted(glob.glob(str(root / 'corpus/results/arm64_qemu_corpus_*'))):
            try:
                rel = str(pathlib.Path(r).relative_to(root))
                md = json.load(open(r + '/metadata.json'))
                app, _ = ne.load_app(rel)
                e = [s[0] for s in ne.phase_samples(app, 'baseline')]
                nn = [s[0] for s in ne.phase_samples(app, 'post_rejit')]
                thr = statistics.median(nn) / statistics.median(e) if e and nn else None
                each = ','.join('%.3f' % (b / a) for a, b in zip(e, nn))
                st = 'on' if md.get('bpf_stats') else 'off'
                a = b = (0, 0)
                if md.get('bpf_stats'):
                    a = ne.bpf_aggregate(app, 'baseline'); b = ne.bpf_aggregate(app, 'post_rejit')
                pc = ('%.1f\t%.1f\t%.3f' % (a[0], b[0], a[0] / b[0])) if st == 'on' and a[0] and b[0] else '\t\t'
                print('\t'.join([n, host, app.get('app', '?'), st, str(app.get('status')), pc, '%.3f' % thr if thr else '', each, r.split('/')[-1]]))
            except Exception as ex:
                print('\t'.join([n, host, r.split('/')[-1], 'ERR', repr(ex)[:80]]))
