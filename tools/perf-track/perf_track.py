#!/usr/bin/env python3
"""kprog timing board: every full timing run on x86 (KVM) and arm64 (Spark), one algorithm, a cause per change.

Reads recorded results only: corpus/results (x86), /workspaces/kprog-raw/arm64-spark-run*/ (arm64,
copied from the Sparks after each run) and the coordinator's progress logs. Numbers come from the
05-29 parser, kprog/docs/archive/native_eval_20260529.py, the same code behind the 05-29 table and
the hourly reports:
  per call (stats on)    = eBPF aggregate ns per run / native aggregate ns per run
                           (bpf_aggregate: programs with at least 100 runs in the phase)
  throughput (stats off) = median(native samples) / median(eBPF samples)
A full run is the frozen entry's default, 3 samples of 180 s; every such run is on the board.

Files next to this script:
  batches.tsv  arch, batch, image, source commit, note: what each timing batch ran
  causes.tsv   arch, app, batch, from, to, cause, receipt: why a value changed from the run before
               (the most specific matching row wins; app "*" and empty batch/from/to match all)
  defects.tsv  documented defect windows (receipts in kprog/results/timing-history-20261127/README.md)

    python3 tools/perf-track/perf_track.py tsv            one row per run and app
    python3 tools/perf-track/perf_track.py html > x.html  the board as one HTML page
    python3 tools/perf-track/perf_track.py serve [--port 9814] [--out DIR]
        rescans every 60 s, serves / (the board) and /runs.tsv, and writes DIR/index.html and DIR/runs.tsv
"""
import argparse, csv, datetime as dt, glob, html, http.server, importlib.util, json, os, re, statistics
import subprocess, sys, threading, time, types

ROOT = '/workspaces/repository'
RAW = '/workspaces/kprog-raw'
HERE = os.path.dirname(os.path.abspath(__file__))
APP_ORDER = ['OTel', 'BCC', 'Cilium', 'Tetragon', 'Tracee', 'Katran']
APPS = {'otelcol-ebpf-profiler__profiling': 'OTel', 'bcc__set': 'BCC', 'cilium__agent': 'Cilium',
        'tetragon__observer': 'Tetragon', 'tracee__monitor': 'Tracee', 'katran': 'Katran'}
APP_BY_PATH = {'otelcol-ebpf-profiler/profiling': 'OTel', 'bcc/set': 'BCC', 'cilium/agent': 'Cilium',
               'tetragon/observer': 'Tetragon', 'tracee/monitor': 'Tracee', 'katran': 'Katran'}
REF_1127 = '2026-11-28T00:00:00'
LINE = re.compile(r'^(\S+Z) (start|end) (\S+) stats=(\d)(?: rc=(\d+) run=(\S*))?')
CODE_PATHS = ['kprog', ':!kprog/results', ':!kprog/docs', ':!kprog/formal', 'vendor/bpf', 'bpfopt', 'runner', 'corpus/config']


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


def table(name):
    path = os.path.join(HERE, name)
    if not os.path.exists(path):
        return []
    return list(csv.DictReader((l for l in open(path, encoding='utf-8') if l.strip() and not l.startswith('#')), delimiter='\t'))


def progress_lines(path):
    try:
        for line in open(path, errors='replace'):
            m = LINE.match(line.strip())
            if m:
                yield m.groups()
    except OSError:
        return


def batches_from_logs():
    """run key -> (batch, start, end) from the coordinator and Spark progress logs."""
    out = {}
    for path in sorted(glob.glob(os.path.join(RAW, 'coordinator', '*', 'progress.log'))):
        batch = os.path.basename(os.path.dirname(path))
        starts = {}
        for ts, kind, app, stats, rc, run in progress_lines(path):
            if kind == 'start':
                starts[(app, stats)] = ts
            elif run:
                out[os.path.basename(run)] = (batch, iso(starts.get((app, stats), '')), iso(ts))
    for path in sorted(glob.glob(os.path.join(RAW, 'arm64-spark-run*', '*', 'progress.log'))):
        batch = path.split(os.sep)[-3].replace('arm64-spark-', '')
        starts = {}
        for ts, kind, app, stats, rc, run in progress_lines(path):
            if kind == 'start':
                starts[(app, stats)] = ts
            elif run:
                out.setdefault(batch + '/' + os.path.basename(run), (batch, iso(starts.get((app, stats), '')), iso(ts)))
    return out


def running():
    """Segments started within the last two hours whose log has no end line yet."""
    out = []
    for path in glob.glob(os.path.join(RAW, 'coordinator', '*', 'progress.log')):
        last = None
        for g in progress_lines(path):
            last = g
        if last and last[1] == 'start':
            t = dt.datetime.strptime(last[0], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=dt.timezone.utc)
            if time.time() - t.timestamp() < 7200:
                out.append({'arch': 'x86', 'batch': os.path.basename(os.path.dirname(path)),
                            'app': APP_BY_PATH.get(last[2], last[2]), 'stats': 'on' if last[3] == '1' else 'off', 'start': last[0]})
    return out


def defect_of(rules, row):
    day = row['end'][:10]
    for r in rules:
        if r['arch'] != row['arch'] or r['app'] != row['app'] or not (r['from'] <= day <= r['to']):
            continue
        if r.get('batch') and r['batch'] != row.get('batch'):
            continue
        if r.get('stats') and r['stats'] != row.get('stats'):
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
    row = {'app': name, 'stats': 'on' if meta.get('bpf_stats') else 'off', 'per_call': None, 'ebpf_ns': None,
           'native_ns': None, 'ebpf_programs': '', 'native_programs': '', 'throughput': None}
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
        self.cache, self.commit_cache = {}, {}
        self.lock = threading.Lock()
        self.rows, self.refs, self.live, self.changes, self.scanned = [], {}, [], [], 0.0
        self.ref0529 = None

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
        hit = self.cache.get(meta_path)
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
                if row and arch == 'x86':
                    info = where.get(run)
                    end = iso(meta.get('completed_at') or meta.get('last_updated_at'))
                    row.update(arch='x86', run=run, batch=info[0] if info else 'corpus-' + end[:10],
                               start=iso(meta.get('started_at')), end=end)
                elif row:
                    info = where.get(batch + '/' + run)
                    row = dict(row, arch='arm64', run=batch + '/' + host + '/' + run, batch=batch,
                               start=info[1], end=info[2]) if info else None
        except Exception as exc:  # a run still being written; picked up on the next scan
            print('skip %s: %s' % (meta_path, exc), file=sys.stderr)
            return None
        self.cache[meta_path] = (mtime, row)
        return row

    def reference_0529(self, rules):
        refs = {}
        for key, spec in NE.CORPUS.items():
            app = APP_BY_PATH.get(spec.get('app', ''), key)
            for stats, field in (('on', 'stats_on'), ('off', 'stats_off')):
                if not spec.get(field):
                    continue
                run_dir = os.path.join(ROOT, spec[field])
                try:
                    r = app_row(run_dir, json.load(open(os.path.join(run_dir, 'metadata.json'))))
                except Exception:
                    r = None
                if r:
                    r.update(arch='x86', batch='05-29 table', run=spec[field].split('/')[-1], start='2026-05-29T00:00:00',
                             end='2026-05-29T00:00:00')
                    r['defect'] = defect_of(rules, r)
                    refs[('x86', app, stats, '05-29')] = r
        return refs

    def commits(self, a, b):
        key = (a, b)
        if key not in self.commit_cache:
            try:
                out = subprocess.run(['git', '-C', ROOT, 'log', '--no-merges', '--format=%h %s', '%s..%s' % (a, b), '--'] + CODE_PATHS,
                                     capture_output=True, text=True, timeout=60).stdout.splitlines()
            except Exception:
                out = []
            self.commit_cache[key] = out
        return self.commit_cache[key]

    def explain(self, causes, batches, prev, cur):
        day = cur['end'][:10]
        best, score = None, -1
        for c in causes:
            if c['arch'] not in ('*', cur['arch']) or c['app'] not in ('*', cur['app']):
                continue
            if c['batch'] and c['batch'] != cur['batch']:
                continue
            if (c['from'] and day < c['from']) or (c['to'] and day > c['to']):
                continue
            s = (4 if c['batch'] else 0) + (2 if c['app'] != '*' else 0) + (1 if c['from'] or c['to'] else 0)
            if s > score:
                best, score = c, s
        bp, bc = batches.get((prev['arch'], prev['batch'])), batches.get((cur['arch'], cur['batch']))
        image = ''
        commits = []
        if bp and bc and bp['image'] != bc['image']:
            image = '%s → %s' % (bp['image'] or '?', bc['image'] or '?')
            if bp['source'] and bc['source']:
                commits = self.commits(bp['source'], bc['source'])
        if best:  # a written cause that still says 待 (to be written / checked / found) counts as open
            return best['cause'], best['receipt'], image, commits, 'open' if '待' in best['cause'] else 'written'
        if prev['batch'] == cur['batch']:
            return '同一批次里重跑的一段：两次之间的差是运行间的波动。', '', image, commits, 'auto'
        if bp and bc and bp['image'] and bp['image'] == bc['image']:
            return '同一镜像：两次之间的差是运行间的波动。', '', image, commits, 'auto'
        return '原因待写（批次 %s → %s）。' % (prev['batch'], cur['batch']), '', image, commits, 'open'

    def scan(self):
        where = batches_from_logs()
        rules = table('defects.tsv')
        causes = table('causes.tsv')
        batches = {(b['arch'], b['batch']): b for b in table('batches.tsv')}
        rows = []
        for arch, batch, host, meta in self.candidates():
            r = self.row(arch, batch, host, meta, where)
            if r:
                r = dict(r)
                r['defect'] = defect_of(rules, r)
                rows.append(r)
        rows.sort(key=lambda r: (r['end'], r['arch'], r['app']))
        if self.ref0529 is None:
            self.ref0529 = self.reference_0529(rules)
        refs = dict(self.ref0529)
        for r in rows:  # the last run at each point; a defect reason travels with it
            refs[(r['arch'], r['app'], r['stats'], 'latest')] = r
            if r['end'] < REF_1127:
                refs[(r['arch'], r['app'], r['stats'], '11-27')] = r
        changes = []
        last = {}
        for r in rows:
            k = (r['arch'], r['app'], r['stats'])
            p = last.get(k)
            last[k] = r
            if not p:
                continue
            cause, receipt, image, commits, kind = self.explain(causes, batches, p, r)
            changes.append({'prev': p, 'cur': r, 'cause': cause, 'receipt': receipt, 'image': image, 'commits': commits, 'kind': kind})
        live = running()
        with self.lock:
            self.rows, self.refs, self.live, self.changes, self.scanned = rows, refs, live, changes, time.time()
            self.batches = batches

    # ------------------------------------------------------------------ output
    COLS = ['arch', 'batch', 'run', 'app', 'stats', 'start', 'end', 'ebpf_ns', 'native_ns', 'per_call',
            'ebpf_programs', 'native_programs', 'throughput', 'defect']

    def tsv(self):
        with self.lock:
            rows = list(self.rows)
        out = ['\t'.join(self.COLS)]
        for r in rows:
            vals = []
            for c in self.COLS:
                v = r.get(c)
                vals.append('' if v is None else ('%.3f' % v if c in ('per_call', 'throughput') else '%.1f' % v) if isinstance(v, float) else str(v))
            out.append('\t'.join(vals))
        return '\n'.join(out) + '\n'

    def html(self):
        with self.lock:
            return render(self.rows, self.refs, self.live, self.changes, self.scanned, getattr(self, 'batches', {}))


# ---------------------------------------------------------------------- page
CSS = """
:root{--bg:#f6f7f9;--panel:#ffffff;--fg:#17202b;--muted:#5b6675;--line:#dde2e8;--grid:#e8ecf0;--good:#1f7a4d;--warn:#a56300;--bad:#b42335;
--accent:#2f5d9f;--chip:#eef2f7;--c1:#2f6fd0;--c2:#2e8b57;--c3:#d9822b;--c4:#c23b4e;--c5:#8150b8;--c6:#3a96a8;
--display:"IBM Plex Sans",system-ui,sans-serif;--body:"IBM Plex Sans",system-ui,sans-serif;--mono:"IBM Plex Mono",ui-monospace,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#11161d;--panel:#18202a;--fg:#e4e9ef;--muted:#9aa6b4;--line:#2b3542;--grid:#232c37;
--good:#4cc38a;--warn:#e0a03a;--bad:#f06c7c;--accent:#7aa7ec;--chip:#222c38;--c1:#6ea2f0;--c2:#5cc28a;--c3:#f0a35a;--c4:#f07a8a;--c5:#b28ae6;--c6:#62c3d4;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#11161d;--panel:#18202a;--fg:#e4e9ef;--muted:#9aa6b4;--line:#2b3542;--grid:#232c37;
--good:#4cc38a;--warn:#e0a03a;--bad:#f06c7c;--accent:#7aa7ec;--chip:#222c38;--c1:#6ea2f0;--c2:#5cc28a;--c3:#f0a35a;--c4:#f07a8a;--c5:#b28ae6;--c6:#62c3d4;color-scheme:dark}
body{background:var(--bg);color:var(--fg);font-family:var(--body);font-size:14px;line-height:1.5}
.wrap{max-width:1280px;margin:0 auto;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:20px 48px;display:grid;gap:22px}
h1{font-family:var(--display);font-size:24px;margin:0;text-wrap:balance}
h2{font-family:var(--display);font-size:17px;margin:0 0 8px;text-wrap:balance}
.meta{color:var(--muted);display:flex;flex-wrap:wrap;gap:6px 16px}
.chip{display:inline-block;background:var(--chip);border-radius:999px;padding:1px 9px;font-size:12px;white-space:nowrap}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:14px;min-width:0}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
th,td{border-bottom:1px solid var(--line);padding:5px 8px;text-align:left;vertical-align:top}
th{font-size:12px;color:var(--muted);font-weight:600;white-space:nowrap;position:sticky;top:0;background:var(--panel)}
td.n{text-align:right;white-space:nowrap;font-family:var(--mono);font-size:13px}
.good{color:var(--good)}.warn{color:var(--warn)}.bad{color:var(--bad)}.muted{color:var(--muted)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}
.mini h3{font-size:13px;margin:0 0 4px;font-weight:600;display:flex;justify-content:space-between;gap:8px}
svg text{fill:var(--muted);font-size:10px;font-family:var(--mono)}
details summary{cursor:pointer;color:var(--accent)}
.open{background:color-mix(in srgb,var(--warn) 12%,transparent)}
.cause{min-width:280px}
code{font-family:var(--mono);font-size:12px}
"""


def fmt(v, d=3, unit=''):
    return '' if v is None else ('%.*f%s' % (d, v, unit))


def cls_ratio(v):
    if v is None:
        return ''
    return 'good' if v >= 1.2 else ('warn' if v >= 1.0 else 'bad')


def pct(a, b):
    if a is None or b is None or not a:
        return None
    return (b / a - 1) * 100


def pct_cell(v, higher_good=True):
    if v is None:
        return '<td class="n"></td>'
    good = (v >= 0) if higher_good else (v <= 0)
    return '<td class="n %s">%+.1f%%</td>' % ('good' if good else 'bad', v)


def mini_chart(points, since):
    """points: list of (epoch s, value, defect). Inline SVG with 1.0 and 1.2 guide lines."""
    W, H, L, R, T, B = 300, 120, 34, 8, 8, 18
    pts = [p for p in points if p[0] >= since]
    t1 = time.time()
    vals = [p[1] for p in pts if p[1] is not None] + [1.0, 1.2]
    lo, hi = min(vals), max(vals)
    lo, hi = min(lo, 0.9), max(hi, 1.3)
    pad = (hi - lo) * 0.08
    lo, hi = max(0, lo - pad), hi + pad
    X = lambda t: L + (t - since) / max(1, t1 - since) * (W - L - R)
    Y = lambda v: T + (hi - v) / (hi - lo) * (H - T - B)
    s = ['<svg viewBox="0 0 %d %d" width="100%%" role="img" aria-label="per call over time">' % (W, H)]
    for g in (1.0, 1.2):
        s.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="var(--line)" stroke-dasharray="3 3"/>' % (L, W - R, Y(g), Y(g)))
        s.append('<text x="%d" y="%.1f" text-anchor="end">%.1f</text>' % (L - 4, Y(g) + 3, g))
    for frac in (0, 0.5, 1):
        t = since + frac * (t1 - since)
        s.append('<text x="%.1f" y="%d" text-anchor="%s">%s</text>' % (X(t), H - 4, 'start' if frac == 0 else ('end' if frac == 1 else 'middle'),
                                                                         dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime('%m-%d')))
    good = [p for p in pts if p[1] is not None and not p[2]]
    if len(good) > 1:
        s.append('<polyline fill="none" stroke="var(--accent)" stroke-width="1.6" points="%s"/>' % ' '.join('%.1f,%.1f' % (X(t), Y(v)) for t, v, d in good))
    for t, v, d in pts:
        if v is None:
            continue
        if d:
            s.append('<circle cx="%.1f" cy="%.1f" r="3" fill="var(--panel)" stroke="var(--muted)"><title>缺陷窗口：%.3f</title></circle>' % (X(t), Y(v), v))
        else:
            s.append('<circle cx="%.1f" cy="%.1f" r="3" fill="var(--accent)"><title>%s %.3f</title></circle>' % (
                X(t), Y(v), dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime('%m-%d %H:%M'), v))
    if good:
        t, v, _ = good[-1]
        s.append('<circle cx="%.1f" cy="%.1f" r="4.5" fill="none" stroke="var(--fg)"/>' % (X(t), Y(v)))
    s.append('</svg>')
    return ''.join(s)


def epoch(s):
    return dt.datetime.strptime(s, '%Y-%m-%dT%H:%M:%S').replace(tzinfo=dt.timezone.utc).timestamp()


def render(rows, refs, live, changes, scanned, batches):
    e = html.escape
    now = dt.datetime.fromtimestamp(scanned or time.time(), dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    n_on = sum(1 for r in rows if r['stats'] == 'on'); n_off = len(rows) - n_on
    open_n = sum(1 for c in changes if c['kind'] == 'open')
    out = ['<title>kprog 性能看板</title><meta name="claude:viewport-fit-sides" content="cover">',
           '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;600&display=swap">',
           '<style>%s</style><div class="wrap">' % CSS]
    out.append('<header><h1>kprog 性能看板</h1><div class="meta"><span>更新于 %s</span><span>完整计时 %d 次（stats 开 %d、关 %d）</span>'
               '<span>变化 %d 处，原因待写或待查 %d 处（黄底）</span></div></header>' % (now, len(rows), n_on, n_off, len(changes), open_n))
    if live:
        out.append('<div class="panel"><h2>正在跑</h2>' + ' '.join(
            '<span class="chip">%s %s stats %s · %s · 自 %s</span>' % (e(s['arch']), e(s['app']), e(s['stats']), e(s['batch']), e(s['start'][11:16] + 'Z'))
            for s in live) + '</div>')
    out.append('<div class="panel"><p class="muted" style="margin:0">每次调用 = eBPF 一段的总 ns ÷ 总运行次数，再除以原生一段的同一个数（05-29 解析器，只算运行 ≥100 次的程序）；大于 1 表示原生更快，目标 1.2 以上。'
               '吞吐比 = 原生样本中位 ÷ eBPF 样本中位（stats 关）。收录冻结入口默认设置（3 × 180 秒）的每一次计时：x86 来自 corpus/results，arm64 来自 Spark 跑完拷回的记录。'
               '11-27 = 11-28 之前最后一次。缺陷窗口里的点画成空心圈。</p></div>')
    # summary
    out.append('<section class="panel"><h2>现在、11-27、05-29（每次调用）</h2><div class="scroll"><table><thead><tr>'
               '<th>架构</th><th>应用</th><th>最新</th><th>结束（UTC）</th><th>批次</th><th>原生 ns</th><th>eBPF ns</th><th>对上一次</th>'
               '<th>11-27</th><th>11-27 原生 ns</th><th>每次调用对 11-27</th><th>原生 ns 对 11-27</th><th>05-29</th><th>吞吐比 最新 / 11-27</th><th>标注</th></tr></thead><tbody>')
    prev_of = {}
    for c in changes:
        prev_of[(c['cur']['arch'], c['cur']['app'], c['cur']['stats'], c['cur']['run'])] = c['prev']
    for arch in ('x86', 'arm64'):
        for app in APP_ORDER:
            lt, d7, d5 = (refs.get((arch, app, 'on', k)) for k in ('latest', '11-27', '05-29'))
            lto, d7o = refs.get((arch, app, 'off', 'latest')), refs.get((arch, app, 'off', '11-27'))
            if not lt:
                continue
            p = prev_of.get((arch, app, 'on', lt['run']))
            notes = '; '.join('%s：%s' % (n, r['defect']) for n, r in (('最新', lt), ('11-27', d7), ('05-29', d5)) if r and r.get('defect'))
            out.append('<tr><td>%s</td><td>%s</td><td class="n %s">%s</td><td class="n">%s</td><td>%s</td><td class="n">%s</td><td class="n">%s</td>%s'
                       '<td class="n %s">%s</td><td class="n">%s</td>%s%s<td class="n %s">%s</td><td class="n">%s / %s</td><td class="muted">%s</td></tr>' % (
                           arch, app, cls_ratio(lt['per_call']), fmt(lt['per_call']), lt['end'][5:16].replace('T', ' '), e(lt['batch']),
                           fmt(lt['native_ns'], 1), fmt(lt['ebpf_ns'], 1), pct_cell(pct(p['per_call'], lt['per_call']) if p else None),
                           cls_ratio(d7['per_call']) if d7 else '', fmt(d7['per_call']) if d7 else '', fmt(d7['native_ns'], 1) if d7 else '',
                           pct_cell(pct(d7['per_call'], lt['per_call']) if d7 else None), pct_cell(pct(d7['native_ns'], lt['native_ns']) if d7 else None, False),
                           cls_ratio(d5['per_call']) if d5 else '', fmt(d5['per_call']) if d5 else '', fmt(lto['throughput']) if lto else '',
                           fmt(d7o['throughput']) if d7o else '', e(notes)))
    out.append('</tbody></table></div></section>')
    # charts
    since = time.time() - 21 * 86400
    for arch in ('x86', 'arm64'):
        out.append('<section><h2>%s 每次调用随时间（最近 21 天，每点一次完整计时）</h2><div class="grid">' % arch)
        for app in APP_ORDER:
            pts = [(epoch(r['end']), r['per_call'], bool(r['defect'])) for r in rows if r['arch'] == arch and r['app'] == app and r['stats'] == 'on']
            lt = refs.get((arch, app, 'on', 'latest'))
            out.append('<div class="panel mini"><h3><span>%s</span><span class="%s">%s</span></h3>%s</div>' % (
                app, cls_ratio(lt['per_call']) if lt else '', fmt(lt['per_call']) if lt else '', mini_chart(pts, since)))
        out.append('</div></section>')
    # changes
    out.append('<section class="panel"><h2>每一次变化和原因（新的在上）</h2><div class="scroll"><table><thead><tr><th>结束（UTC）</th><th>架构</th><th>应用</th><th>stats</th>'
               '<th>批次</th><th>上一次 → 这一次</th><th>变化</th><th>原生 ns</th><th>eBPF ns</th><th class="cause">原因</th></tr></thead><tbody>')
    for c in reversed(changes):
        p, r = c['prev'], c['cur']
        key = 'per_call' if r['stats'] == 'on' else 'throughput'
        commits = ''
        if c['commits']:
            commits = '<details><summary>两版源码之间的代码提交 %d 个</summary><code>%s</code></details>' % (
                len(c['commits']), '<br>'.join(e(x) for x in c['commits'][:80]) + ('<br>…' if len(c['commits']) > 80 else ''))
        image = '<div class="muted">镜像 %s</div>' % e(c['image']) if c['image'] else ''
        receipt = '<div class="muted">依据：%s</div>' % e(c['receipt']) if c['receipt'] else ''
        defect = '<div class="muted">缺陷标注：%s</div>' % e(r['defect']) if r['defect'] else ''
        out.append('<tr class="%s"><td class="n">%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s → %s</td><td class="n">%s → <span class="%s">%s</span></td>%s'
                   '<td class="n">%s → %s</td><td class="n">%s → %s</td><td class="cause">%s%s%s%s%s</td></tr>' % (
                       'open' if c['kind'] == 'open' else '', r['end'][5:16].replace('T', ' '), r['arch'], r['app'], r['stats'], e(p['batch']), e(r['batch']),
                       fmt(p[key]), cls_ratio(r[key]), fmt(r[key]), pct_cell(pct(p[key], r[key])), fmt(p['native_ns'], 1), fmt(r['native_ns'], 1),
                       fmt(p['ebpf_ns'], 1), fmt(r['ebpf_ns'], 1), e(c['cause']), receipt, image, defect, commits))
    out.append('</tbody></table></div></section>')
    # batches
    if batches:
        out.append('<section class="panel"><h2>计时批次</h2><div class="scroll"><table><thead><tr><th>架构</th><th>批次</th><th>镜像</th><th>源码</th><th>说明</th></tr></thead><tbody>')
        for (arch, b), v in sorted(batches.items(), key=lambda kv: (kv[0][0], kv[0][1])):
            out.append('<tr><td>%s</td><td>%s</td><td><code>%s</code></td><td><code>%s</code></td><td>%s</td></tr>' % (
                e(arch), e(b), e(v['image']), e(v['source']), e(v['note'])))
        out.append('</tbody></table></div></section>')
    # all runs
    out.append('<section class="panel"><details><summary>全部完整计时（%d 次）</summary><div class="scroll"><table><thead><tr><th>结束（UTC）</th><th>架构</th><th>应用</th><th>stats</th><th>批次</th>'
               '<th>每次调用</th><th>原生 ns</th><th>eBPF ns</th><th>吞吐比</th><th>缺陷标注</th><th>运行目录</th></tr></thead><tbody>' % len(rows))
    for r in reversed(rows):
        out.append('<tr><td class="n">%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td class="n %s">%s</td><td class="n">%s</td><td class="n">%s</td><td class="n">%s</td><td class="muted">%s</td><td><code>%s</code></td></tr>' % (
            r['end'][:16].replace('T', ' '), r['arch'], r['app'], r['stats'], e(r['batch']), cls_ratio(r['per_call']), fmt(r['per_call']),
            fmt(r['native_ns'], 1), fmt(r['ebpf_ns'], 1), fmt(r['throughput']), e(r['defect']), e(r['run'])))
    out.append('</tbody></table></div></details></section>')
    out.append('<footer class="muted">脚本 tools/perf-track/perf_track.py（bpf-benchmark），原因表 causes.tsv、批次表 batches.tsv、缺陷表 defects.tsv。</footer></div>')
    return '\n'.join(out)


def serve(port, interval, outdir):
    tracker = Tracker()

    def refresh():
        tracker.scan()
        if outdir:
            for name, body in (('index.html', tracker.html()), ('runs.tsv', tracker.tsv())):
                tmp = os.path.join(outdir, name + '.tmp')
                open(tmp, 'w', encoding='utf-8').write(body)
                os.replace(tmp, os.path.join(outdir, name))

    refresh()

    def loop():
        while True:
            time.sleep(interval)
            try:
                refresh()
            except Exception as exc:
                print('scan failed: %s' % exc, file=sys.stderr)

    threading.Thread(target=loop, daemon=True).start()

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            path = self.path.partition('?')[0]
            if path in ('/', '/index.html'):
                body = ('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
                        + tracker.html()).encode()
                ctype = 'text/html; charset=utf-8'
            elif path == '/runs.tsv':
                body, ctype = tracker.tsv().encode(), 'text/tab-separated-values; charset=utf-8'
            else:
                self.send_response(404); self.end_headers(); return
            self.send_response(200)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    http.server.ThreadingHTTPServer(('0.0.0.0', port), Handler).serve_forever()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['tsv', 'html', 'serve'])
    ap.add_argument('--port', type=int, default=9814)
    ap.add_argument('--interval', type=int, default=60)
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    if a.mode == 'serve':
        serve(a.port, a.interval, a.out)
    t = Tracker(); t.scan()
    sys.stdout.write(t.tsv() if a.mode == 'tsv' else t.html())


if __name__ == '__main__':
    main()
