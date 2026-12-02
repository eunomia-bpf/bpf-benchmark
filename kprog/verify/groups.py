#!/usr/bin/env python3
"""Tally verify-guest verdicts and group refusals by the verifier's first (= last logged) error line.

usage: groups.py RUN_DIR VERDICTS_DIR OUT_DIR [GEN_DIR]
Reads RUN_DIR/requests.tsv, GEN_DIR/*/gen.json (default RUN_DIR/gen) and VERDICTS_DIR/*.json|*.log.gz; writes OUT_DIR/verdicts.tsv
(one row per request) and OUT_DIR/groups.md (per app accepted/total, refusal groups with one example each).
"""
import collections, gzip, json, re, sys
from pathlib import Path
run_dir, vdir, out = map(Path, sys.argv[1:4])
gen_dir = Path(sys.argv[4]) if len(sys.argv) > 4 else run_dir / 'gen'
out.mkdir(parents=True, exist_ok=True)
STAT = re.compile(r'^(verification time |stack depth |processed \d+ insns|Looks like)')

def parse(log):
    text = log.split('--- stderr\n', 1)[-1]
    lines = [l for l in text.splitlines() if l.strip()]
    errno_line = lines[0] if lines else ''
    tail = [l for l in lines[1:] if not STAT.match(l) and not l.startswith(('cur state:', 'old state:'))]
    err = tail[-1] if tail else errno_line
    insn = next((l for l in reversed(tail[:-1]) if re.match(r'^\d+: \(', l)), '')
    return err, re.sub(r'\s{2,};.*$|\s{2,}[A-Z]\d=.*$', '', insn), errno_line

rows, apps = [], collections.OrderedDict()
for line in (run_dir / 'requests.tsv').read_text().splitlines():
    f = line.split('\t')
    run, app, post, entry, native, meta, run_verdict = f[:7]
    key = f'{run}-{post}'
    ptype = json.loads(Path(meta).read_text())['prog_type']
    r = dict(run=run, app=app, post=post, entry=entry, prog_type=ptype, run_verdict=run_verdict, status='', error='', insn='', key=key)
    if not entry:
        r.update(status='no-P', error='request directory has no request.native.o')
    else:
        g = json.loads((gen_dir / key / 'gen.json').read_text())
        if g['status'] != 'generated':
            r.update(status='B-generation-failed', error=g['error'])
        else:
            v = json.loads((vdir / f'{key}.json').read_text())
            r['status'] = v['status']
            if v['status'] != 'accepted':
                log = gzip.open(vdir / f'{key}.log.gz', 'rt').read() if (vdir / f'{key}.log.gz').exists() else v.get('error', '')
                r['error'], r['insn'], _ = parse(log)
    rows.append(r)
cols = ['run', 'app', 'post', 'entry', 'prog_type', 'run_verdict', 'status', 'error', 'insn']
(out / 'verdicts.tsv').write_text('\t'.join(cols) + '\n' + ''.join('\t'.join(str(r[c]).replace('\t', ' ').replace('\n', ' ') for c in cols) + '\n' for r in rows))

def norm(e): return re.sub(r'\d+', 'N', e)[:160]
L = ['# Verify-separate groups', '']
L += ['| App | Accepted / requests with P | B generation failed | no P | Run verdict accepted (same requests) |', '|---|---:|---:|---:|---:|']
tot = collections.Counter()
for app in dict.fromkeys(r['app'] for r in rows):
    rs = [r for r in rows if r['app'] == app]
    withp = [r for r in rs if r['status'] != 'no-P']
    acc = sum(r['status'] == 'accepted' for r in withp)
    gf = sum(r['status'] == 'B-generation-failed' for r in rs)
    nop = sum(r['status'] == 'no-P' for r in rs)
    ra = sum(r['run_verdict'] == '1' for r in withp)
    L.append(f'| {app} | {acc} / {len(withp)} | {gf} | {nop} | {ra} |')
    tot.update(a=acc, n=len(withp), g=gf, p=nop, r=ra)
L.append(f'| total | {tot["a"]} / {tot["n"]} | {tot["g"]} | {tot["p"]} | {tot["r"]} |')
L.append('')
groups = collections.defaultdict(list)
for r in rows:
    if r['status'] in ('accepted', 'no-P'): continue
    groups[(r['status'] == 'B-generation-failed', norm(r['error']))].append(r)
L += ['## Refusal groups by verifier error line', '']
for (gen, k), rs in sorted(groups.items(), key=lambda x: -len(x[1])):
    per = collections.Counter(r['app'] for r in rs)
    ex = rs[0]
    L += [f'- {len(rs)} x `{k}` ({", ".join(f"{a} {n}" for a, n in per.most_common())})',
          f'  - example {ex["app"]} `{ex["entry"]}` ({ex["key"]}): B instruction `{ex["insn"]}`' + (' (B generation)' if gen else '')]
(out / 'groups.md').write_text('\n'.join(L) + '\n')
print('\n'.join(L[:14]))
