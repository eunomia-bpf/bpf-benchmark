"""Analyze retained instruction counters, state projections and direct frame uses."""
import collections
import gzip
import hashlib
import json
import re
import struct
from pathlib import Path
from elftools.elf.elffile import ELFFile

ROOT = Path('/workspaces/kprog-raw/atetframe246')
PREV = Path('/workspaces/kprog-raw/atetframe244')
source = json.loads((PREV / 'instruction-evidence.json').read_text())
counters = json.loads((PREV / 'diagnostic/counters.json').read_text())
stats = (PREV / 'diagnostic/trace-stats.txt').read_text()
assert counters['total'] == sum(counters['counts'].values()) == 16777217
assert (counters['first_sequence'], counters['last_sequence'], counters['sequence_gaps']) == (0, 16777216, 0)
loss = [int(line.split(':')[1]) for line in stats.splitlines()
        if line.startswith(('overrun:', 'commit overrun:', 'dropped events:'))]
assert loss and not any(loss)
obj = Path(source['B'])
assert hashlib.sha256(obj.read_bytes()).hexdigest() == source['B_sha256']
with obj.open('rb') as file:
    data = ELFFile(file).get_section_by_name('kprobe/trusted').data()
insns = {i // 8: struct.unpack('<BBhi', data[i:i + 8]) for i in range(0, len(data), 8)}

def successors(n):
    code, regs, offset, imm = insns[n]
    cls, op = code & 7, code & 0xf0
    if cls in (5, 6):
        if op == 0x90:
            return []
        if op == 0:
            return [n + 1 + offset]
        if op != 0x80:
            return [n + 1, n + 1 + offset]
    return [n + (2 if code == 0x18 else 1)]

def first_direct_access(start, slot):
    pending = collections.deque([start])
    seen, found = set(), collections.defaultdict(list)
    while pending:
        n = pending.popleft()
        if n in seen or n not in insns:
            continue
        seen.add(n)
        code, regs, offset, imm = insns[n]
        cls, dst, src = code & 7, regs & 15, regs >> 4
        access = None
        if cls == 1 and src == 10 and offset == -slot:
            access = 'read'
        elif cls in (2, 3) and dst == 10 and offset == -slot:
            access = 'write'
        if access:
            found[access].append(n)
        else:
            pending.extend(successors(n))
    return {key: sorted(values) for key, values in found.items()}

with gzip.open(ROOT / 'region-states.json.gz', 'rt') as file:
    states = json.load(file)

def fields(state):
    parts = re.split(r'\b(R\d+(?:_[wl])?|fp-\d+)=', state)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}

def projection(state, omit):
    return tuple((key, re.sub(r'\bid=\d+,?', '', value))
                 for key, value in fields(state).items() if key not in omit)

checkpoint = states['40281']
frame = {}
for slot in range(8, 401, 8):
    access = first_direct_access(40281, slot)
    values = collections.Counter()
    for state, count in checkpoint.items():
        value = fields(state).get('fp-' + str(slot))
        if value is not None:
            values[value] += count
    frame['fp-' + str(slot)] = dict(first_direct_access=access, incoming_values=values.most_common())
regions = json.loads((ROOT / 'region-state-evidence.json').read_text())
for pc, region in regions.items():
    region['complete_checkpoint_sites'] = {
        n: dict(records=sum(count for state, count in states[n].items() if 'R10=fp0' in state),
                unique=sum('R10=fp0' in state for state in states[n]))
        for n in region['sites'] if any('R10=fp0' in state for state in states[n])}
report = dict(request=source['request'], source_commit=source['source_commit'],
              verify_commit=source['verify_commit'], B_sha256=source['B_sha256'],
              coverage=dict(total=counters['total'], first=0, last=16777216,
                            sequence_gaps=0, trace_loss=loss),
              original_identity=source['identity'], regions=regions,
              checkpoint_B=40281, complete_checkpoint_states=len(checkpoint),
              projections=dict(without_numeric_ids=len({projection(s, set()) for s in checkpoint}),
                               without_three_frame_cells=len({projection(s, {'fp-192', 'fp-200', 'fp-240'}) for s in checkpoint}),
                               without_three_frame_cells_and_R6=len({projection(s, {'fp-192', 'fp-200', 'fp-240', 'R6'}) for s in checkpoint})),
              frame_access=frame,
              restore_checkpoint=dict(B=40605, complete_states=len(states['40605']), first_direct_access={str(slot): first_direct_access(40605, slot) for slot in (192, 200, 240, 352)}, projections={str(sorted(omit)): len({projection(state, omit) for state in states['40605']}) for omit in ({'fp-192', 'fp-200', 'fp-240', 'R6'}, {'fp-192', 'fp-200', 'fp-240', 'R6', 'R0', 'R1'})}),
              scope='Frame accesses track direct r10-relative loads/stores in the main-section CFG. They do not prove absence of alias or helper accesses. Register checkpoint projections are observations, not complete function-entry state counts.')
(ROOT / 'analysis.json').write_text(json.dumps(report, indent=2) + '\n')
print('coverage', report['coverage'])
print('checkpoint states', len(checkpoint), 'projections', report['projections'])
for pc, region in regions.items():
    print(pc, 'complete checkpoints', region['complete_checkpoint_sites'])
