"""Read the retained first-load log and its own BTF locations; do no loading."""
import bisect
import collections
import gzip
import hashlib
import json
from pathlib import Path
import re
import struct
from elftools.elf.elffile import ELFFile

ROOT = Path('/workspaces/kprog-raw/atetframe250')
OUT = Path('/workspaces/kprog-raw/atetframe251')
result = json.loads((ROOT / 'load-results.json').read_text())[0]
obj, log = Path(result['B']), Path(result['log'])
with obj.open('rb') as handle:
    elf = ELFFile(handle)
    btf = elf.get_section_by_name('.BTF').data()
    ext = elf.get_section_by_name('.BTF.ext').data()
    hdr = struct.unpack_from('<HBBIIIII', btf)
    strings = btf[hdr[3] + hdr[6]:hdr[3] + hdr[6] + hdr[7]]
    def string(offset):
        return strings[offset:strings.index(b'\0', offset)].decode()
    eh = struct.unpack_from('<HBBIIIIIII', ext)
    pos, end = eh[3] + eh[6], eh[3] + eh[6] + eh[7]
    size = struct.unpack_from('<I', ext, pos)[0]
    pos += 4
    rows = []
    while pos < end:
        section, count = struct.unpack_from('<II', ext, pos)
        pos += 8
        for _ in range(count):
            offset, file, text, line = struct.unpack_from('<IIII', ext, pos)
            pos += size
            if string(section) == 'kprobe/trusted':
                rows.append(dict(B=offset // 8, line=line >> 10, text=string(text)))
    assert rows == sorted(rows, key=lambda row: row['B'])

starts = [row['B'] for row in rows]
text = gzip.open(log, 'rt').read()
instructions = collections.Counter()
for line in text.splitlines():
    match = re.match(r'^(\d+): ', line)
    if match:
        instructions[int(match[1])] += 1
source_counts = collections.Counter()
for index, count in instructions.items():
    source_counts[rows[bisect.bisect_right(starts, index) - 1]['line']] += count
regions = {}
# These source lines carry the two lookup calls and the exact native restore
# operands recorded in atetframe250/native-window.json. No old B offset is used.
for pc, line in [('0x1900', 18429), ('0x190c', 18464), ('0x1918', 18503),
                 ('0x191c', 18516), ('0x1920', 18529), ('0x1924', 18542),
                 ('0x1928', 18554)]:
    mapped = [row for row in rows if row['line'] == line]
    assert mapped
    regions[pc] = dict(source_line=line, B_locations=[row['B'] for row in mapped],
                       source_operation=mapped[0]['text'],
                       retained_log_instruction_records=source_counts[line],
                       whole_run_visits=None)
terminal = int(re.findall(r'^(\d+): ', text, flags=re.M)[-1])
terminal_row = rows[bisect.bisect_right(starts, terminal) - 1]
summary = dict(
    request='post-JJoagQ', source_commit=result['source_commit'],
    verify_commit=result['verify_commit'], verdict=result['status'],
    B_digest=result['index']['B_digest'],
    object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),
    log_sha256=hashlib.sha256(log.read_bytes()).hexdigest(),
    processed=int(re.search(r'processed (\d+) insns', text)[1]),
    stack_bytes=int(re.search(r'stack depth (\d+)', text)[1]),
    max_states_per_insn=int(re.search(r'max_states_per_insn (\d+)', text)[1]),
    total_states=int(re.search(r'total_states (\d+)', text)[1]),
    peak_states=int(re.search(r'peak_states (\d+)', text)[1]),
    terminal_instruction=terminal, terminal_source=terminal_row,
    retained_log_instruction_records=sum(instructions.values()),
    retained_log_distinct_instructions=len(instructions),
    whole_run_coverage=False,
    checkpoint_states={'B40281': None, 'B40605': None},
    checkpoint_log_records={str(i): instructions[i] for i in [40281, 40605]},
    old_checkpoint_current_source={str(i): rows[bisect.bisect_right(starts, i) - 1]
                                   for i in [40281, 40605]},
    missing_measurements='The retained first-load log is a partial instruction trace; '
        'no complete checkpoint states or whole-run native-region visit counts can be reconstructed.',
    native_regions=regions,
    pipeline=json.loads((ROOT / 'pipeline-state.json').read_text()),
    loads_this_task=0, claims_this_task=0, diagnostics_this_task=0,
)
(OUT / 'instruction-evidence.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps({key: summary[key] for key in ['verdict', 'processed', 'stack_bytes',
      'terminal_instruction', 'retained_log_instruction_records', 'whole_run_coverage']}))
