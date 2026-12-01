#!/usr/bin/env python3 -I
"""Build ledger.tsv (one row per run) and ledger-apps.tsv (one row per run, app, stats) from the recorded sources.
Run from /workspaces/repository:  python3 -I kprog/results/run-ledger-20261201/build_ledger.py
Nothing is filtered: every corpus/results metadata.json of any status gets a row; conditions are written next to the row."""
import csv, glob, json, os, re, collections

ROOT = '/workspaces/repository'
OUT = os.path.join(ROOT, 'kprog/results/run-ledger-20261201')
DASH = '/workspaces/.agent-state/kprog-lanes/dashboard/runs.tsv'
ALL = os.path.join(ROOT, 'kprog/results/timing-history-20261127/all-runs.tsv')
COLLECT = os.path.join(ROOT, 'kprog/results/arm64-timing-audit-20261201/collect.tsv')
BATCHES = os.path.join(ROOT, 'tools/perf-track/batches.tsv')
DEFECTS = os.path.join(ROOT, 'tools/perf-track/defects.tsv')
APP = {'bcc/set': 'BCC', 'cilium/agent': 'Cilium', 'katran': 'Katran', 'otelcol-ebpf-profiler/profiling': 'OTel',
       'tetragon/observer': 'Tetragon', 'tracee/monitor': 'Tracee'}


def rows(path):
    with open(path) as f:
        lines = [l for l in f if not l.startswith('#')]
    return list(csv.DictReader(lines, delimiter='\t'))


def clean(s):
    return re.sub(r'\s+', ' ', str(s or '')).strip()


batches = {(b['arch'], b['batch']): b for b in rows(BATCHES)}
dash = {}
for r in rows(DASH):
    dash[(r['run'].split('/')[-1], r['app'], r['stats'])] = r
dash_run = collections.defaultdict(list)
for k, r in dash.items():
    dash_run[k[0]].append(r)
collect = rows(COLLECT)
collect_run = {c['run_dir']: c for c in collect}

# ---- per run x app x stats
apps = {}
def put(run, app, stats, **kw):
    d = apps.setdefault((run, app, stats), {'run': run, 'app': app, 'stats': stats})
    for k, v in kw.items():
        if v not in (None, ''):
            d.setdefault(k, v)
for r in rows(ALL):
    put(r['run'], r['app'], 'on', per_call=r['ratio'], ebpf_ns=r['ebpf_ns'], native_ns=r['native_ns'],
        ebpf_active=r['ebpf_active'], native_active=r['native_active'], samples=r['samples'], seconds=r['seconds'], source='timing-history-20261127/all-runs.tsv')
for (run, app, stats), r in dash.items():
    put(run, app, stats, per_call=r['per_call'], ebpf_ns=r['ebpf_ns'], native_ns=r['native_ns'], throughput=r['throughput'],
        ebpf_active=r['ebpf_programs'], native_active=r['native_programs'], condition=r['defect'], batch=r['batch'], source='dashboard/runs.tsv')
for c in collect:
    a = APP[c['app']]
    put(c['run_dir'], a, c['stats'], per_call=c['per_call'], ebpf_ns=c['ebpf_ns'], native_ns=c['native_ns'], throughput=c['thr_median'],
        status=c['status'], spark_run='run' + c['run'], host=c['host'], source='arm64-timing-audit-20261201/collect.tsv')

# ---- one row per corpus/results run
RUNTYPE = {'x86_kvm_corpus': ('x86', 'KVM'), 'x86_docker_corpus': ('x86', 'docker'), 'arm64_qemu_corpus': ('arm64', 'QEMU'),
           'aws_arm64_corpus': ('arm64', 'AWS'), 'aws_x86_corpus': ('x86', 'AWS')}
L = []
for meta in sorted(glob.glob(os.path.join(ROOT, 'corpus/results/*/metadata.json'))):
    run = os.path.basename(os.path.dirname(meta))
    try:
        j = json.load(open(meta))
    except Exception as e:
        L.append(dict(run=run, arch='', env='', completeness='metadata.json unreadable: %s' % e, location='corpus/results/' + run))
        continue
    rt = j.get('run_type') or ''
    arch, env = RUNTYPE.get(rt, ('', rt or 'not recorded'))
    st = j.get('status')
    end = j.get('completed_at') or j.get('last_updated_at') or ''
    if st in ('completed', 'complete'):
        comp = 'complete'
    elif st == 'error':
        comp = 'error: ' + clean(j.get('error_message'))[:160]
    elif st == 'running':
        comp = 'record still says running (no completed_at; launcher stopped, killed or lost; last update %s)' % end
    else:
        comp = 'status %s' % st
    dr = [r for r in dash_run.get(run, [])]
    batch = dr[0]['batch'] if dr else ''
    b = batches.get((dr[0]['arch'], batch)) if dr else None
    ident = ('image %s / source %s' % (b['image'], b['source'])) if b else ''
    cond = []
    if b:
        cond.append('batch %s: %s' % (batch, clean(b['note'])))
    cond += sorted({clean(r['defect']) for r in dr if r['defect']})
    sp = collect_run.get(run)
    if sp:
        cond.append('Spark run %s on %s' % (sp['run'], sp['host']))
        env = 'Spark (QEMU guest)'
    ap = sorted({k[1] for k in apps if k[0] == run})
    L.append(dict(run=run, arch=arch, env=env, started=j.get('started_at', ''), ended=end, ident=ident, apps=','.join(ap),
                  samples=j.get('samples', ''), seconds=j.get('workload_seconds', ''),
                  stats={True: 'on', False: 'off', None: 'not recorded'}[j.get('bpf_stats')], completeness=comp,
                  conditions='; '.join(cond), location='corpus/results/' + run))

# per-call / throughput packed per run
pack = collections.defaultdict(list)
for (run, app, stats), d in sorted(apps.items()):
    s = '%s[%s]' % (app, stats)
    if d.get('per_call'):
        s += ' per-call %s' % d['per_call']
    if d.get('throughput'):
        s += ' thr %s' % d['throughput']
    pack[run].append(s)
for r in L:
    r['numbers'] = '; '.join(pack.get(r['run'], []))

# ---- Spark runs 5-15 and the checks, written from the hourly reports and the run notes
M = []
def m(**kw):
    M.append(kw)
SP = 'raw: /workspaces/kprog-raw/arm64-spark-run%s/ ; notes kprog/results/%s ; per-app numbers kprog/results/arm64-timing-audit-20261201/collect.tsv'
m(run='spark-run5', arch='arm64', env='Spark', started='2026-11-23T08:12Z', ended='2026-11-23T10:44Z', ident='code dcf4a1aef; Image 4888c1c4', apps='all six', samples='3x180s', stats='off then on', completeness='complete', conditions='DeepSeek paused 08:12-10:56Z; guest 4 vCPU / 8 GiB; CPUs 15-19; Tracee native read task_struct at offsets the eBPF program does not use (defects.tsv, arm64-spark-run9)', location=SP % ('5', 'arm64-spark-run5-20261123'))
m(run='spark-run6', arch='arm64', env='Spark', started='2026-11-23T19:43Z', ended='2026-11-24', ident='30e401e37 (batches note); Image not stated', apps='all six (OTel and Tracee rows as in collect.tsv)', samples='3x180s', stats='off then on', completeness='complete', conditions='DeepSeek paused 11-23 19:40Z to 11-24 03:3xZ; Tracee offset condition as run 5', location=SP % ('6', 'arm64-spark-run6-20261124'))
m(run='spark-run7', arch='arm64', env='Spark', started='2026-11-24T03:44Z', ended='2026-11-24T05:24Z', ident='same procedure as run 6', apps='BCC, Cilium, Tetragon, Katran (no OTel or Tracee row)', samples='3x180s', stats='off then on', completeness='partial: OTel and Tracee have no window in collect.tsv', conditions='DeepSeek paused 03:44-05:2xZ', location=SP % ('7', 'arm64-spark-run7-20261124'))
m(run='spark-run8', arch='arm64', env='Spark', started='2026-11-26T15:34Z', ended='2026-11-26T18:06Z', ident='root 7a11cb60285a; Image eb774da0', apps='all six', samples='3x180s', stats='off then on', completeness='complete', conditions='DeepSeek paused 15:23-18:1xZ; Tracee offset condition as run 5', location=SP % ('8', 'arm64-spark-run8-20261126'))
m(run='spark-run9', arch='arm64', env='Spark', started='2026-11-29T01:19Z', ended='2026-11-29T03:58Z', ident='root 43f4b317480f; Image eb774da0', apps='all six', samples='3x180s', stats='off then on', completeness='complete', conditions='DeepSeek serving on both Sparks; Cilium local-callee lookups not bound (fixed d573e0f07, 976e15e94 before run 10)', location=SP % ('9', 'arm64-spark-run9-20261129'))
m(run='spark-run10', arch='arm64', env='Spark', started='2026-11-29T07:18Z', ended='2026-11-29T09:48Z', ident='root f4324f7fb6b4; Image eb774da0', apps='OTel, BCC, Cilium, Tracee, Katran (no Tetragon row)', samples='3x180s', stats='off then on', completeness='partial: Tetragon has no window in collect.tsv', conditions='DeepSeek serving', location=SP % ('10', 'arm64-spark-run10-20261129'))
m(run='spark-run11', arch='arm64', env='Spark', started='2026-11-29T10:18Z', ended='2026-11-29T12:57Z', ident='root 83f826c39859; Image eb774da0', apps='all six', samples='3x180s', stats='off then on', completeness='complete', conditions='DeepSeek serving', location=SP % ('11', 'arm64-spark-run11-20261129'))
m(run='spark-run12', arch='arm64', env='Spark', started='2026-11-30T23:25Z', ended='stopped by the coordinator (stop line in progress.log; hourly 20261201T040000Z and 20261201T043000Z)', ident='not recorded in the sources read', apps='not recorded', samples='3x180s', stats='not recorded', completeness='stopped by the coordinator before any window finished; the timing containers on both Sparks were deleted and no result of it was retained', conditions='', location='no result retained (hourly 20261201T043000Z)')
m(run='spark-run13', arch='arm64', env='Spark', started='2026-11-30T20:31Z', ended='2026-12-01T04:47Z (stopped by the coordinator)', ident='root 67ca19e0c308 (P of runs 9-11); Image 0977c4b2', apps='spark-9773: OTel, BCC, Cilium; spark-d5fe: Tetragon, Tracee, Katran', samples='3x180s', stats='off then on', completeness='partial: stopped 04:47Z by the coordinator to change the root; windows listed in collect.tsv (stats off: OTel, BCC, Tetragon, Tracee, Katran ok, Cilium error; stats on: OTel, BCC ok, Cilium error; Tetragon stats on was running)', conditions='DeepSeek serving; Tetragon stats-off post set incomplete (287 baseline vs 85 post programs, load windows in arm64-perf-analysis-20261130/run13-load-windows.tsv); Cilium lifecycle timeout 1800 s (stats off) and endpoint generation timeout (stats on); BCC stats-off baseline sockfd rate 140k ops/s against 245k in run 11 (bcc-cause-followup.md)', location='raw: /workspaces/kprog-raw/arm64-spark-run13/{spark-9773,spark-d5fe}/ ; kprog/results/arm64-perf-analysis-20261130/')
m(run='spark-run14', arch='arm64', env='Spark', started='2026-12-01T01:00Z', ended='2026-12-01T04:16Z (stopped by the coordinator)', ident='root e91d57c92f0b (LSE, C1, C4); Image 0977c4b2', apps='spark-9773: OTel, BCC, Cilium', samples='3x180s', stats='off then on', completeness='partial: stats-off windows of OTel and BCC ok, Cilium stats off error (collect.tsv); OTel stats on was running at the stop; stopped because DeepSeek head failed to start beside the 8 GiB guest from 03:33Z', conditions='DeepSeek serving on the same Spark; BCC stats-off baseline rate low as in run 13', location='raw: /workspaces/kprog-raw/arm64-spark-run14/spark-9773/')
m(run='spark-run15', arch='arm64', env='Spark', started='2026-12-01T17:23Z', ended='2026-12-01T17:31Z (stopped by the coordinator)', ident='root 4th (runtime image 17e7664abd7c, loader 1b54fef9, service 765e96c1, native-link 5bfe7334, Image 0977c4b2), carries ae00f2eaa9 (LD to ST rewrite)', apps='six, breadth first (spark-d5fe, container kprog-arm64-timing-run15)', samples='3x180s', stats='off then on', completeness='stopped 17:31Z by the coordinator: the root carries ae00f2eaa9, which the coordinator decided to remove; no window finished', conditions='DeepSeek running on the same machine', location='container kprog-arm64-timing-run15 on spark-d5fe (/home/yunwei37/kprog-arm64/root); not copied to /workspaces yet')
CH = 'verification: '
m(run='arm64-check4', arch='arm64', env='Spark', started='2026-11-30', ended='', ident='not recorded here', apps='six', samples='1x10s check', stats='', completeness='complete: 106 of 344 passed (hourly 2026-11-30/12-01 reports)', conditions='', location='kprog/results/ (verification directories of 11-30)')
m(run='arm64-check5', arch='arm64', env='Spark', started='2026-12-01T04:52Z', ended='2026-12-01T04:58:56Z (stopped by the coordinator)', ident='second root; B cache', apps='six', samples='check', stats='', completeness='stopped: cache artifact path fell through the symlink (fixed da3a0a1abc)', conditions='', location='/workspaces/kprog-raw/arm64-spark-check5c ; hourly 20261201T053000Z')
m(run='arm64-check5b', arch='arm64', env='Spark', started='2026-12-01T05:41:56Z', ended='2026-12-01T05:46:07Z (stopped by the Spark task)', ident='second root', apps='Tetragon first app', samples='check', stats='', completeness='stopped at the first app: native_lab reloc has unknown kind 2 (fixed 8537342245)', conditions='', location='hourly 20261201T063000Z')
m(run='arm64-check5c', arch='arm64', env='Spark', started='2026-12-01T06:11:30Z', ended='2026-12-01T06:53:29Z (stopped by the coordinator)', ident='third root (image 5f49e4e13539, native-link fd73c3c4)', apps='Tetragon window 42 min', samples='check', stats='', completeness='stopped in the Tetragon window (still running); superseded by the fourth root', conditions='B cache 14 entries and growing', location='/workspaces/kprog-raw/arm64-spark-check5c')
m(run='arm64-check6', arch='arm64', env='Spark', started='2026-12-01T06:55Z', ended='2026-12-01T16:10Z', ident='fourth root (21da8d0ca6, image 17e7664abd7c, loader 1b54fef9, service 765e96c1, native-link 5bfe7334, kernel 0977c4b2)', apps='six', samples='check', stats='', completeness='complete: 138 of 347 passed (Tetragon 49/114, Tracee 53/169, Katran 1/1, Cilium 10/27, BCC 22/23, OTel 3/13); 209 refused (B side 189, P side 19, 1 open)', conditions='root carries ae00f2eaa9; Tracee spent 6.4 h generating B in the guest', location='kprog/results/arm64-check6-20261201 ; run directories under corpus/results ; commit c962796fde')
m(run='x86verify', arch='x86', env='KVM', started='2026-12-01T03:5xZ', ended='2026-12-01 (task end, hourly 20261201T093000Z)', ident='images f7aca9da8481 (rebuilt after the B cache path problem), 5c294ebf54af, 8e01cab36c4c; commits 23428452e5, bfbe5b3373, cfa76efb0b, f6f76e375c', apps='Tetragon, Tracee, Katran, BCC', samples='check', stats='', completeness='complete as a task; results: Tetragon 37 of 37 refused, BCC 17 of 25 refused then 18/25 and 19/25 passed after generator rules, Tracee 15 conclusions with 2 passed', conditions='the first Tetragon run on image f7aca9da8481 hit the B cache path problem (fixed da3a0a1abc); its conclusions stay in the record with that condition', location='kprog/results/x86-verify-20261201 ; check logs of x86verify2 were in /var/tmp/kprog-tmp (lost, see lost-data.tsv)')
m(run='x86full', arch='x86', env='KVM', started='2026-12-01T11:52Z', ended='2026-12-01T13:18Z (five apps done; OTel then running)', ident='current master image at that time', apps='Tetragon, Cilium, Katran, BCC, OTel', samples='check', stats='', completeness='ended with the 13:36Z OOM restart (rc 137, task ended): Tetragon, Cilium, Katran, BCC rc 0 at 13:03-13:18Z, OTel was running', conditions='co-running prefill run_units.py was resumed 13:20-13:30Z (see 13:36Z incident); x86full2 reran', location='logs of x86full2 in /var/tmp/kprog-tmp (lost); counts in hourly 20261201T133000Z: Cilium 100/135, OTel 6/14, BCC 19/25, Tetragon 4/35, Tracee 5/169')
m(run='x86replay', arch='x86', env='KVM', started='2026-12-01T16:37Z', ended='2026-12-01T17:26Z', ident='image from HEAD 504772546c; commit fcd0805482', apps='Tetragon, BCC, Cilium in one guest', samples='check', stats='', completeness='complete', conditions='', location='hourly 20261201T173000Z: Tetragon 16/114 to 17/117, BCC 19/25, Cilium 42/57 to 33/64')
m(run='x86-rotate-6e60b13603fd', arch='x86', env='KVM', started='not recorded in the sources read', ended='stopped by the coordinator', ident='6e60b13603fd', apps='Cilium stats off half done', samples='3x180s', stats='off then on', completeness='stopped by the coordinator at Cilium stats off (hourly 20261201T043000Z)', conditions='', location='corpus/results (x86_kvm_corpus_*) ; /workspaces/kprog-raw/one-image-runs/progress.log')

COLS = ['run', 'arch', 'env', 'started', 'ended', 'ident', 'apps', 'samples', 'seconds', 'stats', 'numbers', 'completeness', 'conditions', 'location']
HEAD = ['run_id', 'arch', 'environment', 'started', 'ended', 'commit_or_image_or_root', 'apps', 'samples', 'workload_seconds', 'stats', 'per_call_and_throughput', 'completeness', 'conditions', 'raw_data_location']
with open(os.path.join(OUT, 'ledger.tsv'), 'w') as f:
    f.write('\t'.join(HEAD) + '\n')
    for r in M + L:
        f.write('\t'.join(clean(r.get(c, '')) for c in COLS) + '\n')
AC = ['run', 'app', 'stats', 'per_call', 'ebpf_ns', 'native_ns', 'throughput', 'ebpf_active', 'native_active', 'status', 'condition', 'source']
with open(os.path.join(OUT, 'ledger-apps.tsv'), 'w') as f:
    f.write('\t'.join(AC) + '\n')
    for k in sorted(apps):
        f.write('\t'.join(clean(apps[k].get(c, '')) for c in AC) + '\n')
print(len(M), 'hand-written rows;', len(L), 'corpus runs;', len(apps), 'app rows')
