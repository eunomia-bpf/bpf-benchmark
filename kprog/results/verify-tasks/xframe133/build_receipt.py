import bisect
import collections
import gzip
import hashlib
import json
import re
import shutil
from pathlib import Path

R = Path('/workspaces/kprog-raw/xframe133')
PRE = Path('/workspaces/kprog-raw/xframe132')
OUT = Path('/workspaces/repository/kprog/results/verify-tasks/xframe133')
OUT.mkdir(parents=True, exist_ok=True)
h = json.loads((PRE / 'diagnostic/histogram.json').read_text())
m = json.loads((PRE / 'native-btf-map.json').read_text())
ordinary = json.loads((R / 'ordinary-terminal.json').read_text())
diagnostic = json.loads((PRE / 'diagnostic/terminal.json').read_text())
assert [x for x in diagnostic['lines'] if not x.startswith('verification time ')] == ordinary['lines']
assert ordinary['last_logged_B'] == diagnostic['last_logged_B'] == 434968
assert (PRE / 'diagnostic/exit').read_text().strip() == '0'
total = h['total_counter_visits']
assert total == sum(h['all_B_counts'].values()) == 16777217
records = sorted(m['B_to_P'], key=lambda r: r['B'])
indices = [r['B'] for r in records]
groups = collections.Counter()
unmapped = collections.Counter()
top_records = collections.Counter()
for b, count in h['all_B_counts'].items():
    k = bisect.bisect_right(indices, int(b)) - 1
    assert k >= 0
    r = records[k]
    p, f = r.get('P'), Path(r['file']).name
    if p and 0x1577 <= int(p, 16) <= 0x1585:
        group = 'exact_native_epilogue_1577_1585'
    elif p and int(p, 16) in (0x8d1, 0x8d5, 0x8d6):
        group = 'exact_native_epilogue_8d1_8d5_8d6'
    elif p in ('0x1553', '0x1563'):
        group = 'exact_native_calls_1553_1563'
    elif not p and f == 'trusted_x86.bpf.c' and 5400 <= r['line'] <= 5450:
        group = 'unmatched_generated_lines_5400_5450'
    elif not p and f == 'x86_sim_local_bpf.h' and 838 <= r['line'] <= 910:
        group = 'outlined_retirement_helper'
    else:
        group = 'other'
    groups[group] += count
    top_records[k] += count
    if not p:
        unmapped[(f, r['line'], r['text'])] += count
assert sum(groups.values()) == total
lines = Path('/var/tmp/kprog-tmp/xframe132/reconstructed.c').read_text().splitlines()
mismatches = []
for b in (435117, 435174, 435178):
    r = records[bisect.bisect_right(indices, b)-1]
    assert not r.get('exact_line_text_match')
    n = r['line']
    alternatives = []
    for line_no in range(max(1, n-10), min(len(lines), n+10)):
        if lines[line_no-1] == r['text']:
            alternatives.append(line_no)
    mismatches.append(dict(B=b, visits=h['all_B_counts'][str(b)],
        recorded_btf=r, reconstructed_at_recorded_line=lines[n-1],
        identical_text_nearby_lines=alternatives,
        native_attribution='unmapped; nearby identical text is not native evidence'))
major_names = ['exact_native_epilogue_1577_1585',
               'unmatched_generated_lines_5400_5450', 'outlined_retirement_helper']
major = sum(groups[x] for x in major_names)
summary = dict(request=h['request'], source_commit=h['source_commit'],
    B_sha256=h['B_sha256'], verify_source_commit='42fcceacadeccb063f960d8a1beeaca6b036c403',
    retained_verdict='refused', first_refusal_B=434968,
    ordinary_terminal=ordinary, diagnostic_terminal=h['terminal'],
    terminal_statistics_match=True, total_counter_visits=total,
    raw_counter_visits=h['raw_process_counter_visits'],
    auxiliary_entry_visits=h['auxiliary_entry_visits'],
    groups=[dict(group=k, visits=v, fraction=v/total) for k,v in groups.most_common()],
    major_groups=major_names, major_group_visits=major, major_group_fraction=major/total,
    no_exact_native_visits=sum(unmapped.values()),
    no_exact_native_fraction=sum(unmapped.values())/total,
    top_unmapped_records=[dict(file=k[0], line=k[1], text=k[2], visits=v)
                          for k,v in unmapped.most_common(20)],
    top_btf_records=[dict(record=records[k], visits=v) for k,v in top_records.most_common(20)],
    attribution_mismatches=mismatches, generated_operation_categories=h['generated_categories'],
    activity=dict(new_generation=0, bsame=0, claim=0, ordinary_load=0, diagnostic_load=0,
                  production_commits=0, background_jobs=[]),
    completion='measured cause and instruction evidence recorded; source attribution gap blocks a sound native-site candidate')
(OUT/'instruction-evidence.json').write_text(json.dumps(summary, indent=2)+'\n')
for source, target in [(PRE/'diagnostic/histogram.json', 'histogram.json.gz'),
                       (PRE/'native-btf-map.json', 'native-btf-map.json.gz')]:
    with source.open('rb') as src, gzip.GzipFile(filename=str(OUT/target), mode='wb', mtime=0) as dst:
        shutil.copyfileobj(src, dst)
for source, target in [(PRE/'diagnostic/visits.tsv','visits.tsv'),
                       (PRE/'diagnostic/native-counts.tsv','native-counts.tsv'),
                       (PRE/'diagnostic/identity.json','diagnostic-identity.json'),
                       (PRE/'diagnostic/terminal.json','diagnostic-terminal.json'),
                       (R/'ordinary-terminal.json','ordinary-terminal.json'),
                       (R/'analyze.log','analyze.log'),
                       (Path(__file__), 'build_receipt.py'),
                       (PRE/'diagnostic/analyze.py','predecessor-analyze.py')]:
    shutil.copyfile(source, OUT/target)
table = ['group\tvisits\tfraction']
table += [f'{k}\t{v}\t{v/total:.9f}' for k,v in groups.most_common()]
(OUT/'lowering-counts.tsv').write_text('\n'.join(table)+'\n')
body = f'''# xframe133 measured cause

Completed the retained xframe132 counter analysis once. Request post-0s9h2j B at
59c0f1c9bb remains refused at B434968 / P0x1553 after 16,777,217 processed
instructions. The diagnostic and ordinary load have identical processed, limit,
state, frame, and final-instruction statistics. Frames 488+0 round to 512 bytes;
the retained object has 447,698 slots. Verification source: 42fcceacadeccb063f960d8a1beeaca6b036c403.

Counter accounting: 16,777,221 raw visits minus four auxiliary entry-probe visits
equals 16,777,217 target visits. Both observer error counters are zero.
The complete count tables and BTF records are retained beside this receipt.

Measured sites (disjoint visit groups):

| Lowering site | Visits | Share |
| --- | ---: | ---: |
'''
for k,v in groups.most_common():
    body += f'| {k} | {v:,} | {100*v/total:.3f}% |\n'
body += f'''
The first epilogue group, unmatched generated lines 5400–5450, and outlined
retirement helper together account for {major:,} visits ({100*major/total:.3f}%).
The helper's recorded lines 858–859 are its word loop and retired-word write.
B446141–B446145 each receive 319,764 visits except B446145 with 364,465.
The mapped epilogue is P0x1577 add-SP followed by P0x157b–P0x1585 pops/return.
The unmatched generated region records deferred-pop and return-value-read
operations; it is kept separate from exact native attribution.

Attribution gap: 8,299,498 visits (49.469%) have no exact native mapping.
At B435174 the recorded generated line 5415 contains deferred pop RBX,
while reconstruction line 5415 contains a different operation; the identical
recorded text occurs at reconstruction line 5413. B435117 and B435178
have offsets of eight lines. Repeated pop operations make nearest-text matching
insufficient to identify the corresponding native site. Instruction evidence
preserves both the recorded text and the reconstruction text. The measured-cause
completion condition is met; this attribution gap prevents a sound native-site
candidate from this reconstruction.

This session generated no new B, made no production change, and performed zero
ordinary or diagnostic loads. The predecessor's indexed verdict stays with B at
59c0f1c9bb. vlog.py was run on the diagnostic summary log; its bounded-log output
omits terminal fields. The retained full-state terminal and ordinary log supply
the matching statistics recorded here. No worktree or background job remains
from this task. The predecessor diagnostic finished with exit 0. The completed reconstruction
intermediate /var/tmp/kprog-tmp/xframe132/reconstructed.c (451,928 bytes) is
removed after its mismatch excerpts are retained in instruction-evidence.json.

Counts before -> after (supplied application counts; no census):
Tetragon named 0/33 -> 0/33, application 68/116 -> 68/116;
Tracee named 0/19 -> 0/19, application 132/165 -> 132/165.

Exact next step: recover the exact generated-source line mapping of B at
59c0f1c9bb from its retained BTF and matching generator inputs, explaining the
line mismatches at B435117/B435174/B435178. Do this without regeneration or
loading of the retained object. Then restore the saved lowering chain in a
fresh task worktree and implement one semantic-preserving candidate for the
measured epilogue/retirement operations together. Generate post-0s9h2j only,
compare with bsame, claim and load changed B once, and land on a named gain.
The rest of the still-refused named set follows that gain. Blocker: exact
native attribution for the measured generated epilogue operations.
'''
for target in (OUT/'README.md', OUT/'result.md', R/'result.md',
               Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/xframe133/result.md')):
    target.write_text(body)
manifest = {p.name:dict(bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
            for p in sorted(OUT.iterdir()) if p.is_file() and p.name != 'artifact-identity.json'}
(OUT/'artifact-identity.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(dict(major_visits=major, major_share=major/total, receipt_files=len(manifest)+1,
                      exact_native_gap=sum(unmapped.values()), diagnostic_exit=0)))
