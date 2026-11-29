#!/usr/bin/env python3
"""kprog timing tracker: every full timing run on x86 (KVM) and arm64 (Spark), one algorithm.

Reads recorded results only: corpus/results (x86), /workspaces/kprog-raw/arm64-spark-run*/
(arm64, copied from the Sparks after each run) and the coordinator's rotate progress logs.
Numbers come from the 05-29 parser, kprog/docs/archive/native_eval_20260529.py, the same code
behind the 05-29 table and the hourly reports:
  per call (stats on)    = eBPF aggregate ns per run / native aggregate ns per run
                           (bpf_aggregate: programs with at least 100 runs in the phase)
  throughput (stats off) = median(native samples) / median(eBPF samples)
A full run is the frozen entry's default: 3 samples of 180 s. Shorter checks are left out.

    python3 tools/perf-track/perf_track.py tsv        > runs.tsv    one row per run and app
    python3 tools/perf-track/perf_track.py metrics    > metrics.txt Prometheus text format
    python3 tools/perf-track/perf_track.py serve --port 9814         /metrics, /runs.tsv, /runs.csv
                                                                     (?arch=&stats=&app=&nodefect=1)
                                                                     and /refs.csv, rescanned every 60 s
The Grafana board "kprog 性能" on dash.yunwei37.com reads /metrics through Prometheus and the two
CSV paths through its Infinity datasource (spark-manage services/monitoring, Service coder/kprog-perf).

defects.tsv next to this script lists the documented defect windows (receipts in
kprog/results/timing-history-20261127/README.md); rows inside a window carry its reason as the
defect label, also on the 05-29, 11-27 (last run before 11-28) and latest values.
"""
import argparse, csv, datetime as dt, glob, http.server, importlib.util, json, os, re, statistics
import sys, threading, time, types, urllib.parse

ROOT = '/workspaces/repository'
RAW = '/workspaces/kprog-raw'
HERE = os.path.dirname(os.path.abspath(__file__))
APPS = {'otelcol-ebpf-profiler__profiling': 'OTel', 'bcc__set': 'BCC', 'cilium__agent': 'Cilium',
        'tetragon__observer': 'Tetragon', 'tracee__monitor': 'Tracee', 'katran': 'Katran'}
APP_BY_PATH = {'otelcol-ebpf-profiler/profiling': 'OTel', 'bcc/set': 'BCC', 'cilium/agent': 'Cilium',
               'tetragon/observer': 'Tetragon', 'tracee/monitor': 'Tracee', 'katran': 'Katran'}
REF_1127 = '2026-11-28T00:00:00'
LINE = re.compile(r'^(\S+Z) (start|end) (\S+) stats=(\d)(?: rc=(\d+) run=(\S*))?')


def load_parser():
    m = types.ModuleType('matplotlib'); m.use = lambda *a, **k: None
    p = types.ModuleType('matplotlib.pyplot'); m.pyplot = p
    sys.modules.setdefault('matplotlib', m); sys.modules.setdefault('matplotlib.pyplot', p)
    spec = importlib.util.spec_from_file_location('ne0529', os.path.join(ROOT, 'kprog/docs/archive/native_eval_20260529.py'))
    ne = importlib.util.module_from_spec(spec); sys.modules['ne0529'] = ne; spec.loader.exec_module(ne)
    return ne


NE = load_parser()


def iso(ts):
    return (ts or '')[:19]


def progress_lines(path):
    try:
        for line in open(path, errors='replace'):
            m = LINE.match(line.strip())
            if m:
                yield m.groups()
    except OSError:
        return


def batches():
    """run basename -> (arch, batch, start, end) from the coordinator and Spark progress logs."""
    out = {}
    for path in sorted(glob.glob(os.path.join(RAW, 'coordinator', '*', 'progress.log'))):
        batch = os.path.basename(os.path.dirname(path))
        starts = {}
        for ts, kind, app, stats, rc, run in progress_lines(path):
            if kind == 'start':
                starts[(app, stats)] = ts
            elif run:
                out[os.path.basename(run)] = ('x86', batch, iso(starts.get((app, stats), '')), iso(ts))
    for path in sorted(glob.glob(os.path.join(RAW, 'arm64-spark-run*', '*', 'progress.log'))):
        batch = path.split(os.sep)[-3].replace('arm64-spark-', '')
        starts = {}
        for ts, kind, app, stats, rc, run in progress_lines(path):
            if kind == 'start':
                starts[(app, stats)] = ts
            elif run:
                out.setdefault(batch + '/' + os.path.basename(run), ('arm64', batch, iso(starts.get((app, stats), '')), iso(ts)))
    return out


def running():
    """Segments started within the last two hours whose log has no end line yet."""
    now = time.time()
    out = []
    for path in glob.glob(os.path.join(RAW, 'coordinator', '*', 'progress.log')):
        last = None
        for g in progress_lines(path):
            last = g
        if last and last[1] == 'start':
            t = dt.datetime.strptime(last[0], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=dt.timezone.utc).timestamp()
            if now - t < 7200:
                out.append({'arch': 'x86', 'batch': os.path.basename(os.path.dirname(path)),
                            'app': APP_BY_PATH.get(last[2], last[2]), 'stats': 'on' if last[3] == '1' else 'off',
                            'start': t})
    return out


def defects():
    rules = []
    path = os.path.join(HERE, 'defects.tsv')
    for r in csv.DictReader((l for l in open(path) if not l.startswith('#')), delimiter='\t'):
        rules.append(r)
    return rules


def defect_of(rules, row):
    day = row['end'][:10]
    for r in rules:
        if r['arch'] != row['arch'] or r['app'] != row['app'] or not (r['from'] <= day <= r['to']):
            continue
        value = row['per_call'] if row['stats'] == 'on' else row['throughput']
        if r['min_ratio'] and (value is None or value < float(r['min_ratio'])):
            continue
        return r['reason']
    return ''


def app_row(run_dir, meta):
    files = sorted(glob.glob(os.path.join(run_dir, 'details', 'apps', '*.json')))
    if len(files) != 1:
        return None
    name = APPS.get(os.path.basename(files[0])[:-5])
    if not name:
        return None
    j = json.load(open(files[0]))
    if j.get('status') != 'ok':
        return None
    row = {'app': name, 'stats': 'on' if meta.get('bpf_stats') else 'off', 'samples': meta.get('samples'),
           'seconds': meta.get('workload_seconds'), 'per_call': None, 'ebpf_ns': None, 'native_ns': None,
           'ebpf_programs': '', 'native_programs': '', 'throughput': None}
    e = [s[0] for s in NE.phase_samples(j, 'baseline')]
    n = [s[0] for s in NE.phase_samples(j, 'post_rejit')]
    if e and n and statistics.median(e):
        row['throughput'] = statistics.median(n) / statistics.median(e)
    if row['stats'] == 'on':
        a = NE.bpf_aggregate(j, 'baseline'); b = NE.bpf_aggregate(j, 'post_rejit')
        if a[0] == a[0] and b[0] == b[0] and b[0]:
            row.update(per_call=a[0] / b[0], ebpf_ns=a[0], native_ns=b[0],
                       ebpf_programs='%d/%d' % (a[1], a[2]), native_programs='%d/%d' % (b[1], b[2]))
    return row


class Tracker:
    def __init__(self):
        self.cache = {}
        self.lock = threading.Lock()
        self.rows, self.refs, self.live, self.scanned = [], {}, [], 0.0

    def candidates(self):
        for meta in glob.glob(os.path.join(ROOT, 'corpus', 'results', 'x86_kvm_corpus_*', 'metadata.json')):
            yield 'x86', None, None, meta
        for base in glob.glob(os.path.join(RAW, 'arm64-spark-run*')):
            batch = os.path.basename(base).replace('arm64-spark-', '')
            for meta in glob.glob(os.path.join(base, '*', '**', 'corpus', 'results', 'arm64_qemu_corpus_*', 'metadata.json'), recursive=True):
                yield 'arm64', batch, os.path.relpath(meta, base).split(os.sep)[0], meta

    def row(self, arch, batch, host, meta_path, where):
        try:
            mtime = os.stat(meta_path).st_mtime
        except OSError:
            return None
        key = meta_path
        hit = self.cache.get(key)
        if hit and hit[0] == mtime:
            return hit[1]
        row = None
        try:
            meta = json.load(open(meta_path))
            full = meta.get('samples') == 3 and float(meta.get('workload_seconds') or 0) >= 170
            if meta.get('status') == 'completed' and full:
                run_dir = os.path.dirname(meta_path)
                run = os.path.basename(run_dir)
                row = app_row(run_dir, meta)
                if row:
                    if arch == 'x86':
                        info = where.get(run)
                        row.update(arch='x86', run=run, batch=info[1] if info else 'corpus',
                                   start=iso(meta.get('started_at')), end=iso(meta.get('completed_at') or meta.get('last_updated_at')))
                    else:
                        info = where.get(batch + '/' + run)
                        if not info:
                            row = None
                        else:
                            row.update(arch='arm64', run=batch + '/' + host + '/' + run,
                                       batch=batch, start=info[2], end=info[3])
        except Exception as exc:  # a run still being written; picked up on the next scan
            print('skip %s: %s' % (meta_path, exc), file=sys.stderr)
            return None
        self.cache[key] = (mtime, row)
        return row

    def reference_0529(self):
        refs = {}
        names = {'bcc': 'BCC', 'otel': 'OTel', 'otelcol': 'OTel', 'cilium': 'Cilium', 'tetragon': 'Tetragon',
                 'tracee': 'Tracee', 'katran': 'Katran'}
        for key, spec in NE.CORPUS.items():
            app = APP_BY_PATH.get(spec.get('app', ''), names.get(key.split('-')[0], key))
            for stats, field in (('on', 'stats_on'), ('off', 'stats_off')):
                if not spec.get(field):
                    continue
                run_dir = os.path.join(ROOT, spec[field])
                try:
                    meta = json.load(open(os.path.join(run_dir, 'metadata.json')))
                    r = app_row(run_dir, meta)
                except Exception:
                    r = None
                if r:
                    r.update(arch='x86', batch='05-29 table', run=spec[field].split('/')[-1],
                             start='2026-05-29T00:00:00', end='2026-05-29T00:00:00')
                    r['defect'] = defect_of(defects(), r)
                    refs[('x86', app, stats, '05-29')] = r
        return refs

    def scan(self):
        where = batches()
        rules = defects()
        rows = []
        for arch, batch, host, meta in self.candidates():
            r = self.row(arch, batch, host, meta, where)
            if r:
                r = dict(r)
                r['defect'] = defect_of(rules, r)
                rows.append(r)
        rows.sort(key=lambda r: (r['end'], r['arch'], r['app']))
        refs = self.reference_0529() if not self.refs else {k: v for k, v in self.refs.items() if k[3] == '05-29'}
        for r in rows:  # the last run at each point, its defect reason (if any) travels with it as a label
            refs[(r['arch'], r['app'], r['stats'], 'latest')] = r
            if r['end'] < REF_1127:
                refs[(r['arch'], r['app'], r['stats'], '11-27')] = r
        live = running()
        with self.lock:
            self.rows, self.refs, self.live, self.scanned = rows, refs, live, time.time()

    # ------------------------------------------------------------------ output
    COLS = ['arch', 'batch', 'run', 'app', 'stats', 'start', 'end', 'samples', 'seconds', 'ebpf_ns', 'native_ns',
            'per_call', 'ebpf_programs', 'native_programs', 'throughput', 'defect']

    def tsv(self):
        with self.lock:
            rows = list(self.rows)
        out = ['\t'.join(self.COLS)]
        for r in rows:
            out.append('\t'.join(('%.3f' % r[c] if c in ('per_call', 'throughput') else '%.1f' % r[c])
                                 if isinstance(r.get(c), float) and c != 'seconds' else str(r.get(c) if r.get(c) is not None else '')
                                 for c in self.COLS))
        return '\n'.join(out) + '\n'

    @staticmethod
    def epoch_ms(s):
        return int(dt.datetime.strptime(s, '%Y-%m-%dT%H:%M:%S').replace(tzinfo=dt.timezone.utc).timestamp() * 1000) if s else ''

    def runs_csv(self, query):
        """Rows for the Grafana Infinity panels; query keys arch, stats, app filter, nodefect=1 drops defect rows."""
        with self.lock:
            rows = list(self.rows)
        f = {k: v[0] for k, v in query.items()}
        cols = ['t_ms', 'end', 'arch', 'app', 'stats', 'batch', 'per_call', 'ebpf_ns', 'native_ns', 'throughput', 'defect', 'run']
        out = [','.join(cols)]
        for r in rows:
            if any(f.get(k) and r[k] != f[k] for k in ('arch', 'stats', 'app')) or (f.get('nodefect') == '1' and r['defect']):
                continue
            vals = [self.epoch_ms(r['end']), r['end'] + 'Z', r['arch'], r['app'], r['stats'], r['batch'],
                    '%.4f' % r['per_call'] if r['per_call'] is not None else '',
                    '%.1f' % r['ebpf_ns'] if r['ebpf_ns'] is not None else '',
                    '%.1f' % r['native_ns'] if r['native_ns'] is not None else '',
                    '%.4f' % r['throughput'] if r['throughput'] is not None else '', r['defect'], r['run']]
            out.append(','.join('"%s"' % str(v).replace('"', "'") for v in vals))
        return '\n'.join(out) + '\n'

    def refs_csv(self):
        """One row per arch and app: latest, 11-27 (last run before 11-28) and 05-29, per call and native ns."""
        with self.lock:
            refs = dict(self.refs)
        cols = ['arch', 'app', 'latest', 'latest_end', 'latest_batch', 'latest_native_ns', 'latest_ebpf_ns',
                'd1127', 'd1127_end', 'd1127_batch', 'd1127_native_ns', 'd1127_ebpf_ns', 'per_call_change_pct',
                'native_ns_change_pct', 'd0529', 'latest_throughput', 'd1127_throughput', 'defects']
        out = [','.join(cols)]
        for arch in ('x86', 'arm64'):
            for app in ('OTel', 'BCC', 'Cilium', 'Tetragon', 'Tracee', 'Katran'):
                lt, d7, d5 = (refs.get((arch, app, 'on', k)) for k in ('latest', '11-27', '05-29'))
                lto, d7o = refs.get((arch, app, 'off', 'latest')), refs.get((arch, app, 'off', '11-27'))
                if not lt:
                    continue
                g = lambda r, k, fmt: (fmt % r[k]) if r and r.get(k) is not None else ''
                change = '%.1f' % ((lt['per_call'] / d7['per_call'] - 1) * 100) if d7 and d7['per_call'] else ''
                nchange = '%.1f' % ((lt['native_ns'] / d7['native_ns'] - 1) * 100) if d7 and d7['native_ns'] else ''
                notes = '; '.join('%s: %s' % (n, r['defect']) for n, r in (('latest', lt), ('11-27', d7), ('05-29', d5)) if r and r.get('defect'))
                vals = [arch, app, g(lt, 'per_call', '%.3f'), lt['end'][:16].replace('T', ' '), lt['batch'],
                        g(lt, 'native_ns', '%.1f'), g(lt, 'ebpf_ns', '%.1f'), g(d7, 'per_call', '%.3f'),
                        d7['end'][:16].replace('T', ' ') if d7 else '', d7['batch'] if d7 else '',
                        g(d7, 'native_ns', '%.1f'), g(d7, 'ebpf_ns', '%.1f'), change, nchange, g(d5, 'per_call', '%.3f'),
                        g(lto, 'throughput', '%.3f'), g(d7o, 'throughput', '%.3f'), notes]
                out.append(','.join('"%s"' % str(v).replace('"', "'") for v in vals))
        return '\n'.join(out) + '\n'

    def metrics(self):
        with self.lock:
            rows, refs, live, scanned = list(self.rows), dict(self.refs), list(self.live), self.scanned
        lines = []

        def esc(v):
            return str(v).replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ')

        def emit(name, labels, value):
            if value is None:
                return
            lines.append('%s{%s} %s' % (name, ','.join('%s="%s"' % (k, esc(v)) for k, v in labels.items()), repr(float(value))))

        def ts(s):
            return dt.datetime.strptime(s, '%Y-%m-%dT%H:%M:%S').replace(tzinfo=dt.timezone.utc).timestamp() if s else None

        help_ = {
            'kprog_run_per_call_ratio': 'eBPF ns per run / native ns per run, one full stats-on run (05-29 parser)',
            'kprog_run_ebpf_ns_per_call': 'eBPF aggregate ns per program run, one full stats-on run',
            'kprog_run_native_ns_per_call': 'native aggregate ns per program run, one full stats-on run',
            'kprog_run_throughput_ratio': 'median native / median eBPF workload throughput, one full stats-off run',
            'kprog_run_end_timestamp_seconds': 'end of the run (x86 metadata, arm64 Spark progress log)',
            'kprog_per_call_ratio': 'per call by reference point: latest, 11-27 (last before 11-28), 05-29',
            'kprog_ebpf_ns_per_call': 'eBPF ns per run by reference point',
            'kprog_native_ns_per_call': 'native ns per run by reference point',
            'kprog_throughput_ratio': 'throughput ratio by reference point',
            'kprog_reference_end_timestamp_seconds': 'end of the run behind each reference point',
            'kprog_timing_running_start_timestamp_seconds': 'start of a timing segment that is running now',
            'kprog_track_scan_timestamp_seconds': 'time of the last rescan',
            'kprog_track_runs': 'full runs found, by arch and stats',
        }
        for k, v in help_.items():
            lines.append('# HELP %s %s' % (k, v)); lines.append('# TYPE %s gauge' % k)
        for r in rows:
            base = {'arch': r['arch'], 'app': r['app'], 'batch': r['batch'], 'run': r['run'], 'day': r['end'][:10],
                    'end': r['end'][:16].replace('T', ' '), 'defect': r['defect']}
            if r['stats'] == 'on':
                emit('kprog_run_per_call_ratio', base, r['per_call'])
                emit('kprog_run_ebpf_ns_per_call', base, r['ebpf_ns'])
                emit('kprog_run_native_ns_per_call', base, r['native_ns'])
            else:
                emit('kprog_run_throughput_ratio', base, r['throughput'])
            emit('kprog_run_end_timestamp_seconds', dict(base, stats=r['stats']), ts(r['end']))
        for (arch, app, stats, ref), r in sorted(refs.items()):
            lab = {'arch': arch, 'app': app, 'ref': ref, 'batch': r.get('batch', ''),
                   'end': (r.get('end') or '')[:16].replace('T', ' '), 'defect': r.get('defect', '')}
            if stats == 'on':
                emit('kprog_per_call_ratio', lab, r['per_call'])
                emit('kprog_ebpf_ns_per_call', lab, r['ebpf_ns'])
                emit('kprog_native_ns_per_call', lab, r['native_ns'])
            else:
                emit('kprog_throughput_ratio', lab, r['throughput'])
            emit('kprog_reference_end_timestamp_seconds', dict(lab, stats=stats), ts(r.get('end')))
        for s in live:
            emit('kprog_timing_running_start_timestamp_seconds', {k: v for k, v in s.items() if k != 'start'}, s['start'])
        counts = {}
        for r in rows:
            counts[(r['arch'], r['stats'])] = counts.get((r['arch'], r['stats']), 0) + 1
        for (arch, stats), c in sorted(counts.items()):
            emit('kprog_track_runs', {'arch': arch, 'stats': stats}, c)
        lines.append('kprog_track_scan_timestamp_seconds %s' % repr(float(scanned)))
        return '\n'.join(lines) + '\n'


def serve(port, interval):
    tracker = Tracker()
    tracker.scan()

    def loop():
        while True:
            time.sleep(interval)
            try:
                tracker.scan()
            except Exception as exc:
                print('scan failed: %s' % exc, file=sys.stderr)

    threading.Thread(target=loop, daemon=True).start()

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            path, _, qs = self.path.partition('?')
            if path == '/metrics':
                body, ctype = tracker.metrics(), 'text/plain; version=0.0.4'
            elif path == '/runs.tsv':
                body, ctype = tracker.tsv(), 'text/tab-separated-values; charset=utf-8'
            elif path == '/runs.csv':
                body, ctype = tracker.runs_csv(urllib.parse.parse_qs(qs)), 'text/csv; charset=utf-8'
            elif path == '/refs.csv':
                body, ctype = tracker.refs_csv(), 'text/csv; charset=utf-8'
            else:
                self.send_response(404); self.end_headers(); return
            data = body.encode()
            self.send_response(200)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *a):
            pass

    http.server.ThreadingHTTPServer(('0.0.0.0', port), Handler).serve_forever()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['tsv', 'metrics', 'serve'])
    ap.add_argument('--port', type=int, default=9814)
    ap.add_argument('--interval', type=int, default=60)
    a = ap.parse_args()
    if a.mode == 'serve':
        serve(a.port, a.interval)
    t = Tracker(); t.scan()
    sys.stdout.write(t.tsv() if a.mode == 'tsv' else t.metrics())


if __name__ == '__main__':
    main()
