"""Compare every retained Tetragon program for coordinator15:21Z."""
from pathlib import Path
import datetime
import importlib.util
import json
import os
import subprocess

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent


def module(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def main():
    os.sched_setaffinity(0, {16, 18})
    reader = module('x86_cases', 'kprog/results/x86-run28-29-regressions-20261129/compare.py')
    followup = module('pair_cases', 'kprog/results/arm64-run8-9-regressions-20261129/compare_followup.py')
    before = reader.case('4ac11a36f634', 'tetragon/observer',
        'corpus/results/x86_kvm_corpus_20261129_031935_123087')
    after = reader.case('d29537538491', 'tetragon/observer',
        'corpus/results/x86_kvm_corpus_20261129_142751_966728')
    for case, run in [(before, 'x86_kvm_corpus_20261129_031935_123087'),
                      (after, 'x86_kvm_corpus_20261129_142751_966728')]:
        if run not in case['source']:
            raise ValueError(('Unexpected source case', run, case['source']))
    pairs = followup.compare(before, after, 'post_rejit', 'tagged_groups')
    for pair in pairs:
        pair['baseline_shape_control'] = {}
        for side, case in [('before', before), ('after', after)]:
            native = pair[side]
            rows = [row for row in case['phases']['baseline']['rows'] if native
                    and row['type'] == native['rows'][0]['type']
                    and row['name'] == pair['key'][1] and row['bytes_xlated'] == pair['key'][3]]
            calls = sum(row['run_cnt_delta'] for row in rows)
            elapsed = sum(row['run_time_ns_delta'] for row in rows)
            pair['baseline_shape_control'][side] = dict(rows=rows, calls=calls,
                time_ns=elapsed, ns_per_call=elapsed/calls if calls else None)
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        order='Coordinator2026-11-29T15:21Z first under15:52Z block',
        before=before, after=after, native_tag_comparison=pairs,
        native_name_comparison=followup.compare(before, after, 'post_rejit', 'named_groups'),
        baseline_name_comparison=followup.compare(before, after, 'baseline', 'named_groups'),
        limits=['All raw rows and zero-count groups retained; no count threshold.',
                'Original tag groups can combine map/attachment instances; individual rows retained.',
                'Baseline controls match type/name/translated length, not attachment or tag.',
                'Equal installed lengths do not imply equal bytes, bindings or work.',
                'Contribution changes include invocation mix; source causality needs code/plan evidence.'])
    with (HERE / 'comparison.json').open('x') as stream:
        stream.write(json.dumps(report, indent=2) + '\n')
    print(json.dumps({phase: [c['phases'][phase]['ns_per_call'] for c in [before, after]]
                      for phase in ['baseline', 'post_rejit']}), flush=True)
    for pair in pairs[:15]:
        print(json.dumps(dict(key=pair['key'], contribution_change_ns=pair['contribution_change_ns'],
            sides={s: dict(ns_per_call=pair[s]['ns_per_call'], calls=pair[s]['calls'],
                bytes=sorted({row['bytes_jited'] for row in pair[s]['rows']})) if pair[s] else None
                   for s in ['before', 'after']},
            baseline={s: pair['baseline_shape_control'][s]['ns_per_call'] for s in ['before', 'after']})), flush=True)


if __name__ == '__main__':
    main()
