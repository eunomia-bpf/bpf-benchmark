"""Check conservation, region partitioning, backedges, and saved-state accounting."""
import gzip
import json
from pathlib import Path
import struct
import sys
from elftools.elf.elffile import ELFFile

R = Path(sys.argv[1])
native = json.loads((R/'grouped-visits.json').read_text())
lowered = json.loads((R/'lowered-loops.json').read_text())
states = json.loads((R/'loop-states.json').read_text())
counts = {}
with gzip.open('/workspaces/kprog-raw/xlsframe99/diagnostic/complete-counts.tsv.gz','rt') as f:
    next(f)
    for line in f:
        n,c = map(int,line.split())
        if c:
            counts[n] = c
total = sum(counts.values())
assert total == native['total_visits'] == 16777221
assert native['mapped_visits'] + native['unmapped_visits'] == total
assert sum(b['visits'] for b in native['blocks']) == native['mapped_visits']
members = [p for r in native['call_regions'] for p in r['blocks']]
assert len(members) == len(set(members)) == native['all_blocks']
assert sum(r['visits'] for r in native['call_regions']) == native['mapped_visits']
assert lowered['loop_union_visits'] + lowered['outside_loop_visits'] == total
assert 0 < lowered['loop_union_visits'] <= sum(r['grouped_visits'] for r in lowered['loops']) < total
obj = Path('/workspaces/kprog-raw/xlsframe97/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o')
with obj.open('rb') as f:
    code = list(struct.iter_unpack('<BBhi',ELFFile(f).get_section_by_name('kprobe/trusted').data()))
for r in lowered['loops']:
    assert r['head_visits'] == counts.get(r['head_B'],0)
    for tail in r['backedge_B']:
        op, _, off, imm = code[tail]
        if op & 7 in (5,6) and op & 0xf0 not in (0x80,0x90):
            targets = [tail+1+(imm if op==0x06 else off)]
            if op & 0xf0:
                targets.append(tail+1)
            assert r['head_B'] in targets
        else:
            assert op != 0x95
            assert tail+(2 if op==0x18 else 1) == r['head_B']
assert states['captured_instruction_records'] == 578978
accounted = 0
for r in states['heads']:
    hist = r['reference_set_frequency_histogram']
    assert sum(int(k)*v for k,v in hist.items()) == r['captured_head_instructions']
    assert sum(hist.values()) == r['distinct_printed_reference_sets']
    if len(r['iterator_next']) == 1 and r['captured_head_instructions']:
        call = r['iterator_next'][0]
        assert call['processed_instructions']+call['direct_safe']+call['branch_safe'] == r['captured_head_instructions']
        accounted += 1
assert accounted == 44
report = dict(counter_conservation=True, call_region_partition=True,
    all_recorded_backedges_checked=True, sampled_numeric_loops_accounted=accounted,
    total_visits=total, loop_union_visits=lowered['loop_union_visits'],
    outside_loop_visits=lowered['outside_loop_visits'])
(R/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
