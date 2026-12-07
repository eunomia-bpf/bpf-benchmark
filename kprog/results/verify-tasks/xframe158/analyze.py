"""Attribute the single diagnostic's instruction counters to direct BTF lines."""
import bisect
import collections
import csv
import gzip
import hashlib
import json
import re
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile

R = Path('/workspaces/kprog-raw/xframe158')
D = R / 'diagnostic'
OLD = Path('/workspaces/kprog-raw/xframe157')
KEY = 'x86_kvm_corpus_20261201_164031_677736-post-0s9h2j'
B = OLD / 'gen' / KEY / 'trusted_x86.bpf.o'
records = json.loads((R / 'btf.json').read_text())
indices = [r['B'] for r in records]
rows = {int(r['B']): int(r['visits']) for r in
        csv.DictReader((D / 'visits.tsv').open(), delimiter='\t')}
counts = {b: n for b, n in rows.items() if b < 524288}
assert rows.get(524288, 0) == rows.get(524289, 0) == 0
assert (D / 'preflight.tsv').read_text() == 'B\tvisits\n'
with B.open('rb') as stream:
    elf = ELFFile(stream)
    code = (elf.get_section_by_name('kprobe/trusted').data() +
            elf.get_section_by_name('.text').data())
assert struct.unpack_from('<BBhi', code, 0)[0] == 0xb7
assert struct.unpack_from('<BBhi', code, 8)[0] == 0x7b
for b in range(len(code) // 8):
    op, regs, off, imm = struct.unpack_from('<BBhi', code, b * 8)
    if op & 7 in (5, 6) and op & 0xf0 not in (0x80, 0x90):
        assert b + off + 1 not in (0, 1)
    if op == 0x85 and regs >> 4 == 1:
        assert b + imm + 1 not in (0, 1)
assert counts[0] == counts[1] == 3
auxiliary = {0: counts[0] - 1, 1: counts[1] - 1}
counts[0] = counts[1] = 1
processed = rows[524290]
assert sum(counts.values()) == processed == 16777217
last_b = None
terminal_lines = []
with gzip.open(D / 'full-state.log.gz', 'rb') as stream:
    for raw in stream:
        logged = re.match(rb'^(\d+): \([0-9a-f]{2}\)', raw)
        if logged:
            last_b = int(logged[1])
        if raw.startswith((b'processed ', b'stack depth ', b'BPF program is too large.',
                           b'verification time ')):
            terminal_lines.append(raw.decode(errors='replace').strip())
text = '\n'.join(terminal_lines)
(D / 'terminal.json').write_text(json.dumps(dict(last_logged_B=last_b, lines=terminal_lines), indent=2) + '\n')
stats = re.search(r'processed (\d+) insns \(limit (\d+)\) max_states_per_insn (\d+) '
                  r'total_states (\d+) peak_states (\d+) mark_read (\d+)', text)
assert stats
fields = ['processed', 'limit', 'max_states_per_insn', 'total_states', 'peak_states', 'mark_read']
terminal = dict(zip(fields, map(int, stats.groups())))
assert terminal['processed'] == processed
frame = re.search(r'stack depth ([0-9+]+)', text)
terminal['frame_bytes'] = frame[1] if frame else None
terminal['last_logged_B'] = last_b
groups = collections.defaultdict(lambda: {'visits': 0, 'instructions': []})
for b, n in counts.items():
    k = bisect.bisect_right(indices, b) - 1
    source = records[k] if k >= 0 else dict(file='unmapped', line=0, text='')
    key = (source['file'], source['line'], source['text'])
    op, regs, off, imm = struct.unpack_from('<BBhi', code, b * 8)
    group = groups[key]
    group['visits'] += n
    group['instructions'].append(dict(B=b, visits=n, opcode=hex(op), dst=regs & 15,
                                      src=regs >> 4, offset=off, immediate=imm))
source_groups = []
for (file, line, text), group in sorted(groups.items(), key=lambda x: -x[1]['visits']):
    source_groups.append(dict(file=file, line=line, text=text, visits=group['visits'],
                              top_B=sorted(group['instructions'], key=lambda x: -x['visits'])[:12]))
report = dict(request='post-0s9h2j', generating_commit=json.loads((OLD / 'load.json').read_text())['generating_commit'],
              B_sha256=hashlib.sha256(B.read_bytes()).hexdigest(), terminal=terminal,
              total_counter_visits=processed, kernel_read_failures=rows.get(524288, 0),
              out_of_range_indices=rows.get(524289, 0), auxiliary_entry_visits=auxiliary,
              diagnostic_only=True, indexed_verdict_unchanged=True,
              attribution='Closest preceding BTF line in the same executable section; line-zero and absent text stay unattributed.',
              source_groups=source_groups)
(R / 'instruction-evidence.json').write_text(json.dumps(report, indent=2) + '\n')
with gzip.open(R / 'instruction-counts.json.gz', 'wt') as stream:
    json.dump(counts, stream, sort_keys=True)
print(json.dumps({k: v for k, v in report.items() if k != 'source_groups'}))
for g in source_groups[:8]:
    print(g['line'], g['visits'], g['text'][:100])
