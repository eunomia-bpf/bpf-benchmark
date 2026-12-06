from pathlib import Path
import bisect
import collections
import gzip
import hashlib
import json
import re

ROOT = Path('/workspaces/kprog-raw/agenerr122')
OLD = Path('/workspaces/kprog-raw/agenerr121')
mapping = json.loads((OLD / 'B-to-P.json').read_text())
rows = mapping['sections']['kprobe/trusted']
starts = [row['B'] for row in rows]
counts = collections.Counter()
instructions = {}
pattern = re.compile(r'^(\d+): \(([0-9a-f]{2})\) (.*)')
first = None
last = collections.deque(maxlen=5)
size = 0
with gzip.open(OLD / 'diagnostic/full-state.log.gz', 'rt', errors='replace') as stream:
    for line in stream:
        if first is None:
            first = line[:200].strip()
        last.append(line.strip())
        size += len(line.encode())
        match = pattern.match(line)
        if match:
            n = int(match[1])
            counts[n] += 1
            instructions.setdefault(n, line.split(';')[0].strip())

groups = collections.Counter()
records = []
for n in range(mapping['main_instructions']):
    index = bisect.bisect_right(starts, n) - 1
    source = rows[index] if index >= 0 else {}
    native = source.get('P')
    source_location = Path(source.get('file', 'unknown')).name + ':' + str(source.get('line'))
    key = native or source_location
    groups[key] += counts[n]
    records.append({'B': n, 'observed_visits': counts[n],
                    'P': native, 'source_file': source.get('file'), 'generated_line': source.get('line'),
                    'instruction': instructions.get(n)})

native_counts = collections.Counter()
generic_counts = collections.Counter()
for record in records:
    (native_counts if record['P'] else generic_counts)[
        record['P'] or (Path(record['source_file']).name + ':' + str(record['generated_line']))] += record['observed_visits']
old_summary = json.loads((OLD / 'diagnostic-summary.json').read_text())
identity = json.loads((OLD / 'diagnostic/identity.json').read_text())
summary = {
    'request': identity['request'],
    'source_commit': identity['source_commit'],
    'B_sha256': identity['B_sha256'],
    'archive_sha256': hashlib.sha256((OLD / 'agenerr121-diagnostic-result.tar.gz').read_bytes()).hexdigest(),
    'coverage': 'retained suffix; overwritten earlier log records are absent',
    'buffer_capacity': identity['capacity'], 'retained_bytes': size,
    'first_record_excerpt': first, 'last_records': list(last),
    'static_instruction_slots': mapping['main_instructions'],
    'observed_instruction_records': sum(counts.values()),
    'distinct_observed_instruction_indices': len(counts),
    'unobserved_instruction_slots': mapping['main_instructions'] - len(counts),
    'unobserved_slot_interpretation': 'zero observed records; full-run execution count unknown',
    'indexed_first_verdict': {'status': 'refused', 'processed': 16777217,
                             'limit': 16777216, 'first_stop_B': 31566,
                             'stack_frame_bytes': 360},
    'diagnostic_tail': {'processed': 16777217, 'limit': 16777216,
                        'stack_frame_bytes': 360},
    'native_groups': native_counts.most_common(),
    'generic_source_groups': generic_counts.most_common(),
    'top_instructions': sorted((r for r in records if r['observed_visits']),
                               key=lambda r: r['observed_visits'], reverse=True)[:32],
    'state_samples_source': str(OLD / 'diagnostic-summary.json'),
    'state_samples': [v for v in old_summary['top'] if v['B'] in {32275, 32228, 31566}],
}
assert size == identity['capacity']
assert sum(counts.values()) == old_summary['captured_instruction_visits']
assert max(counts) < mapping['main_instructions']
(ROOT / 'instruction-counts.json.gz').write_bytes(gzip.compress(
    (json.dumps(records, separators=(',', ':')) + '\n').encode(), mtime=0))
(ROOT / 'capture-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
print('retained suffix:', size, 'bytes;', sum(counts.values()), 'records;', len(counts), 'distinct B indices')
for native, count in native_counts.most_common(8):
    print('P', native, 'observed instruction visits', count)
for line, count in generic_counts.most_common(3):
    print('source', line, 'observed instruction visits', count)
