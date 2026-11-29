"""Explain the existing May29 parser's active-program count difference."""
from pathlib import Path
import datetime
import json
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
case = json.loads((HERE/'comparison.json').read_text())['after']
phases = {}
for name, phase in case['phases'].items():
    rows = phase['rows']
    phases[name] = dict(total=len(rows), nonzero=sum(r['run_cnt_delta'] > 0 for r in rows),
        existing_parser_ge100=sum(r['run_cnt_delta'] >= 100 for r in rows),
        exit_acct=[r for r in rows if r['name'] == 'event_exit_acct'],
        all_rows=rows)
base = phases['baseline']['exit_acct']
native = phases['post_rejit']['exit_acct']
assert len(base) == len(native) == 1
assert base[0]['run_cnt_delta'] < 100 <= native[0]['run_cnt_delta']
native_phase = case['phases']['post_rejit']
remaining = [r for r in native_phase['rows'] if r['run_cnt_delta'] >= 100 and r['name'] != 'event_exit_acct']
with_exit = [r for r in native_phase['rows'] if r['run_cnt_delta'] >= 100]
def ns(rows):
    return sum(r['run_time_ns_delta'] for r in rows)/sum(r['run_cnt_delta'] for r in rows)
result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
    source=case['source'], phases=phases, extra_ge100_program='event_exit_acct_process (kernel name event_exit_acct)',
    native_ns_per_call_with_exit=ns(with_exit), native_ns_per_call_without_exit=ns(remaining),
    scope='Existing May29 >=100 analysis convention, not a new measurement gate. All287 rows per phase retained. Both phases have32 nonzero rows; the21/22 difference is the existing parser threshold, not an additional active attachment. The without-exit figure attributes its numerical effect only; official results are unchanged.')
with (HERE/'active-programs.json').open('x') as stream:
    stream.write(json.dumps(result, indent=2)+'\n')
print(json.dumps({k: result[k] for k in ['extra_ge100_program', 'native_ns_per_call_with_exit', 'native_ns_per_call_without_exit']}))
