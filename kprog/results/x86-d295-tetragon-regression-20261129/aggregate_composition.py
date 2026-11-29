"""Separate native per-program time changes from invocation-mix changes."""
from pathlib import Path
from fractions import Fraction
import importlib.util
import json
import os

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUNS = [
    ('4ac-rotate', 'corpus/results/x86_kvm_corpus_20261129_031935_123087'),
    ('d295-rotate', 'corpus/results/x86_kvm_corpus_20261129_142751_966728'),
    ('d295-repeat', 'corpus/results/x86_kvm_corpus_20261129_161924_845761'),
]


def main():
    os.sched_setaffinity(0, {16, 18})
    spec = importlib.util.spec_from_file_location('existing_case_reader',
        HERE.parent / 'x86-run28-29-regressions-20261129/compare.py')
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    cases, groups = [], []
    for label, run in RUNS:
        case = reader.case(label, 'tetragon/observer', run)
        rows, grouped = [], {}
        for row in case['phases']['post_rejit']['rows']:
            original = row['installation']['original'] if row['installation'] else None
            key = ((original['tag'], original['type'], original['xlated_bytes'], original['name'])
                   if original else ('unmatched:' + label + ':' + str(row['id']), row['type'], 0, row['name']))
            included = row['run_cnt_delta'] >= 100
            rows.append(dict(id=row['id'], name=row['name'], type=row['type'],
                calls=row['run_cnt_delta'], time_ns=row['run_time_ns_delta'],
                installed_bytes=row['bytes_jited'], original_group=key, existing_parser_included=included))
            counts = grouped.setdefault(key, [0, 0])
            if included:
                counts[0] += row['run_cnt_delta']
                counts[1] += row['run_time_ns_delta']
        calls = sum(x[0] for x in grouped.values())
        elapsed = sum(x[1] for x in grouped.values())
        if not calls:
            raise ValueError(('No counted native calls', label))
        cases.append(dict(label=label, run=run, source=case['source'], shim_log=case['log'],
            calls=calls, time_ns=elapsed, ns_per_call=float(Fraction(elapsed, calls)), rows=rows))
        groups.append(grouped)
    pairs = []
    for left, right in [(0, 1), (1, 2), (0, 2)]:
        rows, totals = [], [Fraction(0), Fraction(0), Fraction(0)]
        for key in sorted(groups[left].keys() | groups[right].keys()):
            ac, at = groups[left].get(key, [0, 0])
            bc, bt = groups[right].get(key, [0, 0])
            aw, bw = Fraction(ac, cases[left]['calls']), Fraction(bc, cases[right]['calls'])
            am, bm = Fraction(at, ac) if ac else None, Fraction(bt, bc) if bc else None
            within, mix, churn = Fraction(0), Fraction(0), Fraction(0)
            if ac and bc:
                within = (aw + bw) * (bm - am) / 2
                mix = (am + bm) * (bw - aw) / 2
            elif bc:
                churn = bw * bm
            elif ac:
                churn = -aw * am
            for index, term in enumerate([within, mix, churn]):
                totals[index] += term
            rows.append(dict(original_group=key, calls=[ac, bc], weights=[float(aw), float(bw)],
                ns_per_call=[float(am) if am is not None else None, float(bm) if bm is not None else None],
                within_ns=float(within), mix_ns=float(mix), appearance_disappearance_ns=float(churn),
                total_contribution_ns=float(within + mix + churn)))
        change = (Fraction(cases[right]['time_ns'], cases[right]['calls'])
                  - Fraction(cases[left]['time_ns'], cases[left]['calls']))
        if sum(totals) != change:
            raise ValueError(('Decomposition does not reproduce aggregate', left, right))
        pairs.append(dict(before=cases[left]['label'], after=cases[right]['label'],
            aggregate_change_ns=float(change), within_ns=float(totals[0]), mix_ns=float(totals[1]),
            appearance_disappearance_ns=float(totals[2]),
            groups=sorted(rows, key=lambda r: abs(r['total_contribution_ns']), reverse=True)))
    report = dict(cases=cases, pairs=pairs,
        method='Existing May29 >=100 calls per program; all raw rows retained with inclusion flags. Original type/tag/xlated-size/name groups. Symmetric two-order decomposition, exact rational identity.',
        limits=['An unmatched original identity is kept separate per run, never guessed across runs.',
                'Absent/zero-count group means remain null; their contribution is reported separately.',
                'Within-group changes can include different instances, map contents or attachments. They are not an identified machine-code cost.',
                'No new guest, measurement filter, benchmark/settings/image change or timing-cause claim.'])
    with (HERE / 'aggregate-composition.json').open('x') as output:
        output.write(json.dumps(report, indent=2) + '\n')
    for row in pairs:
        print(json.dumps({k: v for k, v in row.items() if k != 'groups'}))


if __name__ == '__main__':
    main()
