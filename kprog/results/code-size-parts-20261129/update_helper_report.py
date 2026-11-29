"""Publish the refined existing-capture partition and helper observations."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
parts = json.loads((HERE / 'parts-v1.json').read_text())
helpers = json.loads((HERE / 'helper-calls-v2.json').read_text())
columns = ['frame_control', 'stack_relative_ops', 'identified_inline_helpers',
           'local_subprograms', 'nop_reserved', 'remaining_body']
lines = ['# Refined measured x86 code parts', '',
         'Same installed bytes as parts-v1; direct-tail and current-task/CPU regions add identified JIT counterparts.', '',
         '| App / capture | Side | Total | Frame/control | Stack ops | Inline identified | Local subprograms | NOP/reserved | Remaining |',
         '|---|---|---:|---:|---:|---:|---:|---:|---:|']
for program in parts['programs']:
    observation = next(h for h in helpers['programs'] if h['app'] == program['app'])
    for side in ('native', 'jit'):
        counts = (program[side]['parts'] if side == 'native' else
                  observation['jit_revised_parts_with_direct_tail_and_small_inlines'])
        assert sum(counts.values()) == program[side]['total']
        lines.append('| ' + ' | '.join([program['app'] + ' / ' + program['image'], side,
            str(program[side]['total']), *[str(counts.get(c, 0)) for c in columns]]) + ' |')
table = '\n'.join(lines[4:])
with (HERE / 'parts-v2.md').open('x') as stream:
    stream.write('\n'.join(lines) + '\n')
path = HERE / 'REPORT.md'
report = path.read_text()
start = report.index('| App / capture')
end = report.index('| Additional requested part', start)
report = report[:start] + table + '\n\n' + report[end:]
report = report.replace('by173B for OTel,1216B for Tetragon and455B for Katran',
                        'by180B for OTel,1223B for Tetragon and455B for Katran')
report += '''
## Identified helper counterparts

The refined parts-v2 table reclassifies the same installed bytes using helper-calls-v2.json. Direct-tail cleanup and current-task/CPU sequences now count in the JIT inline category. All totals still reconcile; parts-v1 remains as the initial lower-bound partition. The stack-traffic comparison changes by7B for OTel/Tetragon because the tail-counter load is now inside its identified helper region, not because code changed.

'''
helper_table = (HERE / 'helper-calls-v2.md').read_text()
report += helper_table[helper_table.index('| App / image'):]
report += '''
Cilium's JIT contains three direct, live-patched tail sites at offsets672/783/1036 for immediate keys7/6/1,41B each. Native code has two78B indirect bodies at493/742; its first body merges the6/7 paths. Each native body reads max_entries, bounds-checks the index, loads the indexed program slot and tests it for null. The JIT direct path uses live kernel poke slots and omits those bounds/slot/null operations. The native key1 path also uses the generic body despite a preceding constant index. This is a concrete common-lowering extra-work candidate, measured as code/mechanism rather than an isolated runtime regression. The physical tail totals are156native versus123JIT bytes; shared site layout prevents treating the33B difference as a per-call saving.

The separate518Tetragon capture has one43B direct JIT tail site for key2 versus one89B native indirect body. OTel also has a43B direct site, in addition to its previously identified66B indirect site; its native code has one89B indirect site. Those static site sets are retained rather than equated as equal dynamic path counts.

Current-task access has an inline counterpart on both sides:19B native versus20B JIT per identified site. Tetragon has7sites(133/140B); OTel and Tracee have1each(19/20B). Katran's two CPU-number sequences occupy38B on each side. These are not native-only duplicated helper bodies. CALL-target matching resolves same-capture helper addresses and retains unresolved targets; absence from CALL matches is not absence of inline work.

Every identified generic native tail body contains three6B conditional branches(18B); the retained generic JIT tails have three2B branches(6B). Tracee's74B native versus62B generic JIT region has exactly that12B conditional-branch-size difference in aggregate; other instruction encodings/layouts remain separately visible. This identifies common emitted-code width overhead without changing branch encoding or trimming bytes. Runtime costs and a safe common repair are not measured here. Production remains unchanged.
'''
path.write_text(report)
print('Refined table reconciles all12sides; report updated from retained measurements.')
