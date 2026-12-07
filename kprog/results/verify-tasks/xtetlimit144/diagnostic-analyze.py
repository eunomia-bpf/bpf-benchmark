import bisect
import collections
import csv
import gzip
import hashlib
import json
import re
import struct
from elftools.elf.elffile import ELFFile
from pathlib import Path

R = Path('/workspaces/kprog-raw/xtetlimit144/diagnostic')
M = Path('/workspaces/kprog-raw/xtetlimit144/native-btf-map.json')
mapping = json.loads(M.read_text())
rows = {int(r['B']): int(r['visits']) for r in csv.DictReader((R/'visits.tsv').open(), delimiter='\t')}
counts = {b: c for b, c in rows.items() if b < 524288}
assert not rows.get(524288, 0), 'kernel read failures'
assert not rows.get(524289, 0), 'index outside counter array'
assert (R/'preflight.tsv').read_text() == 'B\tvisits\n'
processed = rows.get(524290, 0)
raw_counter_sum = sum(counts.values())
B = Path('/workspaces/kprog-raw/xtetlimit144/candidate-gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o')
with B.open('rb') as stream:
    elf = ELFFile(stream); code = elf.get_section_by_name('kprobe/trusted').data()+elf.get_section_by_name('.text').data()
# B0 and B1 are a straight-line entry move and store and have no branch/call ingress.
# Each target entry therefore visits them exactly once. The process also
# performs auxiliary two-instruction loading probes before the target load.
assert struct.unpack_from('<BBhi', code, 0)[0] == 0xb7
assert struct.unpack_from('<BBhi', code, 8)[0] == 0x7b
for i in range(len(code)//8):
    op, regs, off, imm = struct.unpack_from('<BBhi', code, i*8)
    if op & 7 in (5, 6) and op & 0xf0 not in (0x80, 0x90):
        assert i+off+1 not in (0, 1), (i, 'entry branch')
    if op == 0x85 and regs >> 4 == 1:
        assert i+imm+1 not in (0, 1), (i, 'entry call')
assert counts[0] == counts[1] and counts[0] >= 1
auxiliary = {0: counts[0]-1, 1: counts[1]-1}
counts[0] = counts[1] = 1
assert raw_counter_sum == processed+sum(auxiliary.values())
assert sum(counts.values()) == processed, (sum(counts.values()), processed)
terminal_file = R/'terminal.json'
if not terminal_file.exists():
    full = R/'full-state.log'
    compressed = R/'full-state.log.gz'
    stream = full.open('rb') if full.exists() else gzip.open(compressed, 'rb')
    terminal_lines = []
    last_b = None
    with stream:
        for raw in stream:
            m = re.match(rb'^(\d+): \([0-9a-f]{2}\)', raw)
            if m: last_b = int(m[1])
            if raw.startswith((b'processed ', b'stack depth ', b'BPF program is too large.', b'verification time ')):
                terminal_lines.append(raw.decode().strip())
    terminal_file.write_text(json.dumps(dict(last_logged_B=last_b, lines=terminal_lines), indent=2)+'\n')
tail = '\n'.join(json.loads(terminal_file.read_text())['lines'])
match = re.search(r'processed (\d+) insns \(limit (\d+)\) max_states_per_insn (\d+) total_states (\d+) peak_states (\d+) mark_read (\d+)', tail)
assert match, 'terminal statistics missing'
fields = ['processed', 'limit', 'max_states_per_insn', 'total_states', 'peak_states', 'mark_read']
terminal = dict(zip(fields, map(int, match.groups())))
assert terminal['processed'] == processed
frame = re.search(r'stack depth ([0-9+]+)', tail)
terminal['frame_bytes'] = int(frame[1]) if frame and '+' not in frame[1] else frame[1] if frame else None
terminal['last_logged_B'] = json.loads(terminal_file.read_text())['last_logged_B']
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
    site = records[k].get('P', 'unmapped') if k >= 0 else 'unmapped'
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
B = Path('/workspaces/kprog-raw/xtetlimit144/candidate-gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o')
assert hashlib.sha256(B.read_bytes()).hexdigest() == mapping['B_sha256']
with B.open('rb') as stream:
    elf = ELFFile(stream); code = elf.get_section_by_name('kprobe/trusted').data()+elf.get_section_by_name('.text').data()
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
    kernel_read_failures=rows.get(524288, 0), out_of_range_indices=rows.get(524289, 0),
    raw_process_counter_visits=raw_counter_sum, auxiliary_entry_visits=auxiliary, total_counter_visits=sum(counts.values()), distinct_B=len(counts),
    scope='All processed visits, including state-cache pruning and final limit increment',
    mapping_method='preceding executable BTF record with exact reconstructed source line/text match, or same P for every nearby exact-text match; unmatched records remain unmapped',
    generated_categories=dict(generated_categories), sites=sites, all_B_counts=counts)
regions = {}
for width in (64, 256):
    grouped = collections.Counter()
    for site, count in by_native.items():
        key = f'0x{int(site,16)//width*width:x}' if site != 'unmapped' else site
        grouped[key] += count
    regions[str(width)] = [dict(P_start=k, width=width, visits=v, fraction=v/processed) for k,v in grouped.most_common()]
report['P_regions'] = regions
(R/'regions.json').write_text(json.dumps(dict(processed=processed, regions=regions, top_sites=sites[:30]), indent=2)+'\n')
(R/'histogram.json').write_text(json.dumps(report, indent=2)+'\n')
with (R/'native-counts.tsv').open('w') as f:
    f.write('P\tvisits\tdirect_btf_visits\tcumulative_fraction\n')
    for s in sites: f.write(f"{s['P']}\t{s['visits']}\t{s['direct_btf_visits']}\t{s['cumulative_fraction']:.9f}\n")
print(json.dumps({k:v for k,v in report.items() if k not in ['sites','all_B_counts']}))
for s in sites[:10]: print(s['P'], s['visits'], round(s['cumulative_fraction'],6))

old=json.loads(Path('/workspaces/kprog-raw/xtetlimit143/diagnostic/histogram.json').read_text())
before={x['P_start']:x for x in old['P_regions']['64']}
comparison=[]
for x in [q for q in report['P_regions']['64'] if q['P_start']!='unmapped'][:3]:
 b=before.get(x['P_start'],dict(visits=0,fraction=0))
 comparison.append(dict(P_start=x['P_start'],before_visits=b['visits'],after_visits=x['visits'],before_percent=100*b['fraction'],after_percent=100*x['fraction'],percentage_point_change=100*(x['fraction']-b['fraction'])))
parent=R.parent
(parent/'region-comparison.json').write_text(json.dumps(dict(before_commit=old['source_commit'],after_commit=report['source_commit'],regions=comparison),indent=2)+'\n')
heads=json.loads((parent/'candidate-head-B.json').read_text())
evidence=[dict(P=pc,B=b,visits=counts.get(b,0)) for pc,b in heads.items()]
(parent/'instruction-evidence.json').write_text(json.dumps(dict(source_commit=report['source_commit'],heads=evidence),indent=2)+'\n')
(parent/'measured-cause.json').write_text(json.dumps(dict(source_commit=report['source_commit'],terminal=report['terminal'],top_regions=comparison,heads=evidence,target='dead-register lifetimes at Boolean-loop joins',candidate_commit='d3027ec42d'),indent=2)+'\n')
