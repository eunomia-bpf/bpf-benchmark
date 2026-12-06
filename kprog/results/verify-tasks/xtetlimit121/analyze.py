import bisect
import collections
import csv
import hashlib
import json
import re
import struct
from elftools.elf.elffile import ELFFile
from pathlib import Path

R = Path('/workspaces/kprog-raw/xtetlimit121/diagnostic')
M = Path('/workspaces/kprog-raw/xtetlimit118/native-btf-map.json')
mapping = json.loads(M.read_text())
rows = {int(r['B']): int(r['visits']) for r in csv.DictReader((R/'visits.tsv').open(), delimiter='\t')}
counts = {b: c for b, c in rows.items() if b < 65536}
assert not rows.get(65536, 0), 'kernel read failures'
assert not rows.get(65537, 0), 'index outside counter array'
assert (R/'preflight.tsv').read_text() == 'B\tvisits\n'
processed = rows.get(65538, 0)
assert sum(counts.values()) == processed == 16777217, (sum(counts.values()), processed)
# The end of this buffer has terminal statistics; only its last 8 KiB are read.
with (R/'full-state.log').open('rb') as f:
    f.seek(-8192, 2)
    tail = f.read().split(b'\0', 1)[0].decode(errors='replace')
# The logger may leave zero padding after its final string.
if 'processed ' not in tail:
    data = (R/'full-state.log').read_bytes().rstrip(b'\0')
    tail = data[-8192:].decode(errors='replace')
match = re.search(r'processed (\d+) insns \(limit (\d+)\) max_states_per_insn (\d+) total_states (\d+) peak_states (\d+) mark_read (\d+)', tail)
assert match, 'terminal statistics missing'
fields = ['processed', 'limit', 'max_states_per_insn', 'total_states', 'peak_states', 'mark_read']
terminal = dict(zip(fields, map(int, match.groups())))
assert terminal['processed'] == processed
frame = re.search(r'stack depth ([0-9+]+)', tail)
terminal['frame_bytes'] = frame[1] if frame else None
records = sorted(mapping['B_to_P'], key=lambda r: r['B'])
indices = [r['B'] for r in records]
native_records = [r for r in records if 'P' in r]
native_indices = [r['B'] for r in native_records]
by_native = collections.Counter()
direct_counts = collections.Counter()
details = []
for b, c in counts.items():
    k = bisect.bisect_right(indices, b)-1
    n = bisect.bisect_right(native_indices, b)-1
    site = native_records[n]['P'] if n >= 0 else 'unmapped'
    by_native[site] += c
    direct = k >= 0 and records[k].get('P') == site
    if direct: direct_counts[site] += c
    details.append(dict(B=b, P=site, visits=c, direct_native_mapping=direct))
native = {r['P']: r for r in mapping['native']}
sites = []
running = 0
for site, c in by_native.most_common():
    running += c
    sites.append(dict(P=site, visits=c, direct_btf_visits=direct_counts[site],
        cumulative_fraction=running/processed, native=native.get(site),
        top_B=sorted((d for d in details if d['P']==site), key=lambda d:-d['visits'])[:8]))
B = Path('/workspaces/kprog-raw/xtetlimit117/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o')
assert hashlib.sha256(B.read_bytes()).hexdigest() == mapping['B_sha256']
with B.open('rb') as stream:
    code = ELFFile(stream).get_section_by_name('kprobe/trusted').data()
generated_categories = collections.Counter()
for d in details:
    op, regs, off, imm = struct.unpack_from('<BBhi', code, d['B']*8)
    dst, src, cl = regs & 15, regs >> 4, op & 7
    category = ('frame_load' if src==10 else 'other_load') if cl==1 else (
        ('frame_store' if dst==10 else 'other_store') if cl in (2,3) else (
        'control' if cl in (5,6) else 'arithmetic_or_move' if cl in (4,7) else
        'immediate_load' if cl==0 else 'other'))
    d.update(opcode=hex(op), dst=dst, src=src, offset=off, immediate=imm, category=category)
    generated_categories[category] += d['visits']
for site in sites:
    visited = [d for d in details if d['P']==site['P']]
    site['top_B'] = sorted(visited, key=lambda d:-d['visits'])[:8]
    categories = collections.Counter()
    for d in visited: categories[d['category']] += d['visits']
    site['generated_categories'] = dict(categories)
    i = site['native']
    if i:
        mn, ops = i['mnemonic'], i['operands']
        site['native_category'] = ('stack_restore' if mn=='mov' and len(ops)==2 and '[rsp' in ops[1]
            else 'store' if mn=='mov' and '[' in ops[0]
            else 'compare' if mn in ('cmp','test') else 'control' if mn.startswith('j')
            else 'boolean' if mn.startswith('set') or mn in ('and','or','xor') else 'other')
report = dict(request='post-13aOPX', source_commit=mapping['source_commit'],
    B_sha256=mapping['B_sha256'], diagnostic_only=True, indexed_verdict_unchanged=True,
    terminal=terminal, probe='do_check+0xaf, r13=env, *(u32 *)env=insn_idx, edx=insn_processed',
    kernel_read_failures=rows.get(65536, 0), out_of_range_indices=rows.get(65537, 0),
    total_counter_visits=sum(counts.values()), distinct_B=len(counts),
    scope='All processed visits, including state-cache pruning and final limit increment',
    mapping_method='nearest preceding BTF native record; immediate native records separately counted as direct',
    generated_categories=dict(generated_categories), sites=sites, all_B_counts=counts)
(R/'histogram.json').write_text(json.dumps(report, indent=2)+'\n')
with (R/'native-counts.tsv').open('w') as f:
    f.write('P\tvisits\tdirect_btf_visits\tcumulative_fraction\n')
    for s in sites: f.write(f"{s['P']}\t{s['visits']}\t{s['direct_btf_visits']}\t{s['cumulative_fraction']:.9f}\n")
print(json.dumps({k:v for k,v in report.items() if k not in ['sites','all_B_counts']}))
for s in sites[:10]: print(s['P'], s['visits'], round(s['cumulative_fraction'],6))
